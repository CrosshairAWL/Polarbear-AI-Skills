---
name: git-assist
description: >-
  Assist with Git operations—staging, committing, pushing, branching, syncing,
  and pruning—while enforcing strict pre-flight checks, confirmation before any
  state-changing command, and admin-safe guardrails for office self-hosted and
  personal repositories.
---

# Git Assist

Assume admin privileges on the office self-hosted Git mean server protections may not stop mistakes. Explain Git terms/risks in plain language and recommend the safest option.

## Steps

1. **Inspect read-only first**:
   * Run `git status`, `git diff --stat`, `git branch -vv`, `git remote -v`, and `git config user.name` / `git config user.email` (plus `git log -n 10 --oneline` when committing to match scope conventions).
   * **Identity & remote check**: Default/office identity is `Wilson Lisan <wilson.lisan@efisonlt.com>` (legacy HTTPS user: `wilson.lisan`). Flag personal vs. office email/remote mismatches immediately; propose fixing unset or mismatched office config in confirmation, and never overwrite an existing personal config without asking.
   * **Secrets & pruning**: Flag potential secrets (`.env`, keys, tokens, credentials). When pruning or cleaning branches, list exact stale/merged refs first (`git branch --merged`, `git remote prune <remote> --dry-run`).
   * **Clarify when ambiguous**: Outside known shorthands (`"add"`, `"update"`, `"commit"`, `"save"`), if intent, target branch, or files are unclear, stop after inspection and ask with concrete options plus a clear recommendation.
2. **Draft commits & package workflows (when staging/committing)**:
   * **Shorthand package**: For those shorthands, propose one **stage → commit → push** plan unless narrowed (e.g., `"add only"`, `"commit only"`, `"don't push"`). Default to modified tracked files and clearly related new files; list other untracked/skipped files separately.
   * **Commit message**: Inspect `git diff` + task context. Use Conventional Commits (`feat|fix|docs|style|refactor|perf|test|build|ci|chore`), lowercase imperative header, no trailing period, and `!` / `BREAKING CHANGE:` when applicable.
   * **Scope priority**: shared task/feature/issue context (e.g., `fix(bug-a): ...`) → edited filename stem for standalone edits (e.g., `slurm.sh` → `refactor(slurm): better formatting`) → omit scope only for repo-wide changes.
   * Suggest splitting unrelated changes into separate commits; never blindly propose `git add -A` when untracked sensitive or unrelated files exist.
3. **Require confirmation before any state-changing Git command**:
   * Present one clear summary and **stop to wait for approval**:
     * **Identity & Target**: `user.name <user.email>`, `<remote> (<url>)`, current/target branch
     * **Scope**: exact files to stage, branches/refs to create/delete/prune, and proposed commit message(s)
     * **Exact commands** to execute
   * **Admin & destructive warnings**: Explicitly warn and highlight impact for direct pushes to `main`/`master`/shared branches, remote deletions (`push --delete`), `branch -D`, `rebase`, `reset --hard`, `clean -fd`, `--force` / `--force-with-lease`, or `git prune` / `gc --prune=now`.
4. **Execute & verify**:
   * Run only approved commands, then confirm the resulting `git status` / branch state.
   * **Non-interactive network commands**: Use `GIT_TERMINAL_PROMPT=0` and `GIT_SSH_COMMAND="ssh -o BatchMode=yes"`. Never ask for passwords/passphrases in chat; if auth, passphrase, or host-key input is needed, stop immediately and print the exact command for the user to run in their terminal.
