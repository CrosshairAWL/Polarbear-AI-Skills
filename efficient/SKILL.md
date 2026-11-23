---
name: efficient
description: >-
  Write, review, or tighten non-code docs (SKILL.md, README.md, rules, guides)
  for clarity and minimal token bloat. Use when authoring, auditing, or trimming
  docs or skills (frontmatter and body); not for source code.
---

# Efficient Writing

Length is fine when substance requires depth; **bloat is not**. Every line must add unique, actionable signal.

## Rules

1. **Cut filler and obvious basics**: Omit generic intros, restatements, and background readers already know. State rules, defaults, and exceptions directly.
2. **Structure for fast scanning**: Prefer short headings, numbered steps, tight bullets, and compact tables over narrative paragraphs.
3. **Be unambiguous**: Use plain phrasing and explicit conditions. Add brief examples only where a rule could be misread.
4. **Separate core from bulk**: Keep entrypoints (`SKILL.md`, `README.md`) lean; move bulky specs, templates, or references into linked files.
5. **Preserve existing style when editing**: Match the document's layout and tone unless asked to restructure.
6. **Final trim pass**: Merge overlapping points and cut redundant words without dropping required detail or skill trigger cues.

## `SKILL.md` (Frontmatter & Body)

When writing, reviewing, or improving a skill, check both routing metadata and body instructions:

### Frontmatter

* **`name`**: 1–64 chars, lowercase `a-z`, `0-9`, single `-` only (no leading/trailing `-`), matching the parent directory. Use a specific domain/action name; avoid generic names (`helper`, `utils`).
* **`description` structure**: State **what** it does + **when** to trigger (concrete user intents, verbs, or file types) in third-person or imperative phrasing. Add a short **negative boundary** (*Not for...*) when overlap could cause false triggers.
* **Front-load & protect triggers**: Keep core capability, triggers, and key exclusions within the first ~250 chars (spec max: 1,024); tighten wording without stripping distinct trigger cues.

### Body

* **Match strictness to risk**: Use exact commands/scripts for fragile or destructive steps, compact templates for structured outputs, and concise heuristics for judgment calls.
* **Include verification & edge handling**: For procedural skills, specify how to verify results and handle failures or ambiguity.
* **Keep links flat & lean**: Stay well under ~500 lines in `SKILL.md`. Link `references/` or `scripts/` one level deep, and add a brief top TOC to reference files over ~100 lines.
