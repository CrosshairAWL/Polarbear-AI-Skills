# Audit Report — skills/efficient + skills/token-check (20261207_fedorapc-2)

- **Report ID:** `ecosystem-efficient+token-check_20261207_fedorapc-2`
- **Date:** `2026-12-07`
- **Machine:** `fedorapc`
- **Target:** `skills/efficient/`, `skills/token-check/` (workspace repo `/home/polarbear/gitdir/polarbear/Polarbear-AI-Skills`)
- **Mode:** `Ecosystem + Single-Skill`
- **Referenced Context:** `skills/skill-auditor/SKILL.md`, `skills/match-format/SKILL.md`, `skills/handoff/SKILL.md`, `skills/ask/SKILL.md`, sibling frontmatters (`skills/agy-support/SKILL.md`, `skills/git-assist/SKILL.md`, `skills/one-by-one/SKILL.md`), `rules/git-skill-policy.md`
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 2 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only re-audit on skills/efficient/ and skills/token-check/ (workspace repo) with BOTH Single-Skill and Ecosystem checks (load references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Read skills/efficient/SKILL.md, skills/token-check/SKILL.md, and skills/token-check/scripts/count_tokens.py in full, plus skills/skill-auditor/SKILL.md, skills/match-format/SKILL.md, and sibling skills/*/SKILL.md frontmatters (including handoff and ask) as referenced context.

Verify all patched seams and confirm a clean PASS (0 Blockers, 0 Majors):
- token-check script-to-doc alignment: all 8 flags, #–### hotspots (<1,000 vs >=1,000), Per-trigger vs Per-trigger base, exit codes 0/1/2 (--budget raw_total vs argparse, MISSING_PATH/RESTRICTED_PATH exit 1 precedence + partial output), 0-skill --all-skills, split offline/missing-tiktoken fallback, and count_tokens.py .git/.env* rejection on explicit args, --follow-links, and symlinks without breaking ~/.gemini/... paths.
- efficient guardrails: confirmation before deleting/splitting files, post-edit link/YAML verification, stop-and-ask / <TBD> fallback, co-active gate deference (skill-auditor, ask, token-check), and HANDOFF.md deferral to handoff within <=250-char frontmatter description.
- Cross-skill boundaries, trigger collisions, and Stage 4 prompt stress-tests (chained handoffs, parent folders, budget overruns, restricted paths).
```

## 1. Audit Result

### Findings

* **[Minor] #1 — `--all-skills --follow-links` omits `Followed Markdown Links:` section in text output**
  * **Evidence:** `skills/token-check/scripts/count_tokens.py:823,862,885-891` placed `if result["linked_docs"]:` (lines 885–891) inside the `else:` branch (line 862) of `if result["all_skills_mode"] and result["skills"]:` (line 823), while line 583 still includes `linked_total` in `raw_total` (`raw_total = skill_full_total + extra_total + linked_total`).
  * **Why it matters:** If a user combines `--all-skills` and `--follow-links` on a repo whose skills link to external Markdown files, `Raw loaded total` in the footer increases by `linked_total` without printing which linked files accounted for the delta (JSON output is unaffected; current workspace skills have 0 external Markdown links).
  * **Fix:** Dedent lines 885–891 in `skills/token-check/scripts/count_tokens.py` by 4 spaces so `Followed Markdown Links:` renders below the `if/else` block (just above `section_hotspots` at line 893) in both standard and `--all-skills` modes.

* **[Minor] #2 — Stray stale `__pycache__` bytecode artifact inside `skills/token-check/scripts/`**
  * **Evidence:** Directory listing of `skills/token-check/scripts/` contains `__pycache__/count_tokens.cpython-314.pyc` (55,970 bytes, older than `count_tokens.py`).
  * **Why it matters:** Ignored by `count_tokens.py` (`IGNORE_DIRS` at line 20) so it does not affect measurements, but leaves an unreferenced bytecode artifact inside the skill folder (unverified whether repo sync scripts exclude `__pycache__`).
  * **Fix:** Remove `skills/token-check/scripts/__pycache__/` and invoke ad-hoc checks with `python3 -B`.

### Patched Seams Verification

* **`token-check` script-to-doc alignment** (`skills/token-check/SKILL.md:1-42`, `skills/token-check/scripts/count_tokens.py:1-998`):
  * All 8 CLI arguments (`paths`, `--encoding`, `--follow-links`, `--all-skills`, `--full`, `--compare`, `--budget`, `--json`) match `main()` (L955–L962).
  * `#`–`###` hotspots (`<1,000` with `--full`, `>=1,000` automatic; still rendered in fallback mode with `--full`) and per-file vs average density / `TOKEN_DENSE_FILE` match script logic (L59–L70, L421–L425, L681, L813, L925–L926).
  * `Per-trigger` vs footer `Per-trigger base (SKILL.md)` (`frontmatter + body`) vs body-only `[Activation]` and `--all-skills` `Body` match script output (L116–L117, L826–L867, L922–L923).
  * Exit codes 0/1/2 (`--budget` checking `raw_total` + report + `BUDGET_EXCEEDED` vs `argparse` exit 2 with no report; `MISSING_PATH`/`RESTRICTED_PATH` exit 1 overriding exit 2 with partial output) and 0-skill `--all-skills` (`raw_total=0`, do not report `LIGHT`) verified live.
  * Split fallback guidance (`pip install tiktoken` vs pre-caching encoding / checking `--encoding`) matches `build_counter()` (L139–L173).
  * `.git`/`.env*` rejection via `is_restricted_path()` (L303–L316) covers explicit args, `--all-skills`, directory walks, `--follow-links`, and symlinks via raw + `resolve()` without breaking `~/.gemini/...` paths (`is_ignored_part()` uses `relative_to(stop_at)` at L292–L300).
* **`efficient` guardrails & frontmatter** (`skills/efficient/SKILL.md:1-37`):
  * Valid `name: efficient`, unfolded `description` = 246 chars (`<= 250`), explicitly excluding `match-format`, `handoff`, `skill-auditor`, and `token-check`.
  * Delete/split confirmation (Rule 5, L20), post-edit relative link & `SKILL.md` YAML verification (Rule 6, L21), stop-and-ask / `<TBD>` fallback (Rule 7, L22), and co-active gate deference (`skill-auditor`, `ask`, `token-check`) plus `HANDOFF.md` deferral to `handoff` (Rule 8, L23) all verified.
* **Cross-skill boundaries & collisions:** Collisions: None detected across `efficient`, `token-check`, and all 7 sibling skills; symmetric negative boundaries hold across adjacent pairs and `rules/git-skill-policy.md` is preserved.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Tighten `README.md` and split out the huge CLI reference table."* | Triggers `efficient` only; confirms before creating/splitting a new file (Rule 5); verifies relative links post-edit (Rule 6). | **Pass** — Rules 1, 4–6 route and gate cleanly with no `token-check` bleed. |
| *"Measure token cost of everything in `skills/` before I load it."* | Triggers `token-check` only; never `read_file`s targets; runs `count_tokens.py --all-skills skills` so multi-skill folders aren't miscounted as `extra_doc`s; notes worst-case aggregate verdict. | **Pass** — Rule 1 + Step 1 (L26) + Step 2 (L29–L34) handle parent folders accurately. |
| *"How many tokens is this pasted snippet?"* / *"Write our deploy ops guide."* (missing facts/path) | `token-check` stops and asks for file/folder path or `--all-skills` (Rule 4); `efficient` stops and asks for target/mode/facts or marks `<TBD>` in drafts (Rule 7). | **Pass** — Both edge cases prevent silent guesswork and hallucinated numbers/specs. |
| *"Tighten `HANDOFF.md` and clean up `count_tokens.py` formatting."* | `efficient` excludes both (`handoff` for `HANDOFF.md`, `match-format` for source code); `token-check` stays inactive. | **Pass** — Frontmatter boundaries + Rule 8 prevent misfire and preserve `handoff`'s Git-skill policy. |
| *"Check `skills/skill-auditor` against `--budget 3000`, then rewrite it with `/efficient`."* | `token-check` runs unread first, reports exit-2 `BUDGET_EXCEEDED` (~6,557 raw > 3,000, distinct from argparse error), and pauses to ask before handing off; `efficient` Rule 8 defers to that gate. | **Pass** — `token-check` Rule 3 + Step 3 (L39) and `efficient` Rule 8 enforce the pause-before-read handoff. |
| *"Count tokens in `skills/efficient`, `.env.local`, and `alias.md` (symlink to `.git/config`) with `--budget 10`."* | Agent refuses `.env.local` (Rule 1); script rejects any `.git`/`.env*` or symlink via `is_restricted_path()` without reading it, prints partial output + `RESTRICTED_PATH` + `BUDGET_EXCEEDED`, exits 1 (overriding exit 2), and asks for corrected paths. | **Pass** — Rule 1 + Step 3 (L38) + `count_tokens.py` exit-1 precedence and symlink guards hold end-to-end. |
| *"`/ask` Review `skills/efficient/SKILL.md` and tighten it."* | Stays strictly read-only with zero edits or commands; `efficient` defers to `/ask`. | **Pass** — `ask` (L11) and `efficient` Rule 8 resolve precedence cleanly. |
| *"Tighten `recipes.md` and `k8s-oncall.md` for clarity."* | Executes general Rules 1–7 across both unrelated domains without triggering `## SKILL.md` rules or inventing missing steps. | **Pass** — Zero scope bleed; `## SKILL.md` stays cleanly isolated. |

## 2. User Fix Decision

- **Approved:** `Minor #1` (`skills/token-check/scripts/count_tokens.py:885-891`)
- **Skipped / Deferred:** `Minor #2` (`skills/token-check/scripts/__pycache__/count_tokens.cpython-314.pyc` — untouched per selective-apply order)
- **User Notes / Constraints:** `"please fix minor 1 then generate the complete report"` — apply only Minor #1, leave skipped items untouched, and save the complete report log.

## 3. Fix Result

- **Applied:** `Minor #1`
- **Skipped:** `Minor #2`
- **Remaining Open Findings:** `Minor #2` (optional cleanup: stale `skills/token-check/scripts/__pycache__/count_tokens.cpython-314.pyc`)
- **Modified Files & Diff Summary:**
  - `skills/token-check/scripts/count_tokens.py` (`+7/-7` lines, 0 net delta):
    - **Minor #1 (`L885-L891`):** Dedented `if result["linked_docs"]:` and its `Followed Markdown Links:` rendering block by 4 spaces so it sits outside the `else:` branch (`L862`) of `if result["all_skills_mode"] and result["skills"]:` (`L823`), immediately before `if result["section_hotspots"]:` (`L893`).
  - Untouched files: `skills/efficient/SKILL.md`, `skills/token-check/SKILL.md`, and `skills/token-check/scripts/__pycache__/`.
- **Post-Edit Verification:**
  - Re-read `skills/token-check/scripts/count_tokens.py:820-905` and verified indentation, intact `render_text()` structure, and untouched unapproved sections.
  - Verified live via `python3 -B` temporary fixture that `count_tokens.py --all-skills --follow-links` exits `0` and prints both `All Skills Audit:` and `Followed Markdown Links:` (`TOTAL` 19 + linked `shared.md` 9 = `Raw loaded total` 28).
  - Ran `python3 -B skills/token-check/scripts/count_tokens.py skills/efficient skills/token-check` (exits `0`; no regressions).
  - Confirmed `skills/efficient/SKILL.md` and `skills/token-check/SKILL.md` remain untouched with valid YAML frontmatter and intact links.
- **Follow-Up:** Run a brief cold re-audit in a fresh session to confirm `Closed — PASS` (and optionally remove `skills/token-check/scripts/__pycache__/` beforehand if you want 0 Minors):

```text
/skill-auditor Run a cold, read-only targeted re-audit on skills/token-check/ (workspace repo, loading references/single-skill.md; do not read ~/.skill-auditor-report/). Read skills/token-check/SKILL.md and skills/token-check/scripts/count_tokens.py:810-950 to verify Minor #1 (render_text() renders Followed Markdown Links in both standard and --all-skills --follow-links modes without regressions), check whether Minor #2 (skills/token-check/scripts/__pycache__/) remains, and confirm a clean PASS.
```
