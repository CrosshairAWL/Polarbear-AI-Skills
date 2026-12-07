---
name: handoff
description: >-
  Create, update, or resume a concise HANDOFF.md snapshot to continue
  single- or multi-track WIP across sessions or machines. Not for Git
  commands, commits, or PRs (git-assist) or general docs (efficient).
---

# Handoff

Maintain `HANDOFF.md` at the repo/workspace root (or user-specified path) as a **current-state snapshot**, never an append-only log.

**No Git CLI & privacy hygiene** *(per `git-skill-policy`)*: Never run any `git` CLI command, read `.git/`, `.env*`, or credential/key files (even if user-named or listed in `Files`), or probe unmentioned repo files (`README`, `.gitignore`, etc.). Never ask the user to paste `git remote -v`, `.git/config`, credentials, tokens, or internal server URLs; if pasted output contains secrets, private keys, or real client identifiers, **stop and flag the location without echoing raw values** before continuing. Never stage, commit, tag, or push changes; defer Git workflow actions to `git-assist` (output-only).

**Mode routing**: Use **Resume** when loading or continuing WIP, and **Save / Update** when recording progress (or when no `HANDOFF.md` exists yet). If a bare `/handoff` request is ambiguous and `HANDOFF.md` exists, ask whether to resume or update before modifying anything.

## Save / Update

1. **Inspect**: Read `HANDOFF.md` (if present). If workspace or commit state is unknown (e.g., changes occurred outside chat or on another machine) and not already provided, stop and ask the user to run `git status -s && git log -n 5 --oneline` in their own terminal and paste the output.
   * **Zero-Git fallback**: If chat context already covers all changes, the user skips pasting Git output, or the workspace is outside a Git repo, proceed using only the current conversation, `HANDOFF.md`, and explicitly user-named non-secret files.
2. **Merge tracks**:
   * **Touched**: Overwrite in-place with current state.
   * **Untouched**: Preserve verbatim; if user-pasted Git output suggests one is done, ask before removing.
   * **New**: Add a section.
   * **Finished**: Delete the section (fold any cross-track constraint into the affected track in 1 line first).
   * **No active WIP (0 tracks remain after merge)**: Ask before deleting an existing `HANDOFF.md`; otherwise do not create one and report nothing to hand off.
3. **Write**: Update `HANDOFF.md` only via explicit user or host-tool write approval; otherwise (or when co-active with a read-only skill such as `/ask`) output ready-to-copy Markdown instead. Never write secrets, credentials, private keys, tokens, internal server URLs, or real client identifiers into `HANDOFF.md`. Omit empty fields, omit `| Branch: <branch>` unless supplied, and omit `Updated:` (or mark `<YYYY-MM-DD>`) if today's date is unavailable; if sparse context leaves `State` or `Next` unclear, ask instead of guessing. Use:

```markdown
# Handoff
Updated: YYYY-MM-DD | Branch: <branch>

## <Track Name>
- **State**: <1–2 lines>
- **Decisions**: <choices & why>
- **Blockers**: <open issues>
- **Next**: <1–3 exact actions>
- **Files**: <key paths>
```

4. **Verify**: Before finishing (and after writing, if edited), confirm untouched tracks are preserved verbatim, empty fields omitted, and no secrets included, then report which tracks were updated, added, removed, or preserved.

## Resume

1. Read `HANDOFF.md` (report if missing). If current workspace or commit state is unknown (e.g., changes occurred outside chat or on another machine) and not already provided, stop and ask the user to paste `git status -s && git log -n 5 --oneline`; if the user skips pasting it, chat context already covers current state, or outside a Git repo, proceed via the Zero-Git fallback using only `HANDOFF.md`, conversation context, and explicitly user-named non-secret files.
2. If multiple tracks exist and none is named, list each with its `Next` step and ask which to resume.
3. Read existing non-secret paths in the target track's `Files` (flag any missing or renamed paths rather than guessing), summarize current state + `Next` (or ask if `Next` is missing), and confirm before edits or commands. Defer to stricter co-active gates (e.g., `/ask` read-only, `/one-by-one` step checkpoints) and hand Git workflow actions (`commit`, `branch`, `sync`, `push`) off to `git-assist` (output-only).
