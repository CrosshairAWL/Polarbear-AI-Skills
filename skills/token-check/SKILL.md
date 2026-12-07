---
name: token-check
description: >-
  Count and budget pre-flight LLM tokens and flag context-bloat for skills,
  docs, or folders via tiktoken script without reading targets. Not for
  rewriting docs (efficient) or SKILL.md audits (skill-auditor).
---

# Token Check

Run a pre-flight weight check on skills and docs **without loading target files into chat context**.

## Rules

1. **Never `read_file` targets**: Pass all user-specified skills, files, or folders directly to `scripts/count_tokens.py` so measuring doesn't burn context (refuse `.env*`, credentials/keys, and `.git/` targets).
2. **Resolve script path**: Run `python3 <skill-dir>/scripts/count_tokens.py` using this skill's directory (e.g., `skills/token-check/scripts/count_tokens.py` in repo or `~/.gemini/config/skills/token-check/scripts/count_tokens.py` when installed).
3. **Measurement-only & handoff gate**: Never edit target files. In chained requests (e.g., measure then edit/audit), run the script first while targets remain unread; if the verdict is `HEAVY`/`VERY_HEAVY` or `BUDGET_EXCEEDED`, pause and ask before handing off to `/efficient` or `/skill-auditor`.
4. **Missing/ambiguous target**: If no path or folder is given (or the user asks to count pasted chat text), stop and ask for target path(s) or whether to run `--all-skills`—never guess or browse target contents.

## Steps

1. **Run the counter**:
   * Skill + extra docs: `python3 <skill-dir>/scripts/count_tokens.py <skill-or-file>...`
   * **Full insight** (when user asks for *full insight*, deep breakdown, hotspots, density, or tokenizer comparison): add `--full` (adds Markdown `#`–`###` section hotspots for docs `<1,000` tokens + per-file BPE `chars/token` density & `o200k_base` vs `cl100k_base` comparison when `tiktoken` is active; docs `>=1,000` tokens already show hotspots and `tiktoken` runs already check avg density / `TOKEN_DENSE_FILE`).
   * Follow relative Markdown links: add `--follow-links`
   * Measure all skills in a repo (required for parent folders containing multiple skills—otherwise `SKILL.md` and `scripts/*` are miscounted as plain `extra_doc`s): `python3 <skill-dir>/scripts/count_tokens.py --all-skills [dir]`
   * Optional flags: `--encoding cl100k_base` (default `o200k_base`), `--compare` (encoding diff without `--full`), `--budget <N>` (warn & exit 2 if `raw_total > N`), `--json` (JSON output)
2. **Present a plain-English Pre-flight Report**:
   * **Verdict**: State the script's rating (`LIGHT` / `MODERATE` / `HEAVY` / `VERY_HEAVY`; in `--all-skills` mode, note the aggregate verdict reflects worst-case simultaneous load), raw vs. ~10% read-overhead total, context-window share, and whether `tiktoken` (exact BPE) or fallback heuristic ran.
   * **When tokens are paid** (only include sections that apply):
     * *Always-on*: skill frontmatter sent every turn.
     * *Per-trigger*: `SKILL.md` body loaded when invoked (note: footer `Per-trigger base (SKILL.md)` sums frontmatter + body; per-skill `[Activation]` and `--all-skills` `Body` are body-only).
     * *On-demand / extra docs*: bundled references, linked files, and extra target files.
     * *Scripts*: remind user executable scripts cost 0 tokens when run (only counted if read).
   * **Deep insights** (when present in output): highlight the heaviest Markdown `#`–`###` sections to split/trim, call out low `chars/token` density (`TOKEN_DENSE_FILE`), and note large `o200k_base` vs `cl100k_base` gaps (`ENCODING_DIVERGENCE`).
   * **Actionable guidance**: Translate only triggered `Diagnostics` flags into concrete next steps (skip rules that passed). For bloated docs/skills, suggest `/efficient` to trim prose or `/skill-auditor` for structural, trigger, or conflict audits.
3. **Edge cases**:
   * Missing or restricted path (exit 1): report any valid partial output alongside missing (`MISSING_PATH`) or rejected `.git/` or `.env*` (`RESTRICTED_PATH`) path(s), then ask for corrected location(s) (exit 1 overrides exit 2 if both occur).
   * Budget exceeded (exit 2 with report + `BUDGET_EXCEEDED`): `--budget <N>` checks `raw_total`; present the printed report and highlight the overrun (distinct from exit 2 `argparse` usage errors with no report).
   * Empty `--all-skills` result: if `--all-skills` finds 0 skills (`raw_total=0`), report that no `SKILL.md` files were found rather than reporting `LIGHT`.
   * Non-text/binary files skipped: note images/PDFs aren't counted in text tokens.
   * Fallback mode: keep the ~4 chars/token estimate useful (note `--full` still shows section hotspots); suggest `pip install tiktoken` when missing, or pre-caching the encoding / checking `--encoding` when offline cache is unavailable.
