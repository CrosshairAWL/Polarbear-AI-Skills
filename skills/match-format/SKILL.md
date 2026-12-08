---
name: match-format
description: >-
  Modify or add code and scripts matching inferred local formatting, comment,
  naming, and spacing style—or apply personal coding, comment, and CLI
  preferences for new code/scripts; not for prose/Markdown docs (efficient).
---

# Match Format

Match the author's exact style from existing code—or apply the user's personal coding baseline for new scripts—so every edit blends seamlessly.

**Tool & privacy guard** *(per `git-skill-policy`)*: Never run `git` CLI commands or read `.git/`, `.env*`, or credential/key files (even if sibling or user-named); if pasted output contains secrets, private keys, or real client identifiers, stop and flag the location without echoing raw values before continuing.

## Steps

1. **Resolve style source**: Read the target file and 1–3 same-language sibling or user-named reference files/scripts. Follow this precedence: **explicit chat override > target file > sibling/reference files > user-pasted sample > [personal coding preferences](references/coding-preferences.md)**.
   * **When to read [references/coding-preferences.md](references/coding-preferences.md)**: Load it when creating a new file/script with no local style precedent, building a new interactive/user-facing CLI script without local CLI conventions, or explicitly requested. Skip it when existing code already defines all needed conventions.
   * **Optional repo sample**: If adding to an existing repo with sparse local files and the user wants to match repo style rather than personal defaults, ask them to name a reference file or paste a short `git log -n <N> -p -- <existing-file>` snippet; if they skip, proceed with [references/coding-preferences.md](references/coding-preferences.md) without probing unrelated repo files.
2. **Match conventions**:
   * **Comments**: marker spacing, casing/punctuation, inline vs above-line placement, section/phase dividers, and density.
   * **Naming**: casing, abbreviation habits, and prefixes/suffixes for variables, functions, and constants.
   * **Vertical rhythm & layout**: blank-line separation (top-level and inside blocks), indentation, quote style, and line wrapping.
   * **Idioms & CLI UX**: import grouping, type annotations, error handling, helper granularity, and (for terminal scripts) splash/progress rules from [references/coding-preferences.md](references/coding-preferences.md).
3. **Keep edits minimal**: Write new lines directly in the resolved style. Never reformat untouched code or inject personal comment boilerplate into existing files that omit it, unless requested.
4. **Verify edited lines**: Re-read the edited file (never run `git diff`). Confirm edited lines blend with surrounding code and review comment clarity and coverage—within the resolved style's density—as future human/LLM maintenance guidance, even when the code works as intended.
