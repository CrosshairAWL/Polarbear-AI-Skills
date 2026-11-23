# Handoff
Updated: 2026-11-23 | Branch: main

## Skill Auditor (`skill-audit`)
- **State**: Architecture and workflow drafted in discussion; paused before writing `skill-audit/SKILL.md` to refine design and incorporate additional rules.
- **Decisions**:
  - Separate `skill-audit` (behavioral reliability & stress-testing) from `efficient` (doc clarity & bloat trimming) with an explicit negative boundary.
  - Support two modes: **quick static audit** (default: trigger/overlap check, loopholes/ambiguity, temptation resistance, missing edge cases, rule conflicts, no-op bloat) and **deep behavioral audit** (opt-in: 3–5 scenarios covering happy path, edge case, boundary/temptation, near-miss trigger run in fresh isolated subagents with optional with-vs-without A/B comparison and binary pass/fail grading), plus repo-wide trigger collision check (`all`).
  - Keep read-only by default: output severity-ranked, evidence-backed findings (`Critical`/`Fail`, `Gap`, `Trim`) and minimal patch suggestions; only edit audited skills when asked.
  - Execute deep-mode tool tests in an isolated `/tmp/skill-audit-<skill>-<timestamp>/` fixture dir (or branched workspace) and clean up afterward; output chat summary + full report without polluting `git status`.
  - Keep any future saved regression test cases outside synced skill dirs (e.g., top-level `evals/`) so `sync-skills.sh` does not copy them into `~/.gemini/config/skills/`.
- **Blockers**: Open design decisions — default report destination (Antigravity artifact vs. `/tmp` path vs. gitignored repo folder), additional rules to add, and whether v1 should support saved regression cases.
- **Next**:
  1. Finalize open design decisions and collect any additional audit rules.
  2. Author `skill-audit/SKILL.md` (following `efficient/SKILL.md`), add it to `README.md`, and run `sync-skills.sh`.
  3. Dogfood `skill-audit` against `efficient/SKILL.md` (static + deep mode) to verify it works as intended.
- **Files**: `efficient/SKILL.md`, `README.md`, `sync-skills.sh`
