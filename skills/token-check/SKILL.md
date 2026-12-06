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

1. **Never `read_file` targets**: Pass all user-specified skills, files, or folders directly to `scripts/count_tokens.py` so measuring doesn't burn context.
2. **Resolve script path**: Run `python3 <skill-dir>/scripts/count_tokens.py` using this skill's directory (e.g., `skills/token-check/scripts/count_tokens.py` in repo or `~/.gemini/config/skills/token-check/scripts/count_tokens.py` when installed).

## Steps

1. **Run the counter**:
   * Skill + extra docs: `python3 <skill-dir>/scripts/count_tokens.py <skill-or-file>...`
   * **Full insight** (when user asks for *full insight*, deep breakdown, hotspots, density, or tokenizer comparison): add `--full` (enables Markdown `##` section hotspots + BPE `chars/token` density & `o200k_base` vs `cl100k_base` comparison when `tiktoken` is active).
   * Follow relative Markdown links: add `--follow-links`
   * Audit all skills in a repo: `python3 <skill-dir>/scripts/count_tokens.py --all-skills [dir]`
   * Optional flags: `--encoding cl100k_base` (default `o200k_base`), `--compare`, `--budget <N>`, `--json`
2. **Present a plain-English Pre-flight Report**:
   * **Verdict**: State the script's rating (`LIGHT` / `MODERATE` / `HEAVY` / `VERY_HEAVY`), raw vs. ~10% read-overhead total, context-window share, and whether `tiktoken` (exact BPE) or fallback heuristic ran.
   * **When tokens are paid** (only include sections that apply):
     * *Always-on*: skill frontmatter sent every turn.
     * *Per-trigger*: `SKILL.md` body loaded when invoked.
     * *On-demand / extra docs*: bundled references, linked files, and extra docs A/B/C.
     * *Scripts*: remind user executable scripts cost 0 tokens when run (only counted if read).
   * **Deep insights** (when present in output): highlight the heaviest Markdown `##` sections to split/trim, call out low `chars/token` density (`TOKEN_DENSE_FILE`), and note large `o200k_base` vs `cl100k_base` gaps (`ENCODING_DIVERGENCE`).
   * **Actionable guidance**: Translate only triggered `Diagnostics` flags into concrete next steps (skip rules that passed). For bloated docs/skills, suggest `/efficient` to trim prose or `/skill-auditor` for structural, trigger, or conflict audits.
3. **Edge cases**:
   * Missing path (exit 1): report missing path and ask for corrected location.
   * Non-text/binary files skipped: note images/PDFs aren't counted in text tokens.
   * Fallback mode (`tiktoken` missing or offline cache unavailable): keep the estimate useful and mention `pip install tiktoken` for exact counts.
