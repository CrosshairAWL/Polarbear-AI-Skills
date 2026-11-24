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

FRONTMATTER_RE = re.compile(r"\A---[ \t]*\r?\n(.*?\r?\n)---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

# Diagnostic thresholds
THRESH_FRONTMATTER = 80
THRESH_SKILL_BODY = 1500
THRESH_LARGE_FILE = 5000
THRESH_DOMINATES_RATIO = 0.50
THRESH_DOMINATES_MIN = 500
THRESH_TOTAL_HEAVY = 20000
TOOL_OVERHEAD_RATIO = 0.10


@dataclass
class CounterBackend:
    mode: str
    encoding: str
    count_fn: Callable[[str], int]
    note: str = ""


@dataclass
class FileEntry:
    path: str
    tokens: int
    category: str  # frontmatter | body | bundled_doc | executable | extra_doc | linked_doc
    note: str = ""


@dataclass
class SkillReport:
    name: str
    root: str
    frontmatter_tokens: int
    body_tokens: int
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
            candidate = (source_file.parent / cleaned)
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


def analyze_paths(
    raw_paths: list[str],
    counter: CounterBackend,
    follow_links: bool,
    all_skills: bool,
    budget: int | None,
) -> dict:
    cwd = Path.cwd()
    seen_files: set[Path] = set()
    skills: list[SkillReport] = []
    extra_docs: list[FileEntry] = []
    linked_docs: list[FileEntry] = []
    skipped_binary: list[str] = []
    missing_paths: list[str] = []
    missing_links: list[str] = []
    dedup_count = 0
    link_queue: list[tuple[Path, str]] = []

    target_paths: list[Path] = []
    if all_skills:
        roots = [Path(p) for p in (raw_paths or ["."])]
        for root in roots:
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
        skill_md = (skill_dir / "SKILL.md").resolve()
        if skill_md in seen_files:
            dedup_count += 1
            return
        seen_files.add(skill_md)

        text = read_text_safe(skill_md)
        if text is None:
            skipped_binary.append(display_path(skill_md, cwd))
            return

        fm, body = split_frontmatter(text)
        report = SkillReport(
            name=skill_dir.resolve().name,
            root=display_path(skill_dir, cwd),
            frontmatter_tokens=counter.count_fn(fm),
            body_tokens=counter.count_fn(body),
        )
        if follow_links:
            for link in extract_md_links(text, skill_md):
                link_queue.append((link, display_path(skill_md, cwd)))

        for child in sorted(skill_dir.rglob("*")):
            if not child.is_file() or is_ignored_part(child, skill_dir):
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
            if is_skill_script(child, skill_dir):
                report.executables.append(FileEntry(path=rel_label, tokens=tok, category="executable"))
            else:
                report.bundled_docs.append(FileEntry(path=rel_label, tokens=tok, category="bundled_doc"))
                if follow_links and resolved.suffix.lower() in {".md", ".markdown"}:
                    for link in extract_md_links(content, resolved):
                        link_queue.append((link, display_path(resolved, cwd)))

        skills.append(report)

    def process_plain_file(file_path: Path, category: str, note: str = "") -> None:
        nonlocal dedup_count
        resolved = file_path.resolve()
        if resolved in seen_files:
            dedup_count += 1
            return
        seen_files.add(resolved)

        content = read_text_safe(resolved)
        if content is None:
            skipped_binary.append(display_path(resolved, cwd))
            return

        entry = FileEntry(
            path=display_path(resolved, cwd),
            tokens=counter.count_fn(content),
            category=category,
            note=note,
        )
        if category == "linked_doc":
            linked_docs.append(entry)
        else:
            extra_docs.append(entry)

        if follow_links and resolved.suffix.lower() in {".md", ".markdown"}:
            for link in extract_md_links(content, resolved):
                link_queue.append((link, display_path(resolved, cwd)))

    for target in target_paths:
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

    loaded_items: list[tuple[str, int]] = []
    for s in skills:
        loaded_items.append((f"{s.root}/SKILL.md", s.activation_tokens))
        for doc in s.bundled_docs:
            loaded_items.append((f"{s.root}/{doc.path}", doc.tokens))
    for doc in extra_docs + linked_docs:
        loaded_items.append((doc.path, doc.tokens))

    if len(loaded_items) >= 2 and raw_total > 0:
        top_name, top_tok = max(loaded_items, key=lambda x: x[1])
        ratio = top_tok / raw_total
        if ratio > THRESH_DOMINATES_RATIO and top_tok >= THRESH_DOMINATES_MIN:
            warnings.append(WarningItem(
                code="DOC_DOMINATES",
                severity="info",
                message=f"'{top_name}' is {round(ratio * 100)}% of loaded tokens ({fmt_int(top_tok)}/{fmt_int(raw_total)}). Best target to split or trim.",
            ))

    for name, tok in loaded_items:
        if tok > THRESH_LARGE_FILE:
            warnings.append(WarningItem(
                code="LARGE_FILE",
                severity="warn",
                message=f"'{name}' is {fmt_int(tok)} tokens (>{fmt_int(THRESH_LARGE_FILE)}). Load only needed sections if possible.",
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

    budget_exceeded = False
    if budget is not None and raw_total > budget:
        budget_exceeded = True
        warnings.append(WarningItem(
            code="BUDGET_EXCEEDED",
            severity="high",
            message=f"Raw total ({fmt_int(raw_total)}) exceeds --budget ({fmt_int(budget)}) by {fmt_int(raw_total - budget)} tokens.",
        ))

    return {
        "backend": {
            "mode": counter.mode,
            "encoding": counter.encoding,
            "note": counter.note,
        },
        "all_skills_mode": all_skills,
        "verdict": verdict,
        "skills": [
            {
                "name": s.name,
                "root": s.root,
                "frontmatter_tokens": s.frontmatter_tokens,
                "body_tokens": s.body_tokens,
                "activation_tokens": s.activation_tokens,
                "bundled_doc_tokens": s.bundled_doc_tokens,
                "full_doc_tokens": s.full_doc_tokens,
                "executable_tokens": s.executable_tokens,
                "bundled_docs": [d.__dict__ for d in s.bundled_docs],
                "executables": [e.__dict__ for e in s.executables],
            }
            for s in skills
        ],
        "extra_docs": [d.__dict__ for d in extra_docs],
        "linked_docs": [d.__dict__ for d in linked_docs],
        "skipped_binary": skipped_binary,
        "missing_paths": missing_paths,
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


def render_text(result: dict) -> str:
    lines: list[str] = []
    backend = result["backend"]
    header = f"Backend: {backend['mode']} ({backend['encoding']})"
    lines.append(header)
    if backend["note"]:
        lines.append(f"Note: {backend['note']}")
    lines.append("")

    if result["all_skills_mode"] and result["skills"]:
        lines.append("All Skills Audit:")
        lines.append(f"  {'Skill':<22} {'Always-on':>10} {'Body':>10} {'Bundled':>10} {'Scripts*':>10}")
        lines.append(f"  {'-' * 22} {'-' * 10} {'-' * 10} {'-' * 10} {'-' * 10}")
        for s in result["skills"]:
            lines.append(
                f"  {s['name']:<22} {fmt_int(s['frontmatter_tokens']):>10} "
                f"{fmt_int(s['body_tokens']):>10} {fmt_int(s['bundled_doc_tokens']):>10} "
                f"{fmt_int(s['executable_tokens']):>10}"
            )
        t = result["totals"]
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
            lines.append(f"Skill: {s['root']}")
            lines.append(f"  [Always-on]   SKILL.md (frontmatter)     {fmt_int(s['frontmatter_tokens']):>8} tokens")
            lines.append(f"  [Activation]  SKILL.md (body)            {fmt_int(s['body_tokens']):>8} tokens")
            for doc in s["bundled_docs"]:
                lines.append(f"  [On-demand]   {doc['path']:<26} {fmt_int(doc['tokens']):>8} tokens")
            lines.append(f"  Subtotal (skill docs)                    {fmt_int(s['full_doc_tokens']):>8} tokens")
            if s["executables"]:
                for exe in s["executables"]:
                    lines.append(f"  [Executable*] {exe['path']:<26} {fmt_int(exe['tokens']):>8} tokens (0 when run)")
            lines.append("")

        if result["extra_docs"]:
            lines.append("Extra Docs:")
            for doc in result["extra_docs"]:
                lines.append(f"  {doc['path']:<40} {fmt_int(doc['tokens']):>8} tokens")
            lines.append(f"  Subtotal (extra docs)                    {fmt_int(result['totals']['extra_docs_tokens']):>8} tokens")
            lines.append("")

        if result["linked_docs"]:
            lines.append("Followed Markdown Links:")
            for doc in result["linked_docs"]:
                lines.append(f"  {doc['path']:<40} {fmt_int(doc['tokens']):>8} tokens ({doc['note']})")
            lines.append(f"  Subtotal (linked docs)                   {fmt_int(result['totals']['linked_docs_tokens']):>8} tokens")
            lines.append("")

    t = result["totals"]
    pct = t["context_share_pct"]
    lines.append("-" * 62)
    lines.append(f"Verdict: {result['verdict']}")
    if result["skills"]:
        lines.append(f"  Always-on idle tax (frontmatter)         {fmt_int(t['always_on_tokens']):>8} tokens")
        lines.append(f"  Per-trigger base (SKILL.md)              {fmt_int(t['activation_tokens']):>8} tokens")
    lines.append(f"  Raw loaded total (all docs)              {fmt_int(t['raw_total']):>8} tokens")
    lines.append(f"  Est. with read overhead (~10%)          {('~' + fmt_int(t['estimated_with_overhead'])):>9} tokens")
    lines.append(f"  Context share: 128k={pct['128k']}% | 200k={pct['200k']}% | 1M={pct['1M']}%")
    lines.append(f"  10-turn uncached projection             {('~' + fmt_int(t['ten_turn_uncached'])):>9} tokens")
    lines.append("-" * 62)

    if result["skipped_binary"]:
        lines.append(f"Skipped non-text ({len(result['skipped_binary'])}): {', '.join(result['skipped_binary'][:5])}")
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
    parser.add_argument("--budget", type=int, default=None, help="Warn and exit 2 if raw total exceeds this token count")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")

    args = parser.parse_args()
    if not args.all_skills and not args.paths:
        parser.error("Provide at least one path or use --all-skills.")

    counter = build_counter(args.encoding)
    result = analyze_paths(
        raw_paths=args.paths,
        counter=counter,
        follow_links=args.follow_links,
        all_skills=args.all_skills,
        budget=args.budget,
    )

    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(render_text(result))

    if result["missing_paths"]:
        return 1
    if result["budget_exceeded"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
