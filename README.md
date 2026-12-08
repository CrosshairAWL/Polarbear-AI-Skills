# Polarbear AI Skills

Collection of AI skills, rules, and knowledge MDs for Polarbear's various usage based on Google Antigravity Hub and IDE. For active WIP and upcoming work, see `HANDOFF.md` (when present).

## Skills

| Skill | Purpose |
| --- | --- |
| [`agy-support`](skills/agy-support/SKILL.md) | Configure, troubleshoot, maintain, and design workflows, rules, or skills for Google Antigravity Hub and IDE across Fedora KDE and Windows 11. |
| [`ask`](skills/ask/SKILL.md) | Answer questions read-only; never edits files or runs commands. |
| [`efficient`](skills/efficient/SKILL.md) | Write, review, or tighten non-code docs (`SKILL.md`, `README.md`, rules, guides) for clarity and minimal bloat. |
| [`git-assist`](skills/git-assist/SKILL.md) | Guide Git workflows and output copy-pasteable commands, commit messages, and branch names from user-supplied context; never runs Git commands. |
| [`handoff`](skills/handoff/SKILL.md) | Create, update, or resume a current-state `HANDOFF.md` snapshot for multi-track WIP across sessions or machines. |
| [`match-format`](skills/match-format/SKILL.md) | Edit or add code/scripts matching inferred local style, or apply personal coding, comment, and terminal CLI preferences for new scripts ([Preferences](skills/match-format/references/coding-preferences.md)). |
| [`one-by-one`](skills/one-by-one/SKILL.md) | Execute or explain multi-step tasks strictly one step per turn, stopping after each for the user's next order. |
| [`skill-auditor`](skills/skill-auditor/SKILL.md) | Audit `SKILL.md` files or drafts for trigger defects, contradictions, bloat, and cross-skill conflicts ([Guide](docs/skill-auditor.md)). |
| [`token-check`](skills/token-check/SKILL.md) | Run a pre-flight LLM token count and context-bloat diagnostic for skills, docs, or folders via `tiktoken` (with offline fallback) without loading target files into context. |

## Rules

| Rule | Purpose |
| --- | --- |
| [`git-skill-policy`](rules/git-skill-policy.md) | Enforce no-`git`-tool ban, user-supplied diff/log inputs, zero-Git fallback, and privacy hygiene across Git-related skills. |

## Sync

Syncs `skills/*/SKILL.md` and `rules/*.md` to `~/.gemini/config/{skills,rules}` (override with `-d`/`--dest` or `-Dest`).

| Script | Platform | Sync all | Preview | Scope / targets |
| --- | --- | --- | --- | --- |
| [`sync-sr.sh`](sync-sr.sh) | Linux / macOS (`rsync`) | `./sync-sr.sh` | `./sync-sr.sh --dry-run` | `--skills`, `--rules`, `[TARGET...]` |
| [`sync-sr.ps1`](sync-sr.ps1) | Windows PowerShell (`robocopy`) | `.\sync-sr.ps1` | `.\sync-sr.ps1 -DryRun` | `-Skills`, `-Rules`, `[TARGET...]` |

- Skips repo-only files (`README.md`, `docs/`, `obsolete-skills/`, `.git/`) and leaves unmanaged destination skills/rules untouched.
- Cleans up deleted/renamed files inside synced skill folders; removed skills or rules must be deleted manually at the destination.
- Accepts bare target names (`git-assist`, `git-skill-policy`) or prefixed paths (`skills/<name>`, `rules/<file>`). Run `--help` / `-Help` for full usage.

