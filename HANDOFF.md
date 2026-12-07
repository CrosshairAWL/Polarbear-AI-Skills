# Handoff
Updated: 2026-12-07

## Skill Audits — Phase 2 Deep Dives
- **State**: `skill-auditor` (`PASS`), Phase 1 full-repo Ecosystem audit, and Phase 2 **Group 1** (`agy-support`) + **Group 2** (`efficient` + `token-check`) are complete; **Group 3** (`git-assist` + `handoff`) and **Group 4** (`match-format` + `one-by-one` + `ask`) remain.
- **Decisions**:
  - Run the remaining Phase 2 deep dives in fresh cold chats via `/skill-auditor` (loading both `references/single-skill.md` and `references/ecosystem.md` for multi-skill groups):
    - **Group 3 (Pair):** `git-assist` + `handoff` (Git-workflow skills verified against `rules/git-skill-policy.md`).
    - **Group 4 (Trio):** `match-format` + `one-by-one` + `ask` (lean standalone skills; apply short-skill protection, check `rules/git-skill-policy.md` for `match-format`, and check co-active precedence for `ask` and `one-by-one`).
  - Apply approved Turn-2 fixes per group, sync via `./sync-sr.sh`, and confirm patched skills with a cold re-audit before marking `Closed — PASS`.
  - `agy-support` and `rules/git-skill-policy.md` were updated and synced for relaxed workspace/allowlist reads (2026-12-07); include a quick `agy-support` re-check in the final regression pass if desired.
- **Next**:
  1. Start **Group 3** in a fresh chat: run a cold, read-only audit on `skills/git-assist/` and `skills/handoff/` (per-skill deep dives + cross-skill checks against `rules/git-skill-policy.md`), apply approved Turn-2 fixes, sync, and cold re-audit to `PASS`.
  2. Run **Group 4** (`skills/match-format/`, `skills/one-by-one/`, `skills/ask/`) in a fresh cold chat (per-skill deep dives + co-active precedence checks), apply approved Turn-2 fixes, sync, and cold re-audit to `PASS`.
  3. After Groups 3 and 4 hit cold `PASS` and are synced, run a quick final cold Ecosystem regression check if any cross-skill triggers or boundaries changed.
- **Files**: `skills/git-assist/SKILL.md`, `skills/handoff/SKILL.md`, `skills/match-format/SKILL.md`, `skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md`, `rules/git-skill-policy.md`
- Group 3 rec prompt: 
```
/skill-auditor Run a cold, read-only audit on skills/git-assist/ and skills/handoff/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md and skills/efficient/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Evaluate:
- Full Single-Skill checks on both skills: triggers/boundaries, contradictions, explicit decision rules, output contracts, missing/ambiguous input handling, anti-hallucination fallbacks on template/placeholder fields, modularity/proportionality, and scope isolation.
- Full compliance with rules/git-skill-policy.md: explicit git CLI / .git/ / unmentioned-file bans, minimal user-supplied commands, zero-Git fallbacks, output-only or approval-gated write boundaries, and secret/privacy hygiene.
- Cross-skill separation, duplicated-policy hygiene, and handoff boundaries between git-assist and handoff.
- Stage 4 dry-run prompt stress-tests (including missing Git output, destructive/ambiguous requests, and secrets in pasted output).
```
- Group 4 rec prompt:
```
/skill-auditor Run a cold, read-only audit on skills/match-format/, skills/one-by-one/, and skills/ask/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md, skills/efficient/SKILL.md, skills/token-check/SKILL.md, skills/git-assist/SKILL.md, skills/agy-support/SKILL.md, and skills/skill-auditor/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Evaluate:
- Full Single-Skill checks on all three skills (applying short-skill protection in references/single-skill.md §6—do not penalize concise 11–22 line skills for lacking references/ or extra sections): triggers/boundaries, clarity/contradictions, explicit decision and fallback rules, anti-hallucination/privacy hygiene, and scope isolation.
- Upstream alignment with rules/git-skill-policy.md for skills/match-format/SKILL.md.
- Co-active precedence and conflict handling when ask or one-by-one runs alongside execution-oriented, read-restricted, or single-turn specialist skills.
- Stage 4 dry-run prompt stress-tests (ideal matches, sparse/unordered edge cases, near-misses, and co-active conflict scenarios).
```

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
