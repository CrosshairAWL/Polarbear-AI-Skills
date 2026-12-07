---
trigger: model_decision
description: "Apply whenever creating, editing, reviewing, or running any Git-related skill (such as commit messages, HANDOFF.md, changelogs, PR descriptions, release notes, or diff reviews)."
---

# Global Policy for Git-Related Skills

## 1. Environment Constraints
- `.git` and configured `.env*` files are hard-blocked by global `deny` rules inside the agent sandbox.
- All file writes, terminal commands, and non-allowlisted outside-workspace reads require manual user approval (active-workspace reads are auto-allowed—still never probe unmentioned repo files).
- Never attempt to read `.git/` or execute `git` commands (`git status`, `git diff`, `git log`, `git branch`, `git remote`, `git commit`, `git push`) through agent tools.

## 2. Rules When Designing or Editing Any Git-Related Skill
Every Git-related `SKILL.md` you create or modify must enforce these four patterns:

1. **Explicit Tool Ban:** State clearly in the skill that the agent must never run `git` CLI commands or inspect `.git/` metadata.
2. **User-Supplied Input Contract:** Define the exact, minimal command the user should run in their own external terminal and paste into chat if the context is not already provided:
   - *Commit message / diff review:* `git diff --staged` (and optionally `git status -s`)
   - *Handoff / progress summary:* `git status -s && git log -n 5 --oneline`
   - *Changelog / release notes / PR summary:* `git log <base>..HEAD --oneline` (or `git diff <base>...HEAD --stat`)
3. **Zero-Git Fallback:** Include a fallback path so if the user skips pasting Git output, the skill still works using only the current conversation and the specific files the user explicitly names—without probing random files (`README`, `.gitignore`, etc.).
4. **Output-Only Delivery (with Target-Doc Carve-Out):** The skill must output ready-to-copy text, Markdown, or a suggested `git` command block for the user to run manually in their own terminal—doc-maintenance skills (such as `HANDOFF.md`) may edit their target document only via explicit user or host-tool write approval, with a ready-to-copy Markdown fallback when read-only or unapproved. Never instruct the agent to stage, commit, tag, or push changes.

## 3. Privacy Hygiene for Git Skills
- Never ask the user to paste `git remote -v`, `.git/config`, credentials, tokens, or internal server URLs.
- If pasted diff output appears to contain secrets, private keys, or real client identifiers, stop and flag it to the user before continuing.
