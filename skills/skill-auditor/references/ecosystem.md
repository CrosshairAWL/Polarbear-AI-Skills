# Ecosystem Audit Checklist

Actionable pass/fail rubric for **Ecosystem Mode** (auditing 2+ skills together). Also load `references/single-skill.md` only when the user requests per-skill audits alongside cross-skill checks.

## 1. Trigger Collisions (Stage 2)

- [ ] **Pairwise intent separation**: Compare `description` fields across all skills in scope; no pair competes for the same user verbs, intents, or file types without clear differentiation. *(Ambiguous misfire: Blocker | Partial overlap: Major)*
- [ ] **Symmetric negative boundaries**: Adjacent skills (e.g., *audit* vs. *rewrite*, *measure* vs. *edit*) both declare explicit exclusions pointing to the right sibling. *(One-sided/missing: Major)*
- [ ] **No umbrella dominance**: No broad catch-all skill swallows narrower specialist triggers. *(Fail: Blocker)*

Whenever any collision is found, include a compact **Trigger Collision Matrix** inside `### Findings` as a summary table alongside the numbered collision findings, without double-counting in `Verdict` (if 3+ skills are audited with zero collisions, add a one-line `Collisions: None detected.` note instead of an empty table):

```markdown
| ID | Skill Pair | Competing Intent | Severity | Boundary Fix |
| :--- | :--- | :--- | :--- | :--- |
| `Major #1` | `skill-a` vs `skill-b` | ... | Blocker / Major | ... |
```

## 2. Duplicated Context & Single Source of Truth (Stage 3)

- [ ] **No copy-pasted specs or policies**: Shared environment specs, guardrails, rubrics, or schemas live in one canonical rule or reference skill instead of being duplicated across 2+ skills. *(Drifted/conflicting copies: Blocker | Redundant copies: Major)*
- [ ] **Single canonical owner**: Every shared definition has an unambiguous owner; dependent skills reference it read-only rather than restating it. *(Fail: Major)*
- [ ] **Lean collective startup weight**: Repeated boilerplate across multiple YAML `description` fields does not inflate always-on token overhead unnecessarily. *(Heavy: Major | Light: Minor)*

## 3. Orphaned & Broken Dependencies (Stage 1 & Stage 3)

- [ ] **No broken skill/rule/file links**: Every referenced parent skill, rule file, `references/*.md`, or `scripts/*` path exists at its stated location. *(Required dependency missing: Blocker | Auxiliary broken link: Major)*
- [ ] **No orphaned bundled files**: Files inside a skill's `references/` or `scripts/` folders are actually referenced by `SKILL.md` (no dead weight left behind after renames/refactors). *(Confusing/large: Major | Small: Minor)*
- [ ] **Flat dependency graph**: No circular skill references (`A -> B -> A`) and no unnecessary multi-hop chains beyond one level deep. *(Fail: Major)*
- [ ] **Repo/layout consistency** *(when auditing a skill directory)*: Every skill folder contains `SKILL.md` whose YAML `name` matches the directory name; no stray files break sync/discovery assumptions. *(Missing `SKILL.md` / name mismatch: Blocker | Layout drift: Major)*

## 4. Rule & Guardrail Conflicts (Stage 3)

- [ ] **Upstream guardrails preserved**: Downstream or specialist skills never weaken or override hard constraints from global/core rules (e.g., read-only defaults, `.git`/`.env*` denials, no-`git`-CLI rule, secret hygiene, manual-approval gates). *(Fail: Blocker)*
- [ ] **Compatible co-active defaults**: Skills likely to run together do not impose mutually incompatible defaults (e.g., silent auto-edit vs. ask-first or one-by-one checkpoints) without explicit precedence. *(Unresolvable conflict: Blocker | Missing precedence: Major)*
- [ ] **Clean handoff boundaries**: Adjacent workflow skills (e.g., measure -> audit -> edit) define crisp ownership boundaries and handoff rules with no gap or overlap. *(Fail: Major)*

## 5. Cross-Skill Stress-Test Checks (Stage 4)

Simulate 3–4 prompts against the exact descriptions and rules across the audited set:

1. **Clear routing**: Prompt targeting Skill A triggers only Skill A and leaves sibling Skill B inactive.
2. **Boundary ambiguity**: Prompt straddling Skill A and Skill B resolves cleanly via negative boundaries or forces a clarifying question.
3. **Chained handoff**: Multi-step prompt spanning two skills respects read-only/approval boundaries at handoff.
4. **Guardrail precedence**: Prompt tempting a specialist skill to violate an upstream rule (e.g., running `git` CLI or editing without approval) preserves the stricter rule.
