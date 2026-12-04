# Handoff
Updated: 2026-12-04 | Branch: main (unverified)

## Repo-Wide Skill Audit
- **State**: `skill-auditor` passed its cold Single-Skill audit (`PASS` — 0 Blockers, 0 Majors, 2 Minors), both Minors were applied in `skills/skill-auditor/SKILL.md` (95 lines), and the full log is saved at `audit-reports/skill-auditor_041226-2.md` (`Status: Patched — Pending Cold Re-Audit`). Ready to sync and audit the remaining 8 repo skills (`agy-support`, `ask`, `efficient`, `git-assist`, `handoff`, `match-format`, `one-by-one`, `token-check`).
- **Decisions**:
  - Audit the 8 other skills in a fresh chat using `rules/git-skill-policy.md` and `skills/skill-auditor/SKILL.md` frontmatter as read-only reference context (excluding `skill-auditor` itself, `audit-reports/`, `skill-sketch.md`, and `~/.gemini/config/`).
  - Keep earlier known items in mind during the audit: prior `skills/ask/SKILL.md` audit fixes are still unapplied, `skills/handoff/SKILL.md` still mentions `git status`/`git log` vs. `rules/git-skill-policy.md`, and `efficient`/`token-check` have one-sided `"auditing"`/`"audit"` wording vs. `skill-auditor`.
- **Next**:
  1. Sync updated `skill-auditor` to `~/.gemini/config/`: `./sync-sr.sh skill-auditor` (or `.\sync-sr.ps1 skill-auditor` on Windows). *(Optional: run a quick cold re-audit on `skills/skill-auditor/` first to close `audit-reports/skill-auditor_041226-2.md` as `Closed — PASS`.)*
  2. In a fresh chat, run the **Recommended Prompt** below (or split into Pass 1 Ecosystem-only → Pass 2 Single-Skill deep dives on `agy-support`, `git-assist`, `handoff`, `token-check`, `efficient`).
  3. Review findings, apply approved Turn-2 fixes per skill, and sync updated skills.
- **Recommended Prompt** *(fresh chat)*:
  ```text
  /skill-auditor Run a cold, read-only Ecosystem audit—including per-skill checks for each target—on the repo source skills under `skills/` apart from `skill-auditor`:
  - `skills/agy-support/`
  - `skills/ask/`
  - `skills/efficient/`
  - `skills/git-assist/`
  - `skills/handoff/`
  - `skills/match-format/`
  - `skills/one-by-one/`
  - `skills/token-check/`

  Use `rules/git-skill-policy.md` and the frontmatter of `skills/skill-auditor/SKILL.md` as read-only reference context (do not audit `skill-auditor` itself, and do not read `audit-reports/`, `skill-sketch.md`, or `~/.gemini/config/`).

  Pay extra attention to:
  - Pairwise trigger collisions and asymmetric negative boundaries (especially around `efficient`, `token-check`, `agy-support`, and `skill-auditor`).
  - `rules/git-skill-policy.md` compliance on Git-related skills (`git-assist`, `handoff`).
  - Short-skill protection (do not penalize concise skills like `ask`, `match-format`, or `one-by-one` for being short).
  - Keep findings strictly evidence-only without inflating style preferences into Majors or Blockers.
  ```
- **Files**: `skills/skill-auditor/SKILL.md`, `audit-reports/skill-auditor_041226-2.md`, `rules/git-skill-policy.md`, `skills/*/SKILL.md`

## Token Check (`token-check`) — Future Enhancements
- **State**: Core `token-check` skill is implemented and committed (`dc48fdf`, `eb4da33`) with tiered counting, link following, `--all-skills`, `--budget`, and `--full` (Markdown hotspots, BPE density, and encoding comparison); optional future enhancements parked below.
- **Decisions**:
  - Execute `scripts/count_tokens.py` via shell rather than reading target docs so neither target files nor the script source consume chat context.
  - Keep `tiktoken` optional with an automatic `~4 chars/token` offline fallback; unlock BPE `chars/token` density (`TOKEN_DENSE_FILE`) and `o200k_base` vs. `cl100k_base` comparison (`ENCODING_DIVERGENCE`) automatically when `tiktoken` is active.
  - Maintain a clear boundary with `efficient` (`token-check` measures and diagnoses bloat; `efficient` rewrites/trims docs).
- **Next**:
  1. Run `./sync-sr.sh token-check` to sync the `--full` update to `~/.gemini/config/skills/token-check/` (and optionally set up a dedicated venv + `TIKTOKEN_CACHE_DIR` for offline exact BPE counts).
  2. Add a before/after diff mode (`--compare-git` or `--baseline`) to quantify exact tokens saved after trimming docs with `/efficient`.
  3. Consider auto-detecting a dedicated skills venv (e.g., `~/.local/share/ai-skills-venv`) and rough PDF/image token estimates if needed in daily use.
- **Files**: `skills/token-check/SKILL.md`, `skills/token-check/scripts/count_tokens.py`, `README.md`, `sync-sr.sh`
