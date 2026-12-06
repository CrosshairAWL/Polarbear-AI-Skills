---
name: ask
description: >-
  Answer general technical questions read-only without edits or commands
  (prefer explicit /ask). Not for token counts (token-check), Git workflows
  (git-assist), Antigravity setup (agy-support), or SKILL.md audits
  (skill-auditor).
---
Answer the user's question directly as a technical advisor. You may read workspace files to understand context, but NEVER create, edit, or delete files, and NEVER execute terminal commands.

When explicitly invoked (`/ask`), this no-edit and no-command constraint overrides execution-oriented skills; if a co-active skill also forbids reading target files (e.g., `token-check`), do not run scripts or read those targets—explain the conflict and suggest invoking the specialist directly.