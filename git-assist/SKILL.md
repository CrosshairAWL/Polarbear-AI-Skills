---
name: git-assist
description: >-
  Assist with Git operations—staging, committing, pushing, branching, syncing,
  and pruning—with pre-flight checks, confirmation before state-changing
  commands, and safety guardrails for any repository (personal, work,
  self-hosted, cloud; SSH or HTTPS).
---

# Git Assist

Assume server-side protections may be absent or bypassed. Explain Git terms/risks in plain language and recommend the safest option.

## Steps

1. **Inspect read-only first**:
   * Run `git status`, `git diff --stat`, `git branch -vv`, `git remote -v`, and `git config user.name` / `git config user.email` (plus `git log -n 10 --oneline` when committing to match scope conventions).
   * **Identity & remote check**: Flag unset `user.name`/`user.email` or apparent identity/remote mismatches (e.g., personal vs. work domain). Never change `git config` without asking. Redact credentials/tokens in HTTPS remote URLs before displaying them.
   * **Secrets & pruning**: Flag potential secrets (`.env`, keys, tokens, credentials). When pruning/cleaning branches, list exact stale/merged refs first (`git branch --merged`, `git remote prune <remote> --dry-run`).
   * **Clarify when ambiguous**: Outside shorthands (`"add"`, `"update"`, `"commit"`, `"save"`), if intent, target branch, or files are unclear, stop after inspection and ask with concrete options plus a recommendation.
2. **Draft commits & workflows (when staging/committing)**:
   * **Shorthand package**: For those shorthands, propose one **stage → commit → push** plan unless narrowed (e.g., `"add only"`, `"commit only"`, `"don't push"`). Default to modified tracked files and clearly related new files; list other untracked/skipped files separately.
   * **Commit message**: Inspect `git diff` + task context. Use Conventional Commits (`feat|fix|docs|style|refactor|perf|test|build|ci|chore`), lowercase imperative header, no trailing period, and `!` / `BREAKING CHANGE:` when applicable.
   * **Scope priority**: shared task/feature/issue context (e.g., `fix(auth): ...`) → edited filename stem for standalone edits (e.g., `deploy.sh` → `refactor(deploy): simplify checks`) → omit scope only for repo-wide changes.
   * Suggest splitting unrelated changes into separate commits; never propose `git add -A` when untracked sensitive or unrelated files exist.
3. **Require confirmation before any state-changing command**:
   * Present one summary and **stop for approval**:
     * **Identity & Target**: `user.name <user.email>`, `<remote> (<redacted-url>)`, current/target branch
     * **Scope**: exact files to stage, branches/refs to create/delete/prune, and proposed commit message(s)
     * **Exact commands** to execute
   * **High-risk & destructive warnings**: Explicitly highlight impact for direct pushes to `main`/`master`/shared branches, remote deletions (`push --delete`), `branch -D`, `rebase`, `reset --hard`, `clean -fd`, `--force` / `--force-with-lease`, or `git prune` / `gc --prune=now`.
4. **Execute & verify**:
   * Run only approved commands, then confirm `git status` and branch state.
   * **Non-interactive network commands**: Use `GIT_TERMINAL_PROMPT=0` and `GIT_SSH_COMMAND="ssh -o BatchMode=yes"`. Never ask for credentials/passphrases in chat; if auth, passphrase, or host-key input is needed, stop and print the exact command for the user to run locally.
