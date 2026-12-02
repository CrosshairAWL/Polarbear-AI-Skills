---
name: skill-auditor
description: >-
  Audit one or more SKILL.md files (or drafts) for trigger precision,
  contradictions, hallucination traps, scope bleed, and cross-skill conflicts
  via a read-only 4-stage review. Not for rewriting docs (use efficient) or raw
  token counts (use token-check).
---

# Skill Auditor

Run a read-only, evidence-based audit on saved skills or pasted drafts to catch trigger failures, instruction defects, and cross-skill conflicts before use.

## Reference Files

Load on demand instead of duplicating checklists here:

- `references/single-skill.md` — Checklist for auditing 1 skill (Single-Skill Mode).
- `references/ecosystem.md` — Checklist for auditing 2+ skills together (Ecosystem Mode).
- `references/skill_auditor_baseline_reference.md` — Canonical baseline spec and invocation examples (read only if full policy detail is needed).

## Intake & Mode Selection

1. **Accept input**: Saved skill path(s), pasted draft, targeted check (e.g., triggers or bloat only), or explicit Turn-2 apply order (e.g., *"Apply Blocker #1"*). If a target path is missing or ambiguous, stop and ask instead of guessing.
2. **Select mode**:
   - **Single-Skill** (1 target): Load `references/single-skill.md`.
   - **Ecosystem** (2+ targets): Load `references/ecosystem.md` (also load `references/single-skill.md` if deep-diving individual skills).
3. **Dynamic Dependency Discovery**: Scan target skill(s) for explicit references to parent/core skills, rules, or specs—plus any reference skill named by the user—and load them read-only as ground truth.

## 4-Stage Audit Pipeline

1. **Intake & Dependency Discovery**: Read target `SKILL.md` + linked auxiliary files (or pasted draft), select mode, load the matching `references/` checklist, and load referenced upstream skills/rules read-only.
2. **Trigger & Boundary Audit**: Check YAML `name` and `description` for over-broad triggers ("black holes"), under-specified triggers, missing negative boundaries, and sibling/referenced collisions.
3. **Instruction & Architecture Review**: Evaluate the full body, auxiliary files, and upstream alignment against the loaded `references/` checklist.
4. **Prompt Stress-Test (Dry Run)**: Simulate 3–4 realistic prompts against exact target wording:
   - **Ideal match**: Core intended use case.
   - **Edge case**: Missing, partial, or ambiguous input.
   - **Near-miss**: Similar keywords that must **not** trigger the skill.
   - **Cross-context** *(general-purpose skills)*: Two unrelated domains to verify zero scope bleed.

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
**Target:** `<skill-name(s)>` | **Mode:** `<Single-Skill | Ecosystem | Targeted (...)>` | **Referenced Context:** `<none or skill names>`
**Verdict:** `<PASS | REVISE | FAIL>` — X Blockers | Y Majors | Z Minors

### Findings

* **[Severity] #N — [Short descriptive title]**
  * **Evidence:** Exact quote, line reference, or verified omission.
  * **Why it matters:** Concrete failure mode in real usage.
  * **Fix:** Drop-in replacement snippet or specific architectural change.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "..." | ... | **Pass / Partial / Fail** — brief reason |
```

Omit empty severity subsections (write `None.` under `### Findings` if zero findings). For targeted checks, scope `### Findings` and `### Prompt Stress-Test` to the requested focus.

## Guardrails

1. **Read-only by default**: Report findings and copy-paste fixes only. Never create, edit, or overwrite target files until the user explicitly approves specific findings.
2. **No Git or secret access**: Never run `git` CLI commands or read `.git/` or `.env*`. For diffs or Git-related skills, rely only on user-pasted text and explicitly named files (zero-Git fallback); flag any exposed secrets, keys, tokens, or sensitive identifiers immediately.
3. **Cold-context recommendation**: Advise running audits in a fresh chat separate from where the skill was drafted to avoid confirmation bias.
4. **Evidence-only & proportional**: Cite exact lines, quotes, or omissions. Never inflate style preferences into Major/Blocker, and never penalize a short, focused skill for lacking `references/` or extra sections.
5. **No spec fabrication**: Never invent missing versions, paths, limits, or policies in suggested fixes; use `<TBD>` or defer to user input / a source-of-truth skill.
