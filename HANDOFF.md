# Handoff
Updated: 2026-12-07

## Skill Audits — Phase 2 Deep Dives
- **State**: `skill-auditor` passed cold Single-Skill audit (`PASS` — 0B/0M/0m, synced to `~/.gemini/config/skills/skill-auditor/`), and Phase 1 full-repo Ecosystem Mode audit (cross-skill pass across the other 8 skills) was completed in a separate chat; ready to start Phase 2 focused deep dives.
- **Decisions**:
  - Run Phase 2 in 4 focused groups (each in a fresh cold chat via `/skill-auditor`) rather than one large deep-audit chat:
    1. **Group 1 (Solo):** `agy-support` (`SKILL.md` + `references/` files; volatile OS/model/path baselines).
    2. **Group 2 (Pair):** `efficient` + `token-check` (doc/weight workflow + `scripts/count_tokens.py` alignment).
    3. **Group 3 (Pair):** `git-assist` + `handoff` (Git-workflow skills verified against `rules/git-skill-policy.md`).
    4. **Group 4 (Trio):** `match-format` + `one-by-one` + `ask` (lean standalone skills; include `rules/git-skill-policy.md` for `match-format`).
  - Apply approved fixes in Turn 2 per group, sync via `./sync-sr.sh`, and confirm each patched skill with a cold re-audit before treating it as `Closed — PASS`.
- **Next**:
  1. Start **Group 1** in a fresh chat: run a cold, read-only Single-Skill audit on `skills/agy-support/` (including its `references/` files), apply approved Turn-2 fixes, sync, and cold re-audit to `PASS`.
  2. Run **Group 2** (`efficient` + `token-check`), **Group 3** (`git-assist` + `handoff`), and **Group 4** (`match-format` + `one-by-one` + `ask`) in fresh cold chats (checking any deferred items from Phase 1's Ecosystem report before each group).
  3. After all 4 groups pass cold re-audit and are synced, run a quick final cold Ecosystem regression check if any cross-skill triggers or boundaries changed.
- **Files**: `skills/agy-support/SKILL.md`, `skills/efficient/SKILL.md`, `skills/token-check/SKILL.md`, `skills/git-assist/SKILL.md`, `skills/handoff/SKILL.md`, `skills/match-format/SKILL.md`, `skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md`, `rules/git-skill-policy.md`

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
