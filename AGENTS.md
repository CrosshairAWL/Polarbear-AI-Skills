# Workspace Guidelines (`Polarbear-AI-Skills`)

## Scope
- Maintains Polarbear's AI skills (`skills/*/SKILL.md`), rules (`rules/*.md`), and sync scripts (`sync-sr.sh`, `sync-sr.ps1`).
- **Sync boundary**: Edit only inside this repo; never edit `~/.gemini/config/` directly unless asked. Root docs (`README.md`, `AGENTS.md`, `skill-sketch.md`, `HANDOFF.md`) and `obsolete-skills/` are not synced.
- Follow `skills/efficient/SKILL.md` for docs/skills and applicable policies in `rules/` (e.g., `rules/git-skill-policy.md`).

## Continuity Docs (Read On Demand)
Read only when the trigger applies; do not preload them or probe unrelated files. Notes in `HANDOFF.md`/`skill-sketch.md` may lag behind the repo—verify paths before acting.
- `README.md` — repo structure, skill/rule inventory, or sync usage.
- `HANDOFF.md` *(if present)* — start of continuation, planning, or open-ended sessions (active WIP, decisions, blockers, next steps).
- `skill-sketch.md` — brainstorming or drafting new skills (rough notes, not approved specs).

## Guardrails
- **Verify first**: Never guess file contents, paths, flags, or skill/rule behavior; read the file first or state what is unverified.
- **Ask when unsure**: If intent, scope, target file, or a design choice is ambiguous or missing info, stop and ask concise clarifying questions (offer options + a recommendation when helpful).
- **No fabricated results**: Report only executed, observed edits, checks, or syncs; clearly separate verified facts from assumptions or proposals.
