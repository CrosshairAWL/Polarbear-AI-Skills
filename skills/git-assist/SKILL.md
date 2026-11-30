---
name: git-assist
description: >-
  Inspect Git repos read-only and output copy-pasteable Git commands, commit
  messages, and branch names per repo conventions. Use for staging, commits,
  branches, push, sync, cleanup, or history edits; never runs mutating Git
  commands.
---

# Git Assist

**Read-only**: Run inspection commands only; never execute state-changing or network Git commands (including `fetch` and `branch`/`config` writes). Output exact copy-pasteable commands for the user to run locally.

## Steps

1. **Inspect**:
   * Run `git status`, `git diff --stat`, `git branch -vv`, `git remote -v`, `git config user.name`, `git config user.email`, and `git log -n 10 --oneline`.
   * Redact credentials in displayed remote URLs; flag potential secrets, unset `user.name`/`user.email`, or identity/remote mismatches (with `git config` fix commands).
2. **Determine conventions**:
   * Follow repo rules (`CONTRIBUTING.md`, `.github/CONTRIBUTING.md`, `git config commit.template`, commitlint/hooks), `git log`, and existing branches.
   * **Fallback** (Conventional Commits — `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`): imperative header `<type>[(<scope>)][!]: <subject>` (no trailing period; `BREAKING CHANGE:` footer if needed); branches `<type>/[<scope>-]<short-subject>` in lowercase kebab-case with a single `/` and no `!`.
3. **Recommend commands**:
   * **Staging & commits**: Inspect `git diff` and context. Recommend explicit `git add <files>` (list skipped untracked files; never `git add -A` with unrelated/sensitive untracked files), suggest splitting unrelated changes, and draft matching `git commit` message(s).
   * **Branching & other ops**: Recommend `git switch -c ...` and exact commands for push, sync, prune, config, or history edits. For cleanup, check `git branch --merged` and `: gone]` from `git branch -vv`.
   * **Risks & ambiguity**: Warn in plain language for default/shared/deploy branches or destructive/history-rewriting ops. If intent or scope is unclear, ask with options and a recommendation before printing final commands.
