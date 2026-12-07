#!/usr/bin/env python3
"""Pre-flight LLM token counter and context-bloat analyzer for skills and docs."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable
from urllib.parse import unquote

IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build",
}

SCRIPT_EXTS = {
    ".py",
    ".sh",
    ".bash",
    ".zsh",
    ".js",
    ".mjs",
    ".cjs",
    ".ts",
    ".rb",
    ".pl",
    ".ps1",
    ".bat",
    ".cmd",
}

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".tiff",
    ".pdf", ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z",
    ".mp3", ".wav", ".ogg", ".flac", ".mp4", ".mov", ".avi", ".mkv", ".webm",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".pyc", ".so", ".dll", ".dylib", ".exe", ".bin", ".sqlite", ".db",
}

MD_EXTS = {".md", ".markdown", ".mdx"}

FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(.*?\r?\n)---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_HEADING_RE = re.compile(r"^(#{1,3})[ \t]+(.+?)[ \t]*#*$")

# Diagnostic thresholds
THRESH_FRONTMATTER = 80
THRESH_SKILL_BODY = 1500
THRESH_LARGE_FILE = 5000
THRESH_HOTSPOT_FILE = 1000
THRESH_DOMINATES_RATIO = 0.50
THRESH_DOMINATES_MIN = 500
THRESH_TOTAL_HEAVY = 20000
THRESH_DENSE_CPT = 3.0
THRESH_DENSE_MIN_TOKENS = 300
THRESH_ENCODING_DIVERGENCE_PCT = 15.0
TOOL_OVERHEAD_RATIO = 0.10


@dataclass
class CounterBackend:
    mode: str
    encoding: str
    count_fn: Callable[[str], int]
    note: str = ""


@dataclass
class SectionEntry:
    heading: str
    tokens: int
    share_pct: float


@dataclass
class FileEntry:
    path: str
    tokens: int
    chars: int
    category: str  # frontmatter | body | bundled_doc | executable | extra_doc | linked_doc
    chars_per_token: float | None = None
    compare_tokens: int | None = None
    sections: list[SectionEntry] = field(default_factory=list)
    note: str = ""


@dataclass
class SkillReport:
    name: str
    root: str
    frontmatter_tokens: int
    body_tokens: int
    skill_md_chars: int
    skill_md_cpt: float | None = None
    skill_md_compare_tokens: int | None = None
    skill_md_sections: list[SectionEntry] = field(default_factory=list)
    bundled_docs: list[FileEntry] = field(default_factory=list)
    executables: list[FileEntry] = field(default_factory=list)

    @property
    def activation_tokens(self) -> int:
        return self.frontmatter_tokens + self.body_tokens

    @property
    def bundled_doc_tokens(self) -> int:
        return sum(item.tokens for item in self.bundled_docs)

    @property
    def executable_tokens(self) -> int:
        return sum(item.tokens for item in self.executables)

    @property
    def full_doc_tokens(self) -> int:
        return self.activation_tokens + self.bundled_doc_tokens


@dataclass
class WarningItem:
    code: str
    severity: str  # info | warn | high
    message: str


def build_counter(encoding_name: str) -> CounterBackend:
    try:
        import tiktoken  # type: ignore
    except ImportError:
        return CounterBackend(
            mode="fallback",
            encoding="approx-4chars",
            count_fn=lambda text: math.ceil(len(text) / 4) if text else 0,
            note="tiktoken not installed (using ~4 chars/token estimate; install with: pip install tiktoken)",
        )

    try:
        enc = tiktoken.get_encoding(encoding_name)
        return CounterBackend(
            mode="tiktoken",
            encoding=encoding_name,
            count_fn=lambda text: len(enc.encode(text, disallowed_special=())) if text else 0,
        )
    except Exception as exc:
        return CounterBackend(
            mode="fallback",
            encoding="approx-4chars",
            count_fn=lambda text: math.ceil(len(text) / 4) if text else 0,
            note=f"tiktoken encoding '{encoding_name}' unavailable ({exc.__class__.__name__}); using ~4 chars/token estimate",
        )


def build_compare_counter(primary: CounterBackend) -> tuple[CounterBackend | None, str]:
    if primary.mode != "tiktoken":
        return None, "cross-encoding comparison requires tiktoken"
    alt_encoding = "cl100k_base" if primary.encoding != "cl100k_base" else "o200k_base"
    alt = build_counter(alt_encoding)
    if alt.mode != "tiktoken":
        return None, f"comparison encoding '{alt_encoding}' unavailable ({alt.note})"
    return alt, ""


def compute_cpt(chars: int, tokens: int, mode: str) -> float | None:
    if mode != "tiktoken" or tokens <= 0:
        return None
    return round(chars / tokens, 2)


def is_probably_binary(path: Path) -> bool:
    if path.suffix.lower() in BINARY_EXTS:
        return True
    try:
        with path.open("rb") as fh:
            chunk = fh.read(4096)
        if b"\x00" in chunk:
            return True
        chunk.decode("utf-8")
        return False
    except UnicodeDecodeError:
        return True
    except OSError:
        return True


def read_text_safe(path: Path) -> str | None:
    if is_probably_binary(path):
        return None
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def split_frontmatter(text: str) -> tuple[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return "", text
    return match.group(0), text[match.end():]


def extract_md_sections(text: str, counter: CounterBackend, top_n: int = 3) -> list[SectionEntry]:
    """Split markdown by #, ##, ### headings (ignoring fenced code blocks) and return top N heaviest sections."""
    _, body = split_frontmatter(text)
    lines = body.splitlines(keepends=True)
    sections: list[tuple[str, list[str]]] = []
    current_heading = "(intro)"
    current_buf: list[str] = []
    in_fence = False

    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            current_buf.append(line)
            continue
        if not in_fence:
            m = MD_HEADING_RE.match(line.rstrip("\r\n"))
            if m:
                if "".join(current_buf).strip():
                    sections.append((current_heading, current_buf))
                current_heading = f"{m.group(1)} {m.group(2).strip()}"
                current_buf = [line]
                continue
        current_buf.append(line)

    if "".join(current_buf).strip():
        sections.append((current_heading, current_buf))

    if len(sections) <= 1 and (not sections or sections[0][0] == "(intro)"):
        return []

    scored: list[tuple[str, int]] = []
    total_tokens = 0
    for heading, buf in sections:
        tok = counter.count_fn("".join(buf))
        if tok > 0:
            scored.append((heading, tok))
            total_tokens += tok

    if total_tokens <= 0:
        return []

    scored.sort(key=lambda item: item[1], reverse=True)
    return [
        SectionEntry(
            heading=h,
            tokens=t,
            share_pct=round((t / total_tokens) * 100, 1),
        )
        for h, t in scored[:top_n]
    ]


