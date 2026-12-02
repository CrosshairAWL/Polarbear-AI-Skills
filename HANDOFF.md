# Handoff
Updated: 2026-12-03 | Branch: main (unverified)

## Skill Auditor (`skill-auditor`)
- **State**: Drafted `skills/skill-auditor/SKILL.md` (80 lines), `references/single-skill.md` (54 lines), and `references/ecosystem.md` (45 lines) alongside `references/skill_auditor_baseline_reference.md`. Self-audit against the baseline returned **`REVISE` (0 Blockers | 4 Majors | 2 Minors)**; no audit fixes applied yet. *(Also updated `README.md` earlier this session for `agy-support`; `skill-auditor` is not yet in `README.md`.)*
- **Decisions**:
  - **Manual Git rename first**: User will run `git mv` externally (`rules/git-skill-policy.md` forbids agent Git ops): `git mv skills/skill-auditor/references/skill_auditor_baseline_reference.md skills/skill-auditor/references/audit-baseline.md`.
  - **Apply all audit findings (Major #1–#4, Minor #1–#2)** after the rename:
    - **Major #1 (Cross-reference alignment)**: Point `SKILL.md:20` to `references/audit-baseline.md`, and update `single-skill-rubric.md` / `ecosystem-rubric.md` in `audit-baseline.md` (`L16–17`, `L24–25`, `L36–37`, `L131`, `L141`) to `single-skill.md` / `ecosystem.md`.
    - **Major #2 — Option A (Single source of truth)**: Keep `SKILL.md` self-contained (~75 lines) as runtime owner of the 4-stage pipeline, severity/verdict contract, report template, and guardrails; trim duplicated contract/rubric sections from `audit-baseline.md` so it serves as optional architectural rationale + invocation patterns.
    - **Major #3 (Edge-case contracts)**: In `SKILL.md`, replace *"Omit empty severity subsections"* with flat ordering `Blocker -> Major -> Minor` (omit absent tiers; `None.` if zero total); label Targeted Mode verdicts `Scoped <PASS|REVISE|FAIL> (<focus>)` and omit `### Prompt Stress-Test` for structural-only checks; add Turn-2 Selective Apply rule (edit only approved IDs, leave skipped items untouched, output copy-paste patched text without file writes for pasted drafts).
    - **Major #4 (Policy dedup & soft heuristics)**: In `references/single-skill.md`, defer `L45` Git-skill check to any active upstream Git policy (e.g., `rules/git-skill-policy.md`) instead of restating it inline; soften numeric thresholds (`~250 chars`, `~500 lines`, `~100 lines` TOC at `L8, L20, L22`) to heuristics / defer to `efficient/SKILL.md`.
    - **Minor #1 (Deduplicate Stage 1/4 & Ecosystem matrix)**: Merge `SKILL.md` `## Intake & Mode Selection` (`L22–28`) into Stage 1 (`L32`), delegate Stage 4 (`L35–39`) to the loaded `references/` checklist to eliminate Ecosystem Stage 4 mismatch, and note Ecosystem Mode's optional `Trigger Collision Matrix` in `SKILL.md:72`.
    - **Minor #2 (Triggers & Cold-Context scope)**: Add *"stress-test triggers, or debug misfires"* to `SKILL.md` `description` (`L3–7`), and scope Cold-Context Guardrail #3 (`L78`) to same-session draft audits.
  - **Parked ecosystem note**: Negative boundaries with `efficient`, `token-check`, and `agy-support` are currently one-sided (they still mention auditing skills without routing behavioral/trigger audits to `skill-auditor`); `handoff/SKILL.md` also still instructs running `git status`/`git log` (candidate for a future `skill-auditor` check against `rules/git-skill-policy.md`).
- **Blockers**: Awaiting manual `git mv` of `skill_auditor_baseline_reference.md` -> `audit-baseline.md` before applying Major #1–#4 and Minor #1–#2.
- **Next**:
  1. **User (external terminal):** Run `git mv skills/skill-auditor/references/skill_auditor_baseline_reference.md skills/skill-auditor/references/audit-baseline.md`.
  2. **Agent (next session):** Apply Major #1–#4 (Option A for Major #2) and Minor #1–#2 across `SKILL.md`, `references/audit-baseline.md`, and `references/single-skill.md`.
  3. **Verify & ship:** Run a cold-context re-audit of `skill-auditor` in a fresh session, add `skill-auditor` to `README.md`, and sync with `./sync-sr.sh skill-auditor` / `.\sync-sr.ps1 skill-auditor`.
- **Files**: `skills/skill-auditor/SKILL.md`, `skills/skill-auditor/references/single-skill.md`, `skills/skill-auditor/references/ecosystem.md`, `skills/skill-auditor/references/skill_auditor_baseline_reference.md` *(pending rename to `audit-baseline.md`)*, `README.md`, `rules/git-skill-policy.md`

## Token Check (`token-check`) — Future Enhancements
- **State**: Core `token-check` skill is implemented and committed (`dc48fdf`, `eb4da33`) with tiered counting, link following, `--all-skills`, `--budget`, and `--full` (Markdown hotspots, BPE density, and encoding comparison); optional future enhancements parked below.
- **Decisions**:
  - Execute `scripts/count_tokens.py` via shell rather than reading target docs so neither target files nor the script source consume chat context.
  - Keep `tiktoken` optional with an automatic `~4 chars/token` offline fallback; unlock BPE `chars/token` density (`TOKEN_DENSE_FILE`) and `o200k_base` vs. `cl100k_base` comparison (`ENCODING_DIVERGENCE`) automatically when `tiktoken` is active.
  - Maintain a clear boundary with `efficient` (`token-check` measures and diagnoses bloat; `efficient` rewrites/trims docs).
- **Next**:
  1. Run `./sync-skills.sh token-check` to sync the `--full` update to `~/.gemini/config/skills/token-check/` (and optionally set up a dedicated venv + `TIKTOKEN_CACHE_DIR` for offline exact BPE counts).
  2. Add a before/after diff mode (`--compare-git` or `--baseline`) to quantify exact tokens saved after trimming docs with `/efficient`.
  3. Consider auto-detecting a dedicated skills venv (e.g., `~/.local/share/ai-skills-venv`) and rough PDF/image token estimates if needed in daily use.
- **Files**: `token-check/SKILL.md`, `token-check/scripts/count_tokens.py`, `README.md`, `sync-skills.sh`
