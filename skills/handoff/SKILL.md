---
name: handoff
description: >-
  Create, update, or resume a concise HANDOFF.md snapshot to continue
  multi-track WIP across sessions or machines.
---

# Handoff

Maintain `HANDOFF.md` at the repo/workspace root (or user-specified path) as a **current-state snapshot**, never an append-only log.

**No Git CLI & privacy hygiene**: Never run any `git` CLI command, read `.git/`, or probe unmentioned repo files (`README`, `.gitignore`, etc.). Never ask the user to paste `git remote -v`, `.git/config`, credentials, tokens, or internal server URLs; if pasted output contains secrets, private keys, or real client identifiers, **stop and flag it** before continuing. Never stage, commit, tag, or push changes.

## Save / Update (default)

1. **Inspect**: Read `HANDOFF.md` (if present). If Git context is needed and not already provided, ask the user to run `git status -s && git log -n 5 --oneline` in their own terminal and paste the output.
   * **Zero-Git fallback**: If the user skips pasting Git output (or outside a Git repo), rely only on the current conversation, `HANDOFF.md`, and explicitly user-named files.
2. **Merge tracks**:
   * **Touched**: Overwrite in-place with current state.
   * **Untouched**: Preserve verbatim; if user-pasted Git output suggests one is done, ask before removing.
   * **New**: Add a section.
   * **Finished**: Delete the section (fold any cross-track constraint into the affected track in 1 line first).
   * **No active WIP**: Ask before deleting an existing `HANDOFF.md`; otherwise do not create one and report nothing to hand off.
3. **Write**: Update `HANDOFF.md` directly via approval-gated write (or output ready-to-copy Markdown if read-only/unapproved). Never include secrets/tokens. Omit empty fields (and omit `| Branch: <branch>` unless supplied); use:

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

## Resume

1. Read `HANDOFF.md` (report if missing). If current Git status is needed and not provided, ask the user to paste `git status -s && git log -n 5 --oneline` (or proceed via the Zero-Git fallback using only `HANDOFF.md`, conversation context, and user-named files).
2. If multiple tracks exist and none is named, list each with its `Next` step and ask which to resume.
3. Read the target track's `Files` and continue from `Next`.
