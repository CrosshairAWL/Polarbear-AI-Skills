---
name: handoff
description: >-
  Create, update, or resume a concise HANDOFF.md snapshot to continue
  multi-track WIP across sessions or machines.
---

# Handoff

Maintain `HANDOFF.md` at the repo/workspace root (or user-specified path) as a **current-state snapshot**, never an append-only log.

## Save / Update (default)

1. **Inspect**: Read `HANDOFF.md` (if present). In Git repos, run `git status` and `git log -n 5 --oneline` only (never mutating Git commands).
2. **Merge tracks**:
   * **Touched**: Overwrite in-place with current state.
   * **Untouched**: Preserve verbatim; if Git history suggests one is done, ask before removing.
   * **New**: Add a section.
   * **Finished**: Delete the section (fold any cross-track constraint into the affected track in 1 line first).
   * **No active WIP**: Ask before deleting an existing `HANDOFF.md`; otherwise do not create one and report nothing to hand off.
3. **Write**: Never include secrets/tokens. Omit empty fields; use:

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

1. Read `HANDOFF.md` (report if missing) and check `git status`.
2. If multiple tracks exist and none is named, list each with its `Next` step and ask which to resume.
3. Read the target track's `Files` and continue from `Next`.
