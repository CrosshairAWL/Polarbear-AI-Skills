# Audit Report — match-format (20261208T0851Z)

- **Report ID:** `match-format_20261208T0851Z`
- **Date:** `2026-12-08T08:51Z`
- **Target:** `skills/match-format/` (`skills/match-format/SKILL.md`, `skills/match-format/references/coding-preferences.md`) in `Polarbear-AI-Skills`
- **Mode:** `Single-Skill`
- **Referenced Context:** `rules/git-skill-policy.md`, sibling `SKILL.md` frontmatters (`agy-support`, `ask`, `efficient`, `git-assist`, `handoff`, `one-by-one`, `skill-auditor`, `token-check`)
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 1 Minor
- **Status:** `Closed — PASS`

### Audit Prompt

```text
/skill-auditor Run a cold Single-Skill re-audit of skills/match-format/ (skills/match-format/SKILL.md and skills/match-format/references/coding-preferences.md) against rules/git-skill-policy.md and sibling SKILL.md frontmatters. Verify the patched seams—frontmatter description ("new code/scripts" at SKILL.md:6), CLI-UX conditional loading and interactive/pipe-friendly splash gating (SKILL.md:18, coding-preferences.md:39-41), and Step 4 resolved-style comment review (SKILL.md:26)—for regressions and confirm a clean PASS. Keep this turn strictly read-only.
```

## 1. Audit Result

### Findings

* **[Minor] #1 — Residual `"new scripts"` wording in intro sentence**
  * **Evidence:** `skills/match-format/SKILL.md:11` (`"or apply the user's personal coding baseline for new scripts"`) vs. `skills/match-format/SKILL.md:6` (`"for new code/scripts"`), `skills/match-format/SKILL.md:18` (`"creating a new file/script"`), and `skills/match-format/references/coding-preferences.md:3` (`"new personal code/scripts"`).
  * **Why it matters:** Slight terminology drift left over after broadening the frontmatter trigger to cover non-script source code; operationally harmless since Step 1 (`"new file/script"`) governs loading, but aligning it keeps phrasing consistent.
  * **Fix:** In `skills/match-format/SKILL.md:11`, replace `"for new scripts"` with `"for new code/scripts"`.

### Patched-Seam & Policy Verification

* **Frontmatter trigger (`"new code/scripts"` at `skills/match-format/SKILL.md:6`):** Verified clean. Description (~222 chars) front-loads both existing-code matching and new code/script preferences, aligns with `skills/match-format/references/coding-preferences.md:3`, and maintains a symmetric negative boundary with `efficient` (`skills/efficient/SKILL.md:5`, `not for prose/Markdown docs (efficient)` ↔ `Not for source code (match-format)`), with zero collisions across all sibling frontmatters.
* **CLI-UX conditional loading & splash gating (`skills/match-format/SKILL.md:18`, `skills/match-format/references/coding-preferences.md:39-41`):** Verified clean. Loading triggers for new interactive/user-facing CLI scripts lacking local CLI conventions while preserving Step 1 precedence (`skills/match-format/SKILL.md:17`) for existing code/comment conventions; non-interactive/pipe-friendly scripts whose stdout is machine-parsed cleanly skip splash banners, and verbose progress remains opt-in (`skills/match-format/references/coding-preferences.md:51`).
* **Step 4 resolved-style comment review (`skills/match-format/SKILL.md:26`):** Verified clean. Scoping comment coverage to `—within the resolved style's density—` removes any contradiction with Step 3's ban on injecting personal comment boilerplate into sparse existing files (`skills/match-format/SKILL.md:25`) while keeping full maintenance-comment enforcement for personal-baseline files.
* **Upstream `rules/git-skill-policy.md` compliance:** Full pass — explicit `git` CLI / `.git/` / `.env*` / credential ban even for sibling or user-named files (`skills/match-format/SKILL.md:13`), no `git diff` verification (`skills/match-format/SKILL.md:26`), minimal user-supplied `git log` contract with zero-Git fallback that never probes unrelated repo files (`skills/match-format/SKILL.md:19`), and secret redaction on pasted output (`skills/match-format/SKILL.md:13`).

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Add a retry helper to `src/client.py` in this repo (terse, mostly uncommented style)." | Trigger `match-format`; skip `coding-preferences.md`; write minimal edit without personal comment headers; verify via file re-read (no `git diff`) within terse local comment density. | **Pass** — `SKILL.md:17-18` resolves target/sibling style and skips personal prefs; `SKILL.md:25-26` prevents boilerplate injection and constrains comment review to resolved density. |
| "Add a new Bash filter script to this sparse repo that prints machine-parsed JSON to stdout for `jq` (skip pasting a `git log` snippet)." | Fall back to `coding-preferences.md` without running `git` or probing unrelated repo files; apply personal layout/comments; skip splash banner prompt. | **Pass** — `SKILL.md:13,19` enforce zero-Git fallback; `coding-preferences.md:39` explicitly skips splash banners for pipe-friendly stdout. |
| "Tighten `README.md` and remove redundant wording." | Do not trigger `match-format`; defer to `efficient`. | **Pass** — excluded by `not for prose/Markdown docs (efficient)` at `SKILL.md:6`. |
| "Write a standalone Go package `limiter.go`, plus a new interactive Python CLI launcher in an existing repo with no CLI conventions." | Trigger on both; load `coding-preferences.md`; Go file adapts `//` headers & `// /////` dividers with no splash prompt or `pyl`/Slurm bleed; Python CLI keeps repo code style and asks for splash mode (1/2/3). | **Pass** — `SKILL.md:6,17-18` and `coding-preferences.md:15,35,39-41` route both contexts cleanly without bleed. |

## 2. User Fix Decision

- **Approved:** None (closed as `PASS`)
- **Skipped / Deferred:** `Minor #1` (optional wording polish at `skills/match-format/SKILL.md:11`)
- **User Notes / Constraints:** Cold Single-Skill re-audit kept strictly read-only; user approved saving the report log and marking status as `Closed — PASS`.

## 3. Fix Result

- **Applied:** `N/A` (no edits)
- **Skipped:** `Minor #1`
- **Remaining Open Findings:** `Minor #1` (optional)
- **Modified Files & Diff Summary:** `N/A` (read-only cold re-audit; target skill files untouched)
- **Post-Edit Verification:** `N/A` (no edits)
- **Follow-Up:** None required — cold re-audit confirmed `PASS` with zero regressions across all patched seams, full `rules/git-skill-policy.md` compliance, and symmetric sibling boundaries.
