---
name: git-assist
description: >-
  Inspect Git repositories read-only and recommend commit messages, branch
  names, and copy-pasteable Git commands per repository contribution rules—never
  executing state-changing Git operations.
---

# Git Assist

**Read-only only**: Run read-only inspection commands; never execute state-changing Git commands (`add`, `commit`, `push`, `fetch`, `pull`, `branch`, `switch`/`checkout`, `merge`, `rebase`, `reset`, `clean`, `prune`, `tag`, `stash`, `config` writes). Output exact copy-pasteable commands for the user to run locally.

## Steps

1. **Inspect (read-only)**:
   * Run `git status`, `git diff --stat`, `git branch -vv`, `git remote -v`, `git config user.name` / `git config user.email`, and `git log -n 10 --oneline`.
   * Redact credentials/tokens in displayed remote URLs.
   * Flag potential secrets (`.env`, keys, tokens, credentials), unset `user.name`/`user.email`, or identity/remote mismatches (include `git config` fix commands if needed).
2. **Determine conventions**:
   * Follow the repo's own contribution/commit/branch rules (`CONTRIBUTING.md`, `.github/CONTRIBUTING.md`, `git config commit.template`, commitlint/hooks) and `git log` / existing branch conventions.
   * If none exist, use [CONTRIBUTING.md](CONTRIBUTING.md).
3. **Recommend commands**:
   * **Staging & commits**: Inspect `git diff` and task context. Recommend explicit `git add <files>` (list skipped untracked files separately; never recommend `git add -A` when unrelated or sensitive untracked files exist), suggest splitting unrelated changes, and draft matching `git commit` message(s).
   * **Branching & all other ops**: Recommend matching branch names (`git switch -c ...`) and exact commands for push, sync, prune, config, or history edits. Highlight risks in plain language for default/shared/deploy branches or destructive ops (`--force`/`--force-with-lease`, `push --delete`, `branch -D`, `rebase`, `reset --hard`, `clean -fd`). For branch cleanup, check both `git branch --merged` and `: gone]` refs from `git branch -vv`.
   * If intent or file scope is unclear, ask with concrete options and a recommendation before printing final commands.
