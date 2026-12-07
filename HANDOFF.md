# Handoff
Updated: 2026-12-08

## Skill Auditor (`skill-auditor`) — UTC Report Naming & Cross-Machine Migration
- **State**: Phase 1 (UTC creation-timestamp naming + `.machine` removal) is updated in the repo, and Phase 2 (14 reports migrated in `~/.skill-auditor-report/`, `Machine` header stripped, `.machine` deleted) is done on the Fedora PC. Pending: cold Targeted self-audit of `skill-auditor`, skill sync, and Phase 2 migration on the other machine.
- **Decisions**:
  - Use prefix-first UTC creation timestamps: `<prefix>_<YYYYMMDD>T<HHMM>Z.md` (Windows-safe, frozen on Turn-2 in-place updates), `_02` on same-minute collisions (`_` > `.` in ASCII), and `<prefix>_<YYYYMMDD>-<NN>.md` / `<prefix>_undated-<NN>.md` fallbacks when UTC clock/date is unavailable.
  - Drop `.machine` and the `Machine` header bullet completely for machine-agnostic sorting; record UTC creation time in `Date` (`YYYY-MM-DDTHH:MMZ`) and never rely on OS `mtime` in `Prior-Report Lookup`.
  - Migrate legacy reports using file creation time (`Birth` on Linux / `CreationTime` on Windows) converted to UTC when it matches the report's recorded date (fallback: `Modify`/`LastWriteTime` if creation time was reset on sync/copy, or truthful date-only `<prefix>_<YYYYMMDD>-<NN>.md` if neither matches); update H1 token, `Report ID`, and `Date`, strip `- **Machine:**`, keep bodies untouched, and delete `.machine`.
- **Next**:
  1. Run a fresh-chat cold Targeted audit on `skills/skill-auditor/`, then sync via `./sync-sr.sh skill-auditor` (and clean up old `_<machine>-<N>.md` files in `docs/REPORT_skill-auditor/` before/after re-running `~/.skill-auditor-report/sync.sh` if needed).
  2. On the other machine (after pulling latest changes): sync the updated skill (`./sync-sr.sh skill-auditor` on Linux/WSL or `.\sync-sr.ps1 skill-auditor` on Windows).
  3. On the other machine: run Phase 2 migration on local `~/.skill-auditor-report/` (`%USERPROFILE%\.skill-auditor-report\` on Windows) — rename `<prefix>_<YYYYMMDD>_<machine>-<N>.md` to `<prefix>_<YYYYMMDD>T<HHMM>Z[_02].md` from UTC creation time, update H1/`Report ID`/`Date`, strip `- **Machine:**` headers, keep bodies untouched, and delete `.machine`.
- **Files**: `skills/skill-auditor/SKILL.md`, `skills/skill-auditor/references/report-and-prompts.md`, `docs/GUIDE_skill-auditor.md` *(plus local `~/.skill-auditor-report/` per machine)*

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
