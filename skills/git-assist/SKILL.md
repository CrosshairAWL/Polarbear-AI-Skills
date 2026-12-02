---
name: git-assist
description: >-
  Guide Git workflows and output copy-pasteable Git commands, commit messages,
  and branch names from user-supplied context. Use for staging, commits,
  branches, push, sync, cleanup, or history edits; never runs Git commands or
  reads .git/.
---

# Git Assist

**Output-only & tool ban**: Never run any `git` CLI command, read `.git/`, or probe unmentioned repo files (`CONTRIBUTING.md`, `README`, `.gitignore`, hooks). Output only copy-pasteable commands, commit messages, branch names, or guides for the user to run locally.

## Privacy Hygiene

* Never ask the user to paste `git remote -v`, `.git/config`, credentials, tokens, or internal server URLs. For identity/remote fixes, output parameterized templates (e.g. `git config user.email "<email>"`).
* If pasted output contains potential secrets, private keys, or real client identifiers, **stop and flag it** before continuing.

## Steps

1. **Gather context (only if missing)**:
   * Ask the user to run the minimal needed command in their own terminal and paste the output:
     * **Staging / commits / diff review**: `git diff --staged` (optionally `git status -s`)
     * **Branching / cleanup**: `git branch -vv` (add `git branch --merged` for cleanup)
     * **Sync / history / PR or changelog**: `git log -n 10 --oneline` or `git log <base>..HEAD --oneline` (or `git diff <base>...HEAD --stat`)
   * **Zero-Git fallback**: If the user skips pasting Git output or asks a general Git question, proceed using only the current conversation and explicitly user-named files, giving a command guide with `<placeholders>`.
2. **Determine conventions**:
   * Match patterns visible in pasted `git log` / branch output or rules the user explicitly provides.
   * **Fallback** (Conventional Commits — `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`): imperative header `<type>[(<scope>)][!]: <subject>` (no trailing period; `BREAKING CHANGE:` footer if needed); branches `<type>/[<scope>-]<short-subject>` in lowercase kebab-case with a single `/` and no `!`.
3. **Output commands & guidance**:
   * **Staging & commits**: Recommend explicit `git add <files>` (list skipped untracked files; never `git add -A` with unrelated/sensitive untracked files), suggest splitting unrelated changes, and draft matching `git commit` command(s).
   * **Branching & other ops**: Recommend `git switch -c ...` and exact (or `<placeholder>`-templated) commands for push, sync, prune, config, or history edits. For cleanup, reference merged branches and `: gone]` upstreams from user-pasted output.
   * **Risks & ambiguity**: Warn in plain language for default/shared/deploy branches or destructive/history-rewriting ops. If intent or scope is unclear, ask with options and a recommendation before printing final commands.
