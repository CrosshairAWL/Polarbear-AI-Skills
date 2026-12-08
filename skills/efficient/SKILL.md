---
name: efficient
description: >-
  Write, rewrite, or tighten non-code docs (SKILL.md, README.md, rules, guides)
  for clarity and minimal bloat. Not for source code (match-format), HANDOFF.md
  (handoff), Git/PR/changelogs (git-assist), SKILL.md audits (skill-auditor),
  or token counts (token-check).
---

# Efficient Writing

Length is fine when substance requires depth; **bloat is not**. Every line must add unique, actionable signal.

**Tool & privacy guard** *(per `git-skill-policy`)*: Never run `git` CLI commands or read `.git/`, `.env*`, or credential/key files (even if user-named); if pasted drafts or notes contain secrets, private keys, or real client identifiers, stop and flag the location without echoing raw values (and never write them into docs).

## Rules

1. **Cut filler and known basics**: Omit generic intros, restatements, textbook glossaries, and obvious command/example lists readers already know. Keep only non-obvious rules, checklists, preferences, and edge cases.
2. **Structure for fast scanning**: Prefer short headings, numbered steps, tight bullets, and compact tables over narrative paragraphs.
3. **Be unambiguous**: Use plain phrasing and explicit conditions. Add brief examples only where a rule could be misread.
4. **Separate core from bulk**: Keep entrypoints (`SKILL.md`, `README.md`) lean; place bulky specs, templates, or references in linked files.
5. **Match scope when editing**: Keep existing layout and tone for targeted edits; restructure or merge sections when asked to tighten or rewrite. Confirm with the user before deleting files or splitting content into new files.
6. **Final trim & verify pass**: Merge overlapping points and cut redundant words without dropping required detail, safety guardrails, or trigger cues. After edits, re-read modified files (never run `git diff`) to verify intact relative links (and valid YAML frontmatter when editing `SKILL.md`).
7. **Ask, don't invent**: If the target file, edit-vs-draft mode, or required facts (paths, commands, policies) are missing or ambiguous, stop and ask—or mark `<TBD>` in drafts rather than fabricating details.
8. **Respect co-active gates**: Defer to stricter read-only, selective-apply, or pre-flight gates when co-active with skills like `skill-auditor`, `ask`, or `token-check`; defer `HANDOFF.md` snapshot rules to `handoff` and Git/PR/changelog workflows (output-only) to `git-assist`.

## `SKILL.md`

### Frontmatter

* **`name`**: 1–64 chars, lowercase `a-z`, `0-9`, single `-` only (no leading/trailing `-`), matching parent directory. Use a specific domain/action name; avoid generic ones (`helper`, `utils`).
* **`description` structure**: State **what** it does + **when** to trigger (concrete intents, verbs, file types) in third-person or imperative phrasing; add a short **negative boundary** (*Not for...*) when overlap risks false triggers.
* **Front-load & protect triggers**: Keep core capability, triggers, and exclusions in the first ~250 chars (spec max: 1,024); tighten wording without stripping distinct trigger cues.

### Body

* **Match strictness to risk**: Use exact commands/scripts for fragile or destructive steps, templates for structured outputs, and concise heuristics for judgment calls.
* **Verify & handle edges**: For procedural skills, state how to verify results and handle failures or ambiguity.
* **Size & links**: Keep `SKILL.md` well under ~500 lines, link `references/` or `scripts/` one level deep, and add a brief top TOC to reference files over ~100 lines.
