# `skill-auditor` — Architecture & Invocation Reference

Optional architectural rationale and invocation examples for `skill-auditor`. Runtime contracts (4-stage pipeline, severity/verdict thresholds, report template, Turn-2 selective apply, and guardrails) live solely in `SKILL.md`; pass/fail checklists live in `references/single-skill.md` and `references/ecosystem.md`. Do not load this file during routine audits unless design context or invocation examples are needed.

## 1. Skill Directory Layout

```text
skill-auditor/
├── SKILL.md                      # Self-contained runtime contract, pipeline, template, and guardrails
└── references/
    ├── single-skill.md           # Actionable checklist for Single-Skill Mode (1 target)
    ├── ecosystem.md              # Actionable checklist for Ecosystem Mode (2+ targets)
    └── audit-baseline.md         # This file: optional architectural rationale & invocation examples
```

| File | Load Condition | Single Source of Truth For |
| :--- | :--- | :--- |
| `SKILL.md` | Always | Triggers, 4-stage pipeline, severity/verdict contract, report template, Turn-2 apply rules, and core guardrails. |
| `references/single-skill.md` | Single-Skill Mode (or Ecosystem deep dives) | Pass/fail checks for triggers, consistency, modularity, grounding, scope isolation, proportionality, alignment, and dry-run prompts. |
| `references/ecosystem.md` | Ecosystem Mode (2+ skills) | Cross-skill checks for trigger collisions, context deduplication, dependency hygiene, guardrail conflicts, and cross-skill dry runs. |
| `references/audit-baseline.md` | Optional / on demand | Architectural rationale and supported invocation patterns (zero duplicated runtime rules). |

## 2. Design Rationale

- **Self-contained `SKILL.md` runtime**: Keeping pipeline flow, verdict rules, output schema, and guardrails in one file avoids an extra mandatory read on every audit and eliminates contract drift between `SKILL.md` and `references/`.
- **Mode-split checklists**: Separating `single-skill.md` and `ecosystem.md` keeps routine 1-skill audits lean while giving multi-skill audits their own rubric and Stage 4 stress-test scenarios.
- **Dynamic dependency discovery**: Discovering and loading referenced parent skills or rules read-only at intake keeps `skill-auditor`'s core rules repo-agnostic without copying volatile policies inline (only `SKILL.md` negative boundaries reference local sibling skills).
- **Two-turn diagnosis vs. edit**: Separating read-only reporting (Turn 1) from explicit ID-based application (Turn 2) prevents unsolicited rewrites; recommending fresh-session re-audits for same-session drafts mitigates author confirmation bias.
- **Evidence & proportionality**: Requiring line/quote citations prevents stylistic inflation, while short-skill protection keeps compact single-purpose skills from being forced into unnecessary `references/` structures.

## 3. Supported Invocation Patterns

- **Single Saved Skill Audit**: `"Audit @my-skill using @skill-auditor."`
- **Audit Against a Reference/Core Skill**: `"Audit @my-skill against @core-context for alignment and duplication."`
- **Pre-Save Draft Audit**: `"Audit this draft skill before I save it: [paste draft]"`
- **Ecosystem Conflict Audit**: `"Run an ecosystem audit comparing skill-a, skill-b, and skill-c for trigger collisions and duplicated rules."`
- **Targeted Check**: `"Stress-test the triggers on handoff — give me 5 prompts where it might misfire."` / `"Audit my-notes-skill for bloat only."`
- **Debugging a Real Failure**: `"Audit my-skill — it fired when I asked an unrelated question. Fix the trigger boundary."`
- **Selective Apply (Turn 2)**: `"Apply Blocker #1–#3 to handoff, skip Minor #1."`