def extract_md_links(text: str, source_file: Path) -> list[Path]:
    targets: list[Path] = []
    for raw_target in MD_LINK_RE.findall(text):
        cleaned = raw_target.strip().strip("<>")
        if not cleaned or cleaned.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:")):
            continue
        cleaned = cleaned.split("#", 1)[0].split("?", 1)[0]
        if not cleaned:
            continue
        cleaned = unquote(cleaned)
        if cleaned.startswith("file://"):
            candidate = Path(cleaned[len("file://"):])
        else:
            candidate = source_file.parent / cleaned
        targets.append(candidate)
    return targets


def display_path(path: Path, cwd: Path) -> str:
    try:
        return str(path.resolve().relative_to(cwd.resolve()))
    except ValueError:
        return str(path)


def is_ignored_part(path: Path, stop_at: Path) -> bool:
    try:
        rel = path.relative_to(stop_at)
    except ValueError:
        rel = path
    for part in rel.parts:
        if part in IGNORE_DIRS or (part.startswith(".") and part not in {".", ".."}):
            return True
    return False


def is_restricted_path(path: Path) -> bool:
    def has_restricted_part(candidate: Path) -> bool:
        for part in candidate.parts:
            low = part.lower()
            if low == ".git" or low.startswith(".env"):
                return True
        return False

    if has_restricted_part(path):
        return True
    try:
        return has_restricted_part(path.resolve())
    except OSError:
        return False


def is_skill_script(file_path: Path, skill_root: Path) -> bool:
    try:
        rel = file_path.relative_to(skill_root)
    except ValueError:
        return False
    if rel.parts and rel.parts[0] == "scripts":
        return True
    return file_path.suffix.lower() in SCRIPT_EXTS


def verdict_for(estimated_tokens: int) -> str:
    if estimated_tokens < 5000:
        return "LIGHT"
    if estimated_tokens < 20000:
        return "MODERATE"
    if estimated_tokens < 60000:
        return "HEAVY"
    return "VERY_HEAVY"


def fmt_int(value: int) -> str:
    return f"{value:,}"


def serialize_file_entry(entry: FileEntry) -> dict:
    return {
        "path": entry.path,
        "tokens": entry.tokens,
        "chars": entry.chars,
        "category": entry.category,
        "chars_per_token": entry.chars_per_token,
        "compare_tokens": entry.compare_tokens,
        "sections": [s.__dict__ for s in entry.sections],
        "note": entry.note,
    }


