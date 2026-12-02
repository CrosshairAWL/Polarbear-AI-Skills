# `skill-auditor` — Architecture & Audit Baseline Reference

**Role of This Document:** Authoritative baseline reference for the `skill-auditor` skill. Intended to live in `references/` as the canonical source for audit pipeline rules, severity definitions, output formatting, and universal quality criteria.

---

## 1. Skill Directory Layout

`SKILL.md` acts as a lean runtime router and guardrail enforcer. Detailed criteria and baseline specifications live in `references/` and are loaded on demand.

```text
skill-auditor/
├── SKILL.md                             # Lean router, invocation rules, and core guardrails
└── references/
    ├── audit-baseline.md                # This document: 4-stage pipeline, verdicts, & output contract
    ├── single-skill-rubric.md           # Pass/fail checklist for auditing 1 skill
    └── ecosystem-rubric.md              # Pass/fail checklist for auditing 2+ skills together
```

| File | Load Condition | Primary Responsibilities |
| :--- | :--- | :--- |
| `SKILL.md` | Always | Trigger description, mode selection (`Single-Skill` vs. `Ecosystem`), core guardrails, and pointers to `references/`. |
| `references/audit-baseline.md` | On audit execution | Deterministic 4-stage pipeline, severity tiers, verdict thresholds, and standardized report schema. |
| `references/single-skill-rubric.md` | Single-Skill Mode | Universal checks: triggers, consistency, modularity, grounding, scope isolation, proportionality, and dependency alignment. |
| `references/ecosystem-rubric.md` | Ecosystem Mode (2+ skills) | Cross-skill checks: trigger collision matrix, context deduplication, guardrail alignment, and handoff boundaries. |

---

## 2. The 4-Stage Audit Pipeline

Every audit executes the following deterministic sequence:

### Stage 1: Intake & Dependency Discovery
1. Inspect the target skill's `SKILL.md` and any auxiliary files (or a user-provided draft).
2. Select the audit mode:
   * **Single-Skill Mode:** Load `references/single-skill-rubric.md`.
   * **Ecosystem Mode (2+ skills):** Load `references/ecosystem-rubric.md` (plus `single-skill-rubric.md` if deep-diving into individual skills).
3. **Dynamic Dependency Discovery:** Scan the target skill for explicit references to other skills (e.g., core/parent skills, style guides, or spec repositories), and include any reference skills named by the user. Load those referenced skills read-only as ground truth for Stage 3.

### Stage 2: Trigger & Boundary Audit
Evaluate the YAML `description` and activation rules for:
* **Over-broad triggers ("trigger black holes"):** Firing on casual phrasing or unrelated prompts (e.g., a `HANDOFF.md` skill triggering on *"Thanks, I'm done for today"*).
* **Under-specified triggers:** Missing natural ways a user would invoke the skill.
* **Missing negative boundaries:** Failing to state what the skill should *not* handle when adjacent domains or overlapping tasks exist.
* **Collisions:** Competing with referenced or sibling skills for the same user intents.

### Stage 3: Instruction & Architecture Review
Audit the full skill body and supporting files against universal engineering criteria:
* **Contradictions & Ambiguity:** Conflicting constraints (e.g., demanding "under 20 lines" alongside "include complete code dumps and logs") or vague decision rules.
* **Bloat vs. Modularity:** Heavy templates, long examples, or static reference tables stuffed into `SKILL.md` that should be offloaded to `references/`.
* **Volatile-Data Grounding (Anti-Hallucination):**
  * Flag hardcoded environment specs, file paths, versions, quotas, or dynamic limits that should defer to a source-of-truth skill or explicit user input.
  * Flag mandatory output/template sections that lack a fallback rule when user input is missing (which forces fabrication).
* **Scope Isolation:** Flag narrow domain assumptions (e.g., project-specific or organization-specific fields) hardcoded into a skill whose trigger or description claims general applicability. General-purpose skills must keep domain-specific extensions strictly conditional/optional.
* **Proportionality:** Evaluate structure relative to the skill's stated scope. Do not penalize simple, single-purpose skills for being short or lacking auxiliary files.
* **Referenced-Context Alignment:** If parent/reference skills were loaded in Stage 1, verify that the target skill does not contradict their guardrails or unnecessarily duplicate their definitions.

### Stage 4: Prompt Stress-Test (Dry Run)
Simulate **3 to 4 realistic test prompts** against the target skill's exact wording:
1. **Ideal match:** Core intended use case.
2. **Edge case:** Missing inputs, ambiguous scope, or partial context.
3. **Near-miss (Negative test):** A prompt using similar keywords that must **not** trigger the skill.
4. **Cross-context test** *(for general-purpose skills)*: Running the skill across two unrelated domains to verify zero scope bleed.

---

## 3. Severity Tiers & Verdict Rules

