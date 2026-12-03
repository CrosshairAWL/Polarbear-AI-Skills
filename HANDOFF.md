# Handoff
Updated: 2026-12-03 | Branch: main (unverified)

## Skill Auditor & Repo-Wide Skill Audit
- **State**: `skill-auditor` is patched and ready (`skills/skill-auditor/SKILL.md` 75 lines, `references/single-skill.md`, `references/ecosystem.md`), repo-only human guide created at `docs/skill-auditor.md`, and `README.md` updated. `skills/ask/SKILL.md` was audited (`FAIL` — 1 Blocker, 1 Major, 1 Minor; fixes not yet applied).
- **Decisions**:
  - Kept explicit `(efficient)` and `(token-check)` sibling boundaries in `SKILL.md` (Option A) for strict specialist routing; deferred general code/README negative boundary to smoke testing.
  - Moved human guide, glossary, and design rationale into repo-only `docs/skill-auditor.md` (0 agent tokens, skipped by sync scripts) and retired `skills/skill-auditor/references/audit-baseline.md`.
- **Next**:
  1. Run `git rm skills/skill-auditor/references/audit-baseline.md`, then sync with `./sync-sr.sh skill-auditor` (or `.\sync-sr.ps1 skill-auditor` on Windows).
  2. In a fresh session, run `/skill-auditor` in Ecosystem Mode across all skills under `skills/` to align symmetric boundaries (`skill-auditor` / `efficient` / `token-check`) and smoke-test the patched Ecosystem Mode.
  3. Work through per-skill audits and Turn-2 fixes in priority order: `ask` (already audited), `efficient` & `token-check`, `git-assist` & `handoff` (against `rules/git-skill-policy.md`, noting `handoff/SKILL.md` still mentions `git status`/`git log`), then `agy-support`, `match-format`, and `one-by-one`.
- **Files**: `skills/skill-auditor/SKILL.md`, `skills/skill-auditor/references/single-skill.md`, `skills/skill-auditor/references/ecosystem.md`, `docs/skill-auditor.md`, `README.md`, `skills/ask/SKILL.md`, `rules/git-skill-policy.md`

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