def analyze_paths(
    raw_paths: list[str],
    counter: CounterBackend,
    compare_counter: CounterBackend | None,
    compare_note: str,
    follow_links: bool,
    all_skills: bool,
    full_insight: bool,
    budget: int | None,
) -> dict:
    cwd = Path.cwd()
    seen_files: set[Path] = set()
    skills: list[SkillReport] = []
    extra_docs: list[FileEntry] = []
    linked_docs: list[FileEntry] = []
    skipped_binary: list[str] = []
    missing_paths: list[str] = []
    restricted_paths: list[str] = []
    missing_links: list[str] = []
    dedup_count = 0
    link_queue: list[tuple[Path, str]] = []

    target_paths: list[Path] = []
    if all_skills:
        roots = [Path(p) for p in (raw_paths or ["."])]
        for root in roots:
            if is_restricted_path(root):
                restricted_paths.append(str(root))
                continue
            if not root.exists():
                missing_paths.append(str(root))
                continue
            if root.is_dir():
                if (root / "SKILL.md").is_file():
                    target_paths.append(root)
                else:
                    for skill_md in sorted(root.rglob("SKILL.md")):
                        if not is_ignored_part(skill_md, root):
                            target_paths.append(skill_md.parent)
            elif root.name == "SKILL.md":
                target_paths.append(root.parent)
    else:
        target_paths = [Path(p) for p in raw_paths]

    def process_skill_dir(skill_dir: Path) -> None:
        nonlocal dedup_count
        skill_md_raw = skill_dir / "SKILL.md"
        if is_restricted_path(skill_md_raw):
            restricted_paths.append(display_path(skill_md_raw, cwd))
            return
        skill_md = skill_md_raw.resolve()
        if skill_md in seen_files:
            dedup_count += 1
            return
        seen_files.add(skill_md)

        text = read_text_safe(skill_md)
        if text is None:
            skipped_binary.append(display_path(skill_md, cwd))
            return

        fm, body = split_frontmatter(text)
        fm_tok = counter.count_fn(fm)
        body_tok = counter.count_fn(body)
        total_md_tok = fm_tok + body_tok
        sections = (
            extract_md_sections(text, counter)
            if (full_insight or total_md_tok >= THRESH_HOTSPOT_FILE)
            else []
        )
        report = SkillReport(
            name=skill_dir.resolve().name,
            root=display_path(skill_dir, cwd),
            frontmatter_tokens=fm_tok,
            body_tokens=body_tok,
            skill_md_chars=len(text),
            skill_md_cpt=compute_cpt(len(text), total_md_tok, counter.mode),
            skill_md_compare_tokens=compare_counter.count_fn(text) if compare_counter else None,
            skill_md_sections=sections,
        )
        if follow_links:
            for link in extract_md_links(text, skill_md):
                link_queue.append((link, display_path(skill_md, cwd)))

        for child in sorted(skill_dir.rglob("*")):
            if not child.is_file() or is_ignored_part(child, skill_dir):
                continue
            if is_restricted_path(child):
                restricted_paths.append(display_path(child, cwd))
                continue
            resolved = child.resolve()
            if resolved == skill_md:
                continue
            if resolved in seen_files:
                dedup_count += 1
                continue
            seen_files.add(resolved)

            rel_label = str(child.relative_to(skill_dir))
            content = read_text_safe(resolved)
            if content is None:
                skipped_binary.append(display_path(resolved, cwd))
                continue

            tok = counter.count_fn(content)
            cpt = compute_cpt(len(content), tok, counter.mode)
            cmp_tok = compare_counter.count_fn(content) if compare_counter else None
            if is_skill_script(child, skill_dir):
                report.executables.append(
                    FileEntry(
                        path=rel_label,
                        tokens=tok,
                        chars=len(content),
                        category="executable",
                        chars_per_token=cpt,
                        compare_tokens=cmp_tok,
                    )
                )
            else:
                doc_sections = (
                    extract_md_sections(content, counter)
                    if resolved.suffix.lower() in MD_EXTS and (full_insight or tok >= THRESH_HOTSPOT_FILE)
                    else []
                )
                report.bundled_docs.append(
                    FileEntry(
                        path=rel_label,
                        tokens=tok,
                        chars=len(content),
                        category="bundled_doc",
                        chars_per_token=cpt,
                        compare_tokens=cmp_tok,
                        sections=doc_sections,
                    )
                )
                if follow_links and resolved.suffix.lower() in MD_EXTS:
                    for link in extract_md_links(content, resolved):
                        link_queue.append((link, display_path(resolved, cwd)))

        skills.append(report)

    def process_plain_file(file_path: Path, category: str, note: str = "") -> None:
        nonlocal dedup_count
        if is_restricted_path(file_path):
            label = f"{file_path} ({note})" if note else str(file_path)
            restricted_paths.append(label)
            return
        resolved = file_path.resolve()
        if resolved in seen_files:
            dedup_count += 1
            return
        seen_files.add(resolved)

        content = read_text_safe(resolved)
        if content is None:
            skipped_binary.append(display_path(resolved, cwd))
            return

        tok = counter.count_fn(content)
        doc_sections = (
            extract_md_sections(content, counter)
            if resolved.suffix.lower() in MD_EXTS and (full_insight or tok >= THRESH_HOTSPOT_FILE)
            else []
        )
        entry = FileEntry(
            path=display_path(resolved, cwd),
            tokens=tok,
            chars=len(content),
            category=category,
            chars_per_token=compute_cpt(len(content), tok, counter.mode),
            compare_tokens=compare_counter.count_fn(content) if compare_counter else None,
            sections=doc_sections,
            note=note,
        )
        if category == "linked_doc":
            linked_docs.append(entry)
        else:
            extra_docs.append(entry)

        if follow_links and resolved.suffix.lower() in MD_EXTS:
            for link in extract_md_links(content, resolved):
                link_queue.append((link, display_path(resolved, cwd)))

    for target in target_paths:
        if is_restricted_path(target):
            restricted_paths.append(str(target))
            continue
        if not target.exists():
            missing_paths.append(str(target))
            continue
        if target.is_dir():
            if (target / "SKILL.md").is_file():
                process_skill_dir(target)
            else:
                for child in sorted(target.rglob("*")):
                    if not child.is_file() or is_ignored_part(child, target):
                        continue
                    process_plain_file(child, category="extra_doc")
        elif target.is_file():
            if target.name == "SKILL.md":
                process_skill_dir(target.parent)
            else:
                process_plain_file(target, category="extra_doc")

    # Follow linked markdown files (BFS)
    while link_queue:
        candidate, source = link_queue.pop(0)
        if is_restricted_path(candidate):
            restricted_paths.append(f"{candidate} (from {source})")
            continue
        if not candidate.exists():
            missing_links.append(f"{candidate} (from {source})")
            continue
        if candidate.is_dir():
            if (candidate / "SKILL.md").is_file():
                process_skill_dir(candidate)
            continue
        process_plain_file(candidate, category="linked_doc", note=f"linked from {source}")

    # Totals
    always_on_total = sum(s.frontmatter_tokens for s in skills)
    activation_total = sum(s.activation_tokens for s in skills)
    skill_full_total = sum(s.full_doc_tokens for s in skills)
    executable_total = sum(s.executable_tokens for s in skills)
    extra_total = sum(d.tokens for d in extra_docs)
    linked_total = sum(d.tokens for d in linked_docs)

    raw_total = skill_full_total + extra_total + linked_total
    est_with_overhead = math.ceil(raw_total * (1 + TOOL_OVERHEAD_RATIO))
    verdict = verdict_for(est_with_overhead)

    # Aggregate loaded items for diagnostics, density, and encoding comparison
    loaded_records: list[dict] = []
    for s in skills:
        loaded_records.append({
            "path": f"{s.root}/SKILL.md",
            "tokens": s.activation_tokens,
            "chars": s.skill_md_chars,
            "cpt": s.skill_md_cpt,
            "compare_tokens": s.skill_md_compare_tokens,
            "sections": s.skill_md_sections,
        })
        for doc in s.bundled_docs:
            loaded_records.append({
                "path": f"{s.root}/{doc.path}",
                "tokens": doc.tokens,
                "chars": doc.chars,
                "cpt": doc.chars_per_token,
                "compare_tokens": doc.compare_tokens,
                "sections": doc.sections,
            })
    for doc in extra_docs + linked_docs:
        loaded_records.append({
            "path": doc.path,
            "tokens": doc.tokens,
            "chars": doc.chars,
            "cpt": doc.chars_per_token,
            "compare_tokens": doc.compare_tokens,
            "sections": doc.sections,
        })

    total_chars = sum(r["chars"] for r in loaded_records)
    overall_cpt = compute_cpt(total_chars, raw_total, counter.mode)

    comparison: dict | None = None
    if compare_counter is not None:
        cmp_total = sum(r["compare_tokens"] or 0 for r in loaded_records)
        delta = cmp_total - raw_total
        delta_pct = round((delta / raw_total) * 100, 1) if raw_total > 0 else 0.0
        divergent_files = []
        for r in loaded_records:
            if r["tokens"] >= 100 and r["compare_tokens"] is not None:
                f_delta = r["compare_tokens"] - r["tokens"]
                f_pct = round((f_delta / r["tokens"]) * 100, 1)
                if abs(f_pct) >= THRESH_ENCODING_DIVERGENCE_PCT:
                    divergent_files.append({
                        "path": r["path"],
                        "primary_tokens": r["tokens"],
                        "compare_tokens": r["compare_tokens"],
                        "delta_pct": f_pct,
                    })
        comparison = {
            "primary_encoding": counter.encoding,
            "compare_encoding": compare_counter.encoding,
            "primary_total": raw_total,
            "compare_total": cmp_total,
            "delta_tokens": delta,
            "delta_pct": delta_pct,
            "divergent_files": divergent_files,
        }

    # Diagnostics
    warnings: list[WarningItem] = []

    for s in skills:
        if s.frontmatter_tokens > THRESH_FRONTMATTER:
            warnings.append(WarningItem(
                code="FRONTMATTER_HEAVY",
                severity="warn",
                message=f"Skill '{s.name}' frontmatter is {fmt_int(s.frontmatter_tokens)} tokens (>{THRESH_FRONTMATTER}). Paid every session; trim description toward ~30-60 tokens.",
            ))
        if s.body_tokens > THRESH_SKILL_BODY:
            warnings.append(WarningItem(
                code="SKILL_BODY_LARGE",
                severity="warn",
                message=f"Skill '{s.name}' SKILL.md body is {fmt_int(s.body_tokens)} tokens (>{fmt_int(THRESH_SKILL_BODY)}). Move bulk references/examples into linked files.",
            ))

    if len(loaded_records) >= 2 and raw_total > 0:
        top_rec = max(loaded_records, key=lambda r: r["tokens"])
        ratio = top_rec["tokens"] / raw_total
        if ratio > THRESH_DOMINATES_RATIO and top_rec["tokens"] >= THRESH_DOMINATES_MIN:
            warnings.append(WarningItem(
                code="DOC_DOMINATES",
                severity="info",
                message=f"'{top_rec['path']}' is {round(ratio * 100)}% of loaded tokens ({fmt_int(top_rec['tokens'])}/{fmt_int(raw_total)}). Best target to split or trim.",
            ))

    for rec in loaded_records:
        if rec["tokens"] > THRESH_LARGE_FILE:
            warnings.append(WarningItem(
                code="LARGE_FILE",
                severity="warn",
                message=f"'{rec['path']}' is {fmt_int(rec['tokens'])} tokens (>{fmt_int(THRESH_LARGE_FILE)}). Load only needed sections if possible.",
            ))
        if rec["cpt"] is not None and rec["tokens"] >= THRESH_DENSE_MIN_TOKENS and rec["cpt"] < THRESH_DENSE_CPT:
            warnings.append(WarningItem(
                code="TOKEN_DENSE_FILE",
                severity="warn",
                message=f"'{rec['path']}' averages {rec['cpt']} chars/token (<{THRESH_DENSE_CPT}). Dense punctuation, tables, JSON, code, or non-English text is inflating token cost.",
            ))

    if comparison and comparison["divergent_files"]:
        top_div = max(comparison["divergent_files"], key=lambda d: abs(d["delta_pct"]))
        sign = "+" if top_div["delta_pct"] >= 0 else ""
        warnings.append(WarningItem(
            code="ENCODING_DIVERGENCE",
            severity="info",
            message=f"{len(comparison['divergent_files'])} file(s) diverge >={int(THRESH_ENCODING_DIVERGENCE_PCT)}% between {comparison['primary_encoding']} and {comparison['compare_encoding']} (max: '{top_div['path']}' {sign}{top_div['delta_pct']}%).",
        ))

    if raw_total > THRESH_TOTAL_HEAVY:
        warnings.append(WarningItem(
            code="TOTAL_HEAVY",
            severity="high",
            message=f"Total load ({fmt_int(raw_total)} raw / ~{fmt_int(est_with_overhead)} with overhead) exceeds {fmt_int(THRESH_TOTAL_HEAVY)} tokens; expect faster context saturation across turns.",
        ))

    if skipped_binary:
        warnings.append(WarningItem(
            code="BINARY_SKIPPED",
            severity="info",
            message=f"{len(skipped_binary)} non-text/binary file(s) skipped (images/PDFs use model-specific tokenization not counted here).",
        ))

    if missing_links:
        warnings.append(WarningItem(
            code="MISSING_LINK",
            severity="warn",
            message=f"{len(missing_links)} broken markdown link(s) skipped.",
        ))

    if missing_paths:
        warnings.append(WarningItem(
            code="MISSING_PATH",
            severity="high",
            message=f"{len(missing_paths)} target path(s) not found: {', '.join(missing_paths)}",
        ))

    if restricted_paths:
        warnings.append(WarningItem(
            code="RESTRICTED_PATH",
            severity="high",
            message=f"{len(restricted_paths)} restricted path(s) rejected (.git/.env*): {', '.join(restricted_paths)}",
        ))

    budget_exceeded = False
    if budget is not None and raw_total > budget:
        budget_exceeded = True
        warnings.append(WarningItem(
            code="BUDGET_EXCEEDED",
            severity="high",
            message=f"Raw total ({fmt_int(raw_total)}) exceeds --budget ({fmt_int(budget)}) by {fmt_int(raw_total - budget)} tokens.",
        ))

    hotspots = [
        {"path": r["path"], "tokens": r["tokens"], "sections": [s.__dict__ for s in r["sections"]]}
        for r in loaded_records
        if r["sections"]
    ]

    return {
        "backend": {
            "mode": counter.mode,
            "encoding": counter.encoding,
            "tiktoken_active": counter.mode == "tiktoken",
            "note": counter.note,
        },
        "all_skills_mode": all_skills,
        "full_insight": full_insight,
        "verdict": verdict,
        "skills": [
            {
                "name": s.name,
                "root": s.root,
                "frontmatter_tokens": s.frontmatter_tokens,
                "body_tokens": s.body_tokens,
                "activation_tokens": s.activation_tokens,
                "skill_md_chars_per_token": s.skill_md_cpt,
                "skill_md_compare_tokens": s.skill_md_compare_tokens,
                "bundled_doc_tokens": s.bundled_doc_tokens,
                "full_doc_tokens": s.full_doc_tokens,
                "executable_tokens": s.executable_tokens,
                "bundled_docs": [serialize_file_entry(d) for d in s.bundled_docs],
                "executables": [serialize_file_entry(e) for e in s.executables],
            }
            for s in skills
        ],
        "extra_docs": [serialize_file_entry(d) for d in extra_docs],
        "linked_docs": [serialize_file_entry(d) for d in linked_docs],
        "section_hotspots": hotspots,
        "encoding_comparison": comparison,
        "compare_note": compare_note,
        "skipped_binary": skipped_binary,
        "missing_paths": missing_paths,
        "restricted_paths": restricted_paths,
        "missing_links": missing_links,
        "deduplicated_count": dedup_count,
        "totals": {
            "always_on_tokens": always_on_total,
            "activation_tokens": activation_total,
            "skill_full_tokens": skill_full_total,
            "executable_source_tokens": executable_total,
            "extra_docs_tokens": extra_total,
            "linked_docs_tokens": linked_total,
            "raw_total": raw_total,
            "overall_chars_per_token": overall_cpt,
            "estimated_with_overhead": est_with_overhead,
            "ten_turn_uncached": est_with_overhead * 10,
            "context_share_pct": {
                "128k": round((est_with_overhead / 128_000) * 100, 2),
                "200k": round((est_with_overhead / 200_000) * 100, 2),
                "1M": round((est_with_overhead / 1_000_000) * 100, 2),
            },
        },
        "warnings": [w.__dict__ for w in warnings],
        "budget_exceeded": budget_exceeded,
    }


