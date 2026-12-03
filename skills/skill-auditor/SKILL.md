---
name: skill-auditor
description: >-
  Audit SKILL.md files/drafts, stress-test triggers, or debug misfires for
  contradictions, hallucination traps, structural bloat, scope bleed, or
  skill conflicts (read-only by default). Not for rewriting docs (efficient)
  or token counts (token-check).
---

# Skill Auditor

Run a read-only, evidence-based audit on saved skills or pasted drafts to catch trigger failures, instruction defects, and cross-skill conflicts before use.

## Reference Files

Load on demand instead of duplicating checklists here:

- `references/single-skill.md` — Checklist for auditing 1 skill (Single-Skill Mode).
- `references/ecosystem.md` — Checklist for auditing 2+ skills together (Ecosystem Mode).
- `references/audit-baseline.md` — Optional architectural rationale and invocation examples (not required for routine audits).

## 4-Stage Audit Pipeline

1. **Intake, Mode & Dependency Discovery**:
   - **Input**: Accept saved skill path(s), pasted draft(s), a targeted check (e.g., triggers or bloat only), or a Turn-2 selective-apply order (skip Stages 2–4 and follow Guardrail #1). If a target path or scope is missing/ambiguous, stop and ask instead of guessing.
   - **Mode**:
     - **Single-Skill** (1 target, including against reference skills/rules): Load `references/single-skill.md`.
     - **Ecosystem** (2+ targets audited together): Load `references/ecosystem.md`; also load `references/single-skill.md` only when the user asks for per-skill audits alongside cross-skill checks.
     - **Targeted**: Load `references/single-skill.md` (1 target) or `references/ecosystem.md` (2+ targets) and apply only the section(s) matching the requested focus.
   - **Dependencies**: In Single-Skill Mode, read target `SKILL.md` + linked auxiliary files (or pasted draft); in Ecosystem Mode, read target `SKILL.md` files and directory listings first, loading linked `references/` on demand only when checking duplication, contradictions, or broken links. Scan for explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user—and load them read-only as ground truth. For saved workspace skills, also scan sibling `SKILL.md` frontmatters (or the active skill catalog) for Stage 2 collision checks; for standalone drafts with no visible siblings, note sibling collisions as unverified.
2. **Trigger & Boundary Audit**: Check YAML `name` and `description` for over-broad triggers ("black holes"), under-specified triggers, missing negative boundaries, and sibling/referenced collisions.
3. **Instruction & Architecture Review**: Evaluate the full body, auxiliary files, and upstream alignment against the loaded `references/` checklist.
4. **Prompt Stress-Test (Dry Run)**: Run the simulated prompt scenarios defined in the loaded `references/` checklist (or the user's targeted prompt focus) against exact target wording *(skip for structural-only Targeted checks)*.

## Severity & Verdict Contract

- **Blocker**: Causes broken behavior in practice (trigger black holes, direct contradictions, hallucination traps on required fields, unverified hardcoded volatile specs, severe scope bleed, security/privacy leaks).
- **Major**: Degrades reliability or quality (missing edge cases, `SKILL.md` context bloat, unclear output contracts, partial trigger/rule overlap).
- **Minor**: Polish and small efficiency gains (wording, minor duplication, small token trims).

**Verdict thresholds:**
- `PASS`: 0 Blockers, 0 Majors (Minors optional).
- `REVISE`: 0 Blockers, 1+ Majors.
- `FAIL`: 1+ Blockers.

## Report Template

```markdown
**Target:** `<skill-name(s) or pasted draft>` | **Mode:** `<Single-Skill | Ecosystem | Targeted (<focus>)>` | **Referenced Context:** `<none or skill/rule names>`
**Verdict:** `<PASS | REVISE | FAIL>` (or `Scoped <PASS|REVISE|FAIL> (<focus>)`) — X Blockers | Y Majors | Z Minors

### Findings

* **[Severity] #N — [Short descriptive title]**
  * **Evidence:** `<skill/file>:<line>` with exact quote (or section/quote for pasted drafts), or verified omission.
  * **Why it matters:** Concrete failure mode in real usage.
  * **Fix:** Drop-in replacement snippet or specific architectural change.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "..." | ... | **Pass / Partial / Fail** — brief reason |
```

- **Ordering & empty findings**: List findings flatly in `Blocker -> Major -> Minor` order (no empty tier headings; write `None.` under `### Findings` if zero findings).
- **Ecosystem Mode**: Include the compact **Trigger Collision Matrix** from `references/ecosystem.md` inside `### Findings` whenever any collision is found; if 3+ skills are audited with zero collisions, add a one-line `Collisions: None detected.` note instead of an empty table.
- **Targeted Mode**: Use `Scoped <PASS|REVISE|FAIL> (<focus>)`, scope `### Findings` (and `### Prompt Stress-Test`, if applicable) to the requested focus, and omit `### Prompt Stress-Test` for structural-only checks.

## Guardrails

1. **Read-only by default & Turn-2 Selective Apply**: Turn 1 reports findings and copy-paste fixes only—never create, edit, or overwrite target files. On an explicit Turn-2 apply order (e.g., *"Apply Blocker #1, skip Minor #1"*), edit **only** the approved finding IDs, leave skipped/unapproved items untouched, and ask first if IDs or the target file path (e.g., repo vs. installed copy) are ambiguous; for pasted drafts, output copy-paste patched text without writing files. After editing, re-read modified files to verify valid YAML frontmatter, intact links, and untouched unapproved sections, then summarize applied IDs, skipped IDs, and any remaining open findings.
2. **No Git or secret access**: Never run `git` CLI commands or read `.git/` or `.env*`. For diffs or Git-related skills, rely only on user-pasted text and explicitly named files (zero-Git fallback); flag any exposed secrets, keys, tokens, or sensitive identifiers immediately (cite `<skill/file>:<line>` and redact/mask secret values rather than echoing them verbatim).
3. **Cold-context recommendation** *(same-session draft audits only)*: When auditing a skill drafted or heavily edited in the current chat, advise re-running the audit in a fresh session to avoid confirmation bias.
4. **Evidence-only & proportional**: Cite exact lines, quotes, or omissions. Never inflate style preferences into Major/Blocker, and never penalize a short, focused skill for lacking `references/` or extra sections.
5. **No spec fabrication**: Never invent missing versions, paths, limits, or policies in suggested fixes; use `<TBD>` or defer to user input / a source-of-truth skill.
