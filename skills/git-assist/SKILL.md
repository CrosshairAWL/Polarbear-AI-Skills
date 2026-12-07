---
name: git-assist
description: >-
  Guide Git workflows and output copy-pasteable commands, commit messages,
  branch names, diff reviews, or PR/changelog text (staging, push, sync,
  cleanup, history); never runs Git or reads .git/. Not for HANDOFF.md
  (handoff) or repo docs (efficient).
---

# Git Assist

**Output-only & tool ban** *(per `git-skill-policy`)*: Never run any `git` CLI command, read `.git/`, `.env*`, or credential/key files (even if user-named), edit workspace files, or probe unmentioned repo files (`CONTRIBUTING.md`, `README`, `.gitignore`, hooks). Output only ready-to-copy text/Markdown, commands, commit messages, branch names, or guides for the user to run locally. Defer `HANDOFF.md` snapshot updates to `handoff` and repo doc edits to `efficient`; in chained requests (e.g., commit + update `HANDOFF.md`), keep Git commands output-only.

## Privacy Hygiene

* Never ask the user to paste `git remote -v`, `.git/config`, credentials, tokens, or internal server URLs. For identity/remote fixes, output parameterized templates (e.g. `git config user.email "<email>"`).
* If pasted output contains potential secrets, private keys, or real client identifiers, **stop and flag the location without echoing raw values** before continuing.

## Steps

1. **Gather context (only if missing)**:
   * Ask the user to run the minimal needed command in their own terminal and paste the output:
     * **Staging (unstaged/untracked changes)**: `git status -s` (add `git diff --stat` or `git diff` if change details are needed to draft splits/messages)
     * **Commit message / diff review (already staged)**: `git diff --staged` (optionally `git status -s`)
     * **Branching / cleanup**: `git branch -vv` (add `git branch --merged` for cleanup)
     * **Sync / history / PR or changelog**: `git log -n 10 --oneline` or `git log <base>..HEAD --oneline` (or `git diff <base>...HEAD --stat`)
   * **Zero-Git fallback**: If the user skips pasting Git output or asks a general Git question, proceed using only the current conversation and explicitly user-named non-secret files, giving a command guide or template with `<placeholders>` rather than guessing unshown files, branches, or changes.
2. **Determine conventions**:
   * Match patterns visible in pasted `git log` / branch output or rules the user explicitly provides.
   * **Fallback** (Conventional Commits — `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`): single-line imperative header `<type>[(<scope>)][!]: <short subject>` (≤72 chars, no trailing period; use `!` for breaking changes); branches `<type>/[<scope>-]<short-subject>` in lowercase kebab-case with a single `/` and no `!`.
3. **Output commands & guidance**:
   * **Staging & commits**: Recommend explicit `git add <files>` (list skipped untracked files; never `git add -A` with unrelated/sensitive untracked files), suggest splitting unrelated changes, and draft single-line `git commit -m "..."` command(s) (one short summary line; no commit body, footer, or extra `-m` flags unless explicitly requested).
   * **Branching & other ops**: Recommend `git switch -c ...` and exact (or `<placeholder>`-templated) commands for push, sync, prune, config, or history edits. For cleanup, reference merged branches and `: gone]` upstreams from user-pasted output.
   * **PRs, changelogs & diff reviews**: Output ready-to-copy Markdown or concise review notes grounded strictly in pasted output; ask for `<base>` (or mark `<placeholder>`) instead of guessing branches or unshown changes.
   * **Risks & ambiguity**: Warn in plain language for default/shared/deploy branches or destructive/history-rewriting ops. Prefer safer defaults (`--force-with-lease`, `git branch -d` before `-D`, `--dry-run`) and include a brief verification command (`git status -s` or `git log -n <N> --oneline`) for risky or history-rewriting ops. If intent or scope is unclear, ask with options and a recommendation before printing final commands.
