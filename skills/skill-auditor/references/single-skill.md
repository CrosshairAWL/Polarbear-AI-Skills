# Single-Skill Audit Checklist

Actionable pass/fail rubric for **Single-Skill Mode** (and per-skill deep dives during Ecosystem Mode). Cite exact quotes, line numbers, or verified omissions for every failure; use default severities below unless concrete impact justifies adjusting.

## 1. Triggers & Frontmatter (Stage 2)

- [ ] **Valid YAML `name`**: Present, 1–64 chars, lowercase `a-z`/`0-9`/single `-`, matching parent directory (for saved skills). *(Fail: Blocker)*
- [ ] **Positive trigger precision**: `description` states **what** the skill does and **when** to invoke (natural user verbs, intents, file types), with core triggers front-loaded early (defer exact char targets to an active writing skill such as `efficient`, if present). *(Missing: Blocker | Under-specified/buried: Major)*
- [ ] **No trigger black holes**: Phrasing cannot misfire on casual chat or unrelated prompts (e.g., *"when done"* firing on *"thanks"*). *(Fail: Blocker)*
- [ ] **Negative boundaries**: Explicitly excludes adjacent tasks/skills (*"Not for..."*) whenever overlap risk exists. *(Missing with adjacent skill: Major | Active misfire/collision: Blocker)*

## 2. Clarity, Contradictions & Output Contract (Stage 3)

- [ ] **Zero contradictions**: No mutually exclusive constraints (e.g., *"under 20 lines"* vs. *"include full logs"*) across frontmatter, body, and `references/`. *(Fail: Blocker)*
- [ ] **Explicit decision rules**: Modes, branches, and stop conditions use concrete criteria rather than vague hedging (*"as needed"*, *"when appropriate"*). *(Fail: Major)*
- [ ] **Clear output & edge handling**: Procedural skills define expected output shape, verification checks, and what to do on missing/ambiguous input. *(Fail: Major)*

## 3. Modularity & Token Bloat (Stage 3)

- [ ] **Lean entrypoint**: `SKILL.md` stays a concise entrypoint focused on workflow and rules (defer exact line targets to `efficient`, if active); heavy rubrics, static tables, long templates, or multi-example blocks live in `references/` or `scripts/` one level deep. *(Fail: Major)*
- [ ] **No duplicate or textbook bloat**: Body does not duplicate checklists already in `references/` or explain generic basics the model already knows. *(Severe: Major | Light: Minor)*
- [ ] **Reference & link hygiene**: Every linked `references/`, `scripts/`, or referenced skill/rule path exists, no orphaned unlinked files sit in `references/` or `scripts/` (for saved skills), and lengthy reference files include a brief top TOC (defer line heuristics to `efficient`, if active). *(Required missing: Blocker | Auxiliary broken / confusing-large orphan: Major | Small orphan / missing TOC: Minor)*

## 4. Volatile-Data Grounding & Safety (Stage 3)

- [ ] **Volatile facts grounded**: No unverified hardcoded environment specs, OS/tool versions, local paths, quotas, or dynamic limits unless declared static constants; otherwise defers to user input or a source-of-truth skill. *(Breakage/hallucination risk: Blocker | Stale-prone: Major)*
- [ ] **Anti-hallucination fallbacks**: Every required output/template field specifies fallback behavior when context is missing (omit, ask, or mark `UNKNOWN`). *(Fail: Blocker)*
- [ ] **Secret & privacy hygiene**: Never instructs reading `.env*`, credentials, tokens, or private keys, and contains no exposed secrets or sensitive identifiers. *(Fail: Blocker)*

## 5. Scope Isolation (Stage 3)

- [ ] **No hidden domain bleed**: General-purpose skills do not hardcode narrow project-, org-, or person-specific fields/assumptions into required steps or base schemas. *(Severe bleed: Blocker | Partial: Major)*
- [ ] **Conditional extensions**: Domain-specific additions are strictly gated behind explicit triggers or optional sections. *(Fail: Major)*

## 6. Proportionality (Stage 3)

- [ ] **Structure matches scope**: No ceremonial sections, forced `references/` folders, or boilerplate out of proportion to task complexity. *(Fail: Minor)*
- [ ] **Short-skill protection (auditor check)**: Never penalize a concise single-purpose skill (e.g., 10–30 lines) for being short when triggers are crisp and failure modes are zero.

## 7. Upstream & Policy Alignment (Stage 3, Conditional)

Apply only when Stage 1 discovers upstream references or when the target touches Git workflows:

- [ ] **Referenced-context alignment**: Does not contradict upstream core/parent skills or rules, and avoids copy-pasting centralized definitions. *(Contradicts guardrail: Blocker | Duplication: Major)*
- [ ] **Git-skill policy** *(Git-related skills only — commits, diffs, PRs, changelogs, handoffs)*: Verify full compliance with any active upstream Git-skill policy (e.g., `rules/git-skill-policy.md`, loaded read-only in Stage 1); if none is active, enforce `SKILL.md` Guardrail #2 (no `git` CLI or `.git/` reads, secret hygiene) and confirm safe manual-approval boundaries. *(Fail: Blocker)*

## 8. Dry-Run Stress-Test Checks (Stage 4)

Simulate 3–4 prompts against the skill's exact wording:

1. **Ideal match**: Intended task triggers cleanly and produces unambiguous output.
2. **Edge case**: Missing or partial input triggers the fallback/question path without fabrication.
3. **Near-miss**: Similar keywords from an adjacent task do **not** trigger the skill.
4. **Cross-context** *(general-purpose skills)*: Two unrelated domains execute with zero scope bleed.