def fmt_density(cpt: float | None) -> str:
    return f"  [{cpt:.2f} ch/tok]" if cpt is not None else ""


def render_text(result: dict) -> str:
    lines: list[str] = []
    backend = result["backend"]
    show_density = backend["tiktoken_active"] and result["full_insight"]
    lines.append(f"Backend: {backend['mode']} ({backend['encoding']})")
    if backend["note"]:
        lines.append(f"Note: {backend['note']}")
    if result["full_insight"] and not backend["tiktoken_active"]:
        lines.append("Note: BPE token density & encoding comparison require tiktoken (showing section hotspots only).")
    elif result["compare_note"] and result["encoding_comparison"] is None:
        lines.append(f"Note: {result['compare_note']}")
    lines.append("")

    if result["all_skills_mode"] and result["skills"]:
        lines.append("All Skills Audit:")
        if show_density:
            lines.append(f"  {'Skill':<22} {'Always-on':>10} {'Body':>10} {'Bundled':>10} {'Scripts*':>10} {'ch/tok':>8}")
            lines.append(f"  {'-' * 22} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 8}")
        else:
            lines.append(f"  {'Skill':<22} {'Always-on':>10} {'Body':>10} {'Bundled':>10} {'Scripts*':>10}")
            lines.append(f"  {'-' * 22} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 10}")
        for s in result["skills"]:
            row = (
                f"  {s['name']:<22} {fmt_int(s['frontmatter_tokens']):>10} "
                f"{fmt_int(s['body_tokens']):>10} {fmt_int(s['bundled_doc_tokens']):>10} "
                f"{fmt_int(s['executable_tokens']):>10}"
            )
            if show_density:
                cpt = s["skill_md_chars_per_token"]
                row += f" {f'{cpt:.2f}' if cpt is not None else '-':>8}"
            lines.append(row)
        t = result["totals"]
        if show_density:
            lines.append(f"  {'-' * 22} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 8}")
            ov = t["overall_chars_per_token"]
            lines.append(
                f"  {'TOTAL':<22} {fmt_int(t['always_on_tokens']):>10} "
                f"{fmt_int(t['activation_tokens'] - t['always_on_tokens']):>10} "
                f"{fmt_int(t['skill_full_tokens'] - t['activation_tokens']):>10} "
                f"{fmt_int(t['executable_source_tokens']):>10} "
                f"{f'{ov:.2f}' if ov is not None else '-':>8}"
            )
        else:
            lines.append(f"  {'-' * 22} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 10}")
            lines.append(
                f"  {'TOTAL':<22} {fmt_int(t['always_on_tokens']):>10} "
                f"{fmt_int(t['activation_tokens'] - t['always_on_tokens']):>10} "
                f"{fmt_int(t['skill_full_tokens'] - t['activation_tokens']):>10} "
                f"{fmt_int(t['executable_source_tokens']):>10}"
            )
        lines.append("  *Scripts cost 0 tokens when executed; listed count applies only if read into context.")
        lines.append("")
    else:
        for s in result["skills"]:
            cpt_tag = fmt_density(s["skill_md_chars_per_token"]) if show_density else ""
            lines.append(f"Skill: {s['root']}{cpt_tag}")
            lines.append(f"  [Always-on]   SKILL.md (frontmatter)     {fmt_int(s['frontmatter_tokens']):>8} tokens")
            lines.append(f"  [Activation]  SKILL.md (body)            {fmt_int(s['body_tokens']):>8} tokens")
            for doc in s["bundled_docs"]:
                d_tag = fmt_density(doc["chars_per_token"]) if show_density else ""
                lines.append(f"  [On-demand]   {doc['path']:<26} {fmt_int(doc['tokens']):>8} tokens{d_tag}")
            lines.append(f"  Subtotal (skill docs)                    {fmt_int(s['full_doc_tokens']):>8} tokens")
            if s["executables"]:
                for exe in s["executables"]:
                    lines.append(f"  [Executable*] {exe['path']:<26} {fmt_int(exe['tokens']):>8} tokens (0 when run)")
            lines.append("")

        if result["extra_docs"]:
            lines.append("Extra Docs:")
            for doc in result["extra_docs"]:
                d_tag = fmt_density(doc["chars_per_token"]) if show_density else ""
                lines.append(f"  {doc['path']:<40} {fmt_int(doc['tokens']):>8} tokens{d_tag}")
            lines.append(f"  Subtotal (extra docs)                    {fmt_int(result['totals']['extra_docs_tokens']):>8} tokens")
            lines.append("")

        if result["linked_docs"]:
            lines.append("Followed Markdown Links:")
            for doc in result["linked_docs"]:
                d_tag = fmt_density(doc["chars_per_token"]) if show_density else ""
                lines.append(f"  {doc['path']:<40} {fmt_int(doc['tokens']):>8} tokens{d_tag} ({doc['note']})")
            lines.append(f"  Subtotal (linked docs)                   {fmt_int(result['totals']['linked_docs_tokens']):>8} tokens")
            lines.append("")

    if result["section_hotspots"]:
        lines.append("Markdown Section Hotspots (top 3 per doc):")
        for item in result["section_hotspots"]:
            lines.append(f"  {item['path']} ({fmt_int(item['tokens'])} tokens):")
            for sec in item["sections"]:
                lines.append(f"    - {sec['heading']:<38} {fmt_int(sec['tokens']):>7} tokens ({sec['share_pct']}%)")
        lines.append("")

    cmp_data = result["encoding_comparison"]
    if cmp_data:
        sign = "+" if cmp_data["delta_tokens"] >= 0 else ""
        lines.append("Encoding Comparison:")
        lines.append(
            f"  {cmp_data['primary_encoding']}: {fmt_int(cmp_data['primary_total'])}  vs  "
            f"{cmp_data['compare_encoding']}: {fmt_int(cmp_data['compare_total'])}  "
            f"({sign}{fmt_int(cmp_data['delta_tokens'])} tokens / {sign}{cmp_data['delta_pct']}%)"
        )
        for div in cmp_data["divergent_files"]:
            d_sign = "+" if div["delta_pct"] >= 0 else ""
            lines.append(
                f"  - {div['path']}: {fmt_int(div['primary_tokens'])} -> {fmt_int(div['compare_tokens'])} ({d_sign}{div['delta_pct']}%)"
            )
        lines.append("")

    t = result["totals"]
    pct = t["context_share_pct"]
    lines.append("-" * 62)
    lines.append(f"Verdict: {result['verdict']}")
    if result["skills"]:
        lines.append(f"  Always-on idle tax (frontmatter)         {fmt_int(t['always_on_tokens']):>8} tokens")
        lines.append(f"  Per-trigger base (SKILL.md)              {fmt_int(t['activation_tokens']):>8} tokens")
    lines.append(f"  Raw loaded total (all docs)              {fmt_int(t['raw_total']):>8} tokens")
    if t["overall_chars_per_token"] is not None:
        lines.append(f"  Avg token density (BPE)                 {t['overall_chars_per_token']:>9.2f} ch/tok")
    lines.append(f"  Est. with read overhead (~10%)          {('~' + fmt_int(t['estimated_with_overhead'])):>9} tokens")
    lines.append(f"  Context share: 128k={pct['128k']}% | 200k={pct['200k']}% | 1M={pct['1M']}%")
    lines.append(f"  10-turn uncached projection             {('~' + fmt_int(t['ten_turn_uncached'])):>9} tokens")
    lines.append("-" * 62)

    if result["skipped_binary"]:
        lines.append(f"Skipped non-text ({len(result['skipped_binary'])}): {', '.join(result['skipped_binary'][:5])}")
    if result["restricted_paths"]:
        lines.append(f"Rejected restricted ({len(result['restricted_paths'])}): {', '.join(result['restricted_paths'][:5])}")
    if result["missing_links"]:
        lines.append(f"Broken links ({len(result['missing_links'])}): {', '.join(result['missing_links'][:5])}")
    if result["deduplicated_count"]:
        lines.append(f"Deduplicated references: {result['deduplicated_count']}")

    if result["warnings"]:
        lines.append("")
        lines.append("Diagnostics:")
        for w in result["warnings"]:
            tag = w["severity"].upper()
            lines.append(f"  [{tag}] {w['code']}: {w['message']}")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pre-flight LLM token counter and context-bloat analyzer for skills and docs."
    )
    parser.add_argument("paths", nargs="*", help="Skill directories, doc files, or folders to measure")
    parser.add_argument("--encoding", default="o200k_base", help="tiktoken encoding (default: o200k_base)")
    parser.add_argument("--follow-links", action="store_true", help="Follow relative Markdown links")
    parser.add_argument("--all-skills", action="store_true", help="Audit all skills (*/SKILL.md) under given path(s) or cwd")
    parser.add_argument("--full", action="store_true", help="Full insight: Markdown section hotspots + BPE density & encoding comparison (when tiktoken is active)")
    parser.add_argument("--compare", action="store_true", help="Compare primary tiktoken encoding against cl100k_base/o200k_base")
    parser.add_argument("--budget", type=int, default=None, help="Warn and exit 2 if raw total exceeds this token count")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")

    args = parser.parse_args()
    if not args.all_skills and not args.paths:
        parser.error("Provide at least one path or use --all-skills.")

    counter = build_counter(args.encoding)
    compare_counter: CounterBackend | None = None
    compare_note = ""
    if args.full or args.compare:
        compare_counter, compare_note = build_compare_counter(counter)

    result = analyze_paths(
        raw_paths=args.paths,
        counter=counter,
        compare_counter=compare_counter,
        compare_note=compare_note,
        follow_links=args.follow_links,
        all_skills=args.all_skills,
        full_insight=args.full,
        budget=args.budget,
    )

    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(render_text(result))

    if result["missing_paths"] or result["restricted_paths"]:
        return 1
    if result["budget_exceeded"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
