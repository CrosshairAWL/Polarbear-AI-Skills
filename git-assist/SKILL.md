---
name: git-assist
description: >-
  Stage and commit local changes per repository contribution rules after
  read-only checks and confirmation; provide deployment-agnostic command
  guidance for all other Git operations.
---

# Git Assist

**Execution boundary:**
- **Read-only inspection**: Run automatically.
- **Execute (after confirmation only)**: Strictly `git add` and `git commit`.
- **Guidance only (never execute)**: All other Git commands (`push`, `fetch`, `pull`, `branch`, `switch`/`checkout`, `merge`, `rebase`, `reset`, `clean`, `prune`, `tag`, `stash`, `git config` writes). Print exact commands with plain-language risk notes for the user to run locally.

## Steps

1. **Inspect (read-only)**:
   * Run `git status`, `git diff --stat`, `git branch -vv`, `git remote -v`, `git config user.name` / `git config user.email`, and `git log -n 10 --oneline`.
   * Redact credentials/tokens in displayed remote URLs.
   * Flag potential secrets (`.env`, keys, tokens, credentials), unset `user.name`/`user.email`, or identity/remote mismatches. If identity needs fixing, stop and print the `git config` commands first.
2. **Draft staging & commit**:
   * **Commit rules**: Follow the repo's contribution/commit rules (`CONTRIBUTING.md`, `.github/CONTRIBUTING.md`, `git config commit.template`, commitlint/hooks) and `git log` conventions (prefixes, scopes, trailers). If none exist, use [CONTRIBUTING.md](CONTRIBUTING.md).
   * Inspect `git diff` and task context. Stage explicit files (modified tracked + clearly related new files); never propose `git add -A` when unrelated or sensitive untracked files exist. Suggest splitting unrelated changes.
   * If intent or file scope is unclear, ask with concrete options and a recommendation before proposing commands.
3. **Confirm before executing**:
   * Present one summary and **stop for approval**:
     * **Identity & Context**: `user.name <user.email>`, current branch, and remote/upstream if set (redacted)
     * **Scope**: files to stage, any skipped untracked files, and proposed commit message(s)
     * **Exact commands** (`git add ...`, `git commit ...`)
4. **Execute & guide**:
   * Run only approved `git add` / `git commit` commands, then verify with `git status`.
   * **Hooks & signing**: Never pass `--no-verify` unless explicitly requested. If signing/passphrase prompts or hooks block `git commit`, stop and print the exact command for the user to run locally.
   * **Guidance details**: Highlight risks on default/shared/deploy branches or destructive ops (`--force`/`--force-with-lease`, `push --delete`, `branch -D`, `rebase`, `reset --hard`, `clean -fd`). For branch cleanup, check both `git branch --merged` and `: gone]` refs from `git branch -vv`.
