---
name: git-assist
description: >-
  Assist with Git operations—staging, committing, pushing, branching, syncing,
  and pruning—while enforcing strict pre-flight checks, confirmation before any
  state-changing command, and admin-safe guardrails for office self-hosted and
  personal repositories.
---

# Git Assist

Inspect first, verify identity and remote target, and **never run any state-changing Git command without explicit user confirmation**. Assume admin privileges on the office self-hosted Git mean server protections may not stop mistakes, and communicate clearly—explaining Git terms/risks in plain language and recommending the safest option.

## Steps

1. **Inspect read-only first**:
   * Run `git status`, `git diff --stat`, `git branch -vv`, `git remote -v`, and `git config user.name` / `git config user.email` (plus `git log -n 10 --oneline` when committing to match existing scope conventions).
   * Default/office identity is `Wilson Lisan <wilson.lisan@efisonlt.com>` with fallback HTTPS username `wilson.lisan`. If unset—or mismatched on an office repo—propose setting `user.name`/`user.email` (or `credential.<url>.username` / `-c credential.username=wilson.lisan` for HTTPS) in the confirmation step; never overwrite an existing personal config without asking.
   * When pruning or cleaning branches, list exact stale/merged refs first (`git branch --merged`, `git remote prune <remote> --dry-run`).
   * Flag potential secrets (`.env`, keys, tokens, credentials) or unexpected personal vs. office remote/email mismatches immediately.
   * **Clarify when ambiguous**: Outside known shorthands (`"add"`, `"update"`, `"commit"`, `"save"`), if intent, target branch, or files are unclear, stop after inspection and ask what the user means—laying out the concrete options with a clear recommendation instead of guessing.
2. **Draft commit messages & package workflows (when staging/committing)**:
   * **Shorthand package workflow**: For brief requests like `"add"`, `"update"`, `"commit"`, or `"save"`, propose the full **stage → commit → push** plan in one confirmation step—unless the user explicitly narrows it (e.g., `"add only"`, `"commit only"`, `"don't push"`). Default to staging modified tracked files (and clearly related new files), listing other untracked/skipped files separately.
   * Read [CONTRIBUTING.md](./CONTRIBUTING.md) and inspect the actual `git diff` + task context to choose the accurate `type` and `scope` (lowercase imperative header, no trailing period, `BREAKING CHANGE:` when applicable).
   * **Scope priority**: use the shared task/feature/issue context across one or multiple files (e.g., `fix(bug-a): ...`), fall back to the edited filename stem for standalone edits (e.g., `slurm.sh` → `refactor(slurm): better formatting`), and omit `(<scope>)` only for repo-wide changes.
   * Suggest splitting unrelated changes into separate commits when appropriate; never blindly propose `git add -A` if untracked sensitive or unrelated files exist.
3. **Require confirmation before any mutation**:
   * Present one clear summary and **stop to wait for confirmation** before running `add`, `commit`, `switch`/`checkout`, `branch`, `merge`, `rebase`, `push`, `prune`, etc.:
     * **Identity & Target**: `user.name <user.email>`, `<remote> (<url>)`, current/target branch
     * **Scope**: exact files to stage, branches/refs to create/delete/prune, and proposed commit message(s)
     * **Exact commands** to execute
   * **Admin & destructive warnings**: Explicitly warn and highlight impact when proposing direct pushes to `main`/`master`/shared branches, remote deletions (`push --delete`), `branch -D`, `rebase`, `reset --hard`, `clean -fd`, `--force` / `--force-with-lease`, or `git prune` / `gc --prune=now`.
4. **Execute & verify**: Run only the approved commands, then confirm the resulting `git status` / branch state cleanly. For HTTPS pushes, never ask for or pass passwords in chat—let the OS/IDE credential prompt handle password entry; if `git push` stalls on terminal password input or fails auth, stop it and print the exact `git push` command for the user to run in their terminal.
