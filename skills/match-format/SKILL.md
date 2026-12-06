---
name: match-format
description: >-
  Modify or add code and scripts matching the user's formatting, comment,
  naming, and spacing style inferred from existing code without imposing
  external conventions; not for prose/Markdown docs (efficient).
---

# Match Format

Infer the author's exact style from existing code and make every edit look like they wrote it.

## Steps

1. **Sample existing code first**: Read the target file and 1–3 sibling or user-named reference files/scripts. Never run `git` CLI commands or read `.git/`; if the file is new or sparse with no siblings, ask the user to name a reference file or paste a short style sample (or their own `git log -n <N> -p -- <file>` snippet—stop and flag if pasted output contains secrets). If styles conflict, prioritize target file > sibling/reference files > user-pasted sample.
2. **Match observed conventions**:
   * **Comments**: marker spacing, casing/punctuation, inline vs above-line placement, section dividers, and density.
   * **Naming**: casing, abbreviation habits, and prefixes/suffixes for variables, functions, and constants.
   * **Vertical rhythm & layout**: blank-line separation (top-level and inside blocks), indentation, quote style, and line wrapping.
   * **Idioms**: import grouping, type annotations, error handling, and helper granularity.
3. **Keep edits minimal**: Write new lines directly in the inferred style. Never reformat untouched code or add boilerplate comments/docstrings the author omits.
4. **Verify the diff**: Compare edited lines against surrounding code to confirm they blend seamlessly.