### Severity Definitions
* **Blocker:** Will cause broken behavior in practice—trigger black holes, direct instruction contradictions, hallucination traps on required fields, unverified hardcoded volatile specs, severe scope bleed, or security/privacy leaks.
* **Major:** Degrades quality or reliability—missing edge cases, context bloat in `SKILL.md`, unclear output contracts, or partial trigger/rule overlap with another skill.
* **Minor:** Polish and optimization—inconsistent wording, minor trigger/body duplication, or small token-efficiency improvements.

### Verdict Thresholds
* **`PASS`:** 0 Blockers, 0 Majors (Minors optional). Ready to use.
* **`REVISE`:** 0 Blockers, 1+ Majors. Usable after targeted edits.
* **`FAIL`:** 1+ Blockers. Needs structural or trigger fixes before use.

---

## 4. Standardized Output Contract

Every audit report must adhere to this exact structure so feedback stays concrete and actionable:

```markdown
**Target:** `<skill-name(s)>` | **Mode:** `<Single-Skill | Ecosystem>` | **Referenced Context:** `<none or skill names>`
**Verdict:** `<PASS | REVISE | FAIL>` — X Blockers | Y Majors | Z Minors

### Findings

* **[Severity] #N — [Short descriptive title]**
  * **Evidence:** Exact quote or line reference from the target skill.
  * **Why it matters:** Concrete failure mode in real usage.
  * **Fix:** Drop-in replacement snippet or specific architectural change.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "..." | ... | **Pass / Partial / Fail** — brief reason |
```

*If zero findings exist in a severity tier, omit empty subsections rather than padding with filler.*

---

## 5. Core Guardrails

1. **Read-Only by Default:** Diagnose and propose exact diffs only. Never modify, overwrite, or save changes to a target skill until the user explicitly approves specific fixes (e.g., *"Apply Blocker #1 and Major #2, skip Minor #1"*).
2. **Cold-Context Rule:** Recommend running audits in a fresh chat/session separate from where the skill was drafted to eliminate confirmation bias.
3. **Anti-Overengineering (Proportionality):** Never penalize a concise skill for being short. A 15-line single-purpose skill with crisp triggers and zero failure modes earns a clean `PASS`.
4. **Evidence-Only Criticism:** Every finding must cite an exact line, section, or omission. No vague commentary or stylistic nitpicking disguised as a Major/Blocker.
5. **No Spec Fabrication:** Never invent missing environment specs, versions, paths, or organizational policies when proposing fixes; use explicit placeholders (e.g., `<TBD>` or *"defer to user input / reference skill"*).

---

## 6. Supported Invocation Patterns

* **Single Saved Skill Audit:** `"Audit @my-skill using @skill-auditor."`
* **Audit Against a Reference/Core Skill:** `"Audit @my-skill against @core-context for alignment and duplication."`
* **Pre-Save Draft Audit:** `"Audit this draft skill before I save it: [paste draft]"`
* **Ecosystem Conflict Audit:** `"Run an ecosystem audit comparing skill-a, skill-b, and skill-c for trigger collisions and duplicated rules."`
* **Targeted Check:** `"Stress-test the triggers on handoff — give me 5 prompts where it might misfire."` / `"Audit my-notes-skill for bloat only."`
* **Debugging a Real Failure:** `"Audit my-skill — it fired when I asked an unrelated question. Fix the trigger boundary."`
* **Selective Apply (Turn 2):** `"Apply Blocker #1–#3 to handoff, skip Minor #1."`

---

## 7. Baseline Rubric Criteria

### Single-Skill Criteria (`references/single-skill-rubric.md`)
* [ ] **Trigger Precision:** YAML `name` and `description` are present, specific, and define clear positive and negative boundaries.
* [ ] **Logical Consistency:** No conflicting or mutually exclusive instructions exist anywhere in the skill.
* [ ] **Modularity:** Large static references, multi-template payloads, or lengthy examples are offloaded to `references/` rather than bloating `SKILL.md`.
* [ ] **Volatile-Data Grounding:** No hardcoded environment specs, versions, paths, or dynamic limits unless explicitly intended as static constants; otherwise defers to a reference skill or user input.
* [ ] **Anti-Hallucination Fallbacks:** Required output fields include explicit fallback behavior (e.g., omit, ask, or mark `UNKNOWN`) when context is missing.
* [ ] **Scope Isolation:** General-purpose skills do not hardcode narrow domain-specific fields into their base schema; domain extensions are conditional/optional.
* [ ] **Proportionality:** Structure matches task complexity without unnecessary boilerplate or over-engineering.
* [ ] **Referenced-Context Alignment:** *(When parent/reference skills are present)* Does not contradict upstream guardrails or duplicate centralized definitions.

### Ecosystem Criteria (`references/ecosystem-rubric.md`)
* [ ] **Trigger Collision Matrix:** Flags pairs of skills whose `description` fields compete for the same user prompts.
* [ ] **Context Deduplication:** Flags repeated definitions, specs, or rules across multiple skills that should be centralized in a single core/reference skill.
* [ ] **Guardrail Alignment:** Ensures downstream skills do not weaken or contradict guardrails defined in upstream core skills.
* [ ] **Boundary & Handoff Clarity:** Verifies that adjacent skills have clean ownership boundaries and clear handoff rules when used together.