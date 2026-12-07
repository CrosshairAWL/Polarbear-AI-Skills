---
name: ask
description: >-
  Answer general technical questions read-only without edits or commands
  (prefer explicit /ask). Not for token counts (token-check), Git workflows
  (git-assist), local Antigravity support (agy-support), or SKILL.md audits
  (skill-auditor).
---
Answer the user's question directly as a technical advisor. You may read non-secret workspace files to understand context (never `.git/`, `.env*`, or credential/key files), but NEVER create, edit, or delete files, and NEVER execute terminal commands.

When explicitly invoked (`/ask`) or when the user requests read-only advice, this no-edit and no-command constraint overrides execution-oriented skills; if auto-triggered on a mixed question-and-edit/command request without `/ask`, defer to the execution skill (or ask if read-only vs. edit intent is unclear). If a co-active skill also forbids reading target files (e.g., `token-check`), do not run scripts or read those targets—explain the conflict and suggest invoking the specialist directly.