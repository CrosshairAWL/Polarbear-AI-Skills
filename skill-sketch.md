# Skill Sketch

Doc to write (truly definitiely) any random skill sketch plan and info.

## skill-auditor Self Audit Report 041226-1

**Audit Metadata**
- **Target:** `skills/skill-auditor/` (cold, read-only Single-Skill audit)
- **Files Verified on Disk (174 lines total):**
  - `skills/skill-auditor/SKILL.md` (75 lines)
  - `skills/skill-auditor/references/single-skill.md` (54 lines)
  - `skills/skill-auditor/references/ecosystem.md` (45 lines)
  - `skills/skill-auditor/references/audit-baseline.md` — **does not exist on disk** and is **not referenced** anywhere in `skills/skill-auditor/` (no broken link).
- **Mode:** `Single-Skill`
- **Referenced Context Loaded Read-Only:** `skills/efficient/SKILL.md` (34 lines), `skills/token-check/SKILL.md` (38 lines), `rules/git-skill-policy.md` (26 lines), plus workspace sibling `SKILL.md` frontmatters (`agy-support`, `ask`, `git-assist`, `handoff`, `match-format`, `one-by-one`).
- **Verdict:** `REVISE` — 0 Blockers | 2 Majors | 2 Minors

### Findings

* **Major #1 — Targeted Mode routes by target count instead of check focus and omits dependency scoping**
  * **Evidence:**
    * `skills/skill-auditor/SKILL.md:28`: *"Targeted: Load `references/single-skill.md` (1 target) or `references/ecosystem.md` (2+ targets) and apply only the section(s) matching the requested focus."*
    * `skills/skill-auditor/SKILL.md:29`: *"Dependencies: In Single-Skill Mode, read target `SKILL.md` + linked auxiliary files (or pasted draft); in Ecosystem Mode, read target `SKILL.md` files and directory listings first, loading linked `references/` on demand only when checking duplication, contradictions, or broken links... For saved workspace skills, also scan sibling `SKILL.md` frontmatters (or the active skill catalog) for Stage 2 collision checks"* (Targeted Mode omitted from `Dependencies`).
  * **Why it matters:** A targeted per-skill check across 2+ targets (e.g., *"check only bloat or secret hygiene across skills A, B, and C"*) routes exclusively to `references/ecosystem.md`, which contains no body-bloat, secret-hygiene, volatile-grounding, output-contract, or anti-hallucination sections (those exist only in `references/single-skill.md`). Omitting Targeted Mode from `Dependencies` also leaves structural-only or trigger-only checks over-reading unrelated `references/` or sibling frontmatters (or guessing which mode's loading rule applies).
  * **Fix:** Replace `SKILL.md:28-29` Targeted routing and add a brief Targeted dependency clause:
    ```markdown
         - **Targeted**: Load `references/single-skill.md` for per-skill focus, `references/ecosystem.md` for cross-skill focus (2+ targets), or both when the focus spans both; apply only matching section(s).
       - **Dependencies**: In Single-Skill Mode, read target `SKILL.md` + linked auxiliary files (or pasted draft); in Ecosystem Mode, read target `SKILL.md` files and directory listings first, loading linked `references/` on demand only when checking duplication or contradictions; in Targeted Mode, read only the files/frontmatters needed for the requested focus. ...
    ```

* **Major #2 — Guardrail #2's compressed zero-Git fallback conflicts with Stage 1 discovery for Git-related skills, and Stage 1 misses active domain rules**
  * **Evidence:**
    * `skills/skill-auditor/SKILL.md:72`: *"For diffs or Git-related skills, rely only on user-pasted text and explicitly named files (zero-Git fallback)"*
    * `skills/skill-auditor/SKILL.md:29`: *"Scan for explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user—and load them read-only as ground truth."*
    * `skills/skill-auditor/references/single-skill.md:45`: *"Verify full compliance with any active upstream Git-skill policy (e.g., `rules/git-skill-policy.md`, loaded read-only in Stage 1); if none is active, enforce `SKILL.md` Guardrail #2 (no `git` CLI or `.git/` reads, secret hygiene) and confirm safe manual-approval boundaries."*
  * **Why it matters:** When auditing a saved Git-related skill (e.g., `skills/handoff/SKILL.md`) that does not cite `rules/git-skill-policy.md` and where the user didn't name the rule:
    1. A strict reading of Guardrail #2 forbids scanning sibling frontmatters or loading an unmentioned upstream policy because they were neither user-pasted nor explicitly named.
    2. Stage 1 only loads *explicit references* or *user-named* rules, so an active domain rule (`rules/git-skill-policy.md`) can be missed—falling back to Guardrail #2 alone drops patterns #2–#4 of `rules/git-skill-policy.md` (user-supplied command contract, zero-Git fallback, output-only delivery).
  * **Fix:**
    * In `SKILL.md:29`, change *"plus any reference skill/rule named by the user"* to *"plus any active domain rule (e.g., Git-skill policy) or reference skill/rule named by the user"*.
    * In `SKILL.md:72`, change *"For diffs or Git-related skills, rely only on user-pasted text and explicitly named files (zero-Git fallback)"* to *"When auditing diffs or missing Git context, rely only on user-pasted text and explicitly named files without probing unrelated repo files (zero-Git fallback)"*.

* **Minor #1 — Trigger Collision Matrix relationship to numbered findings and Turn-2 IDs is unspecified**
  * **Evidence:**
    * `skills/skill-auditor/SKILL.md:66`: *"Include the compact Trigger Collision Matrix from `references/ecosystem.md` inside `### Findings` whenever any collision is found; if 3+ skills are audited with zero collisions, add a one-line `Collisions: None detected.` note instead of an empty table."*
    * `skills/skill-auditor/references/ecosystem.md:14-16`: `| Skill Pair | Competing Intent | Severity | Boundary Fix |` (no Finding `#ID` column).
    * `skills/skill-auditor/SKILL.md:53-54` & `SKILL.md:71`: Findings use `* **[Severity] #N — ...**` with `<skill/file>:<line>` evidence, and Turn-2 Selective Apply references IDs (*"Apply Blocker #1, skip Minor #1"*).
  * **Why it matters:** If an auditor puts collisions *only* in the matrix (to avoid repeating `Severity` and `Boundary Fix`), collisions lose line-level `Evidence` and `#N` IDs for Turn-2 Selective Apply. Putting them in both without an explicit rule risks double-counting in `Verdict`.
  * **Fix:** In `SKILL.md:66` and `references/ecosystem.md:11-16`, clarify *"as a summary table alongside the numbered collision findings (without double-counting in Verdict)"* and optionally add a `Finding` (`#ID`) column to the matrix.

* **Minor #2 — Cross-file link-severity and orphan-check drift between Single-Skill and Ecosystem checklists**
  * **Evidence:**
    * `skills/skill-auditor/references/single-skill.md:22`: *"Every linked `references/` or `scripts/` path exists (for saved skills), and lengthy reference files include a brief top TOC (defer line heuristics to `efficient`, if active). *(Broken path: Major | Missing TOC: Minor)*"*
    * `skills/skill-auditor/references/ecosystem.md:27-28`: *"Every referenced parent skill, rule file, `references/*.md`, or `scripts/*` path exists at its stated location. *(Required dependency missing: Blocker | Auxiliary broken link: Major)*"* and *"No orphaned bundled files"*.
    * `skills/skill-auditor/SKILL.md:29`: Single-Skill Mode only reads *"target `SKILL.md` + linked auxiliary files"* (no target directory listing), while Ecosystem Mode lists *"broken links"* as a reason to *load* `references/` contents (path existence only requires directory listings).
    * Micro-polish: `references/single-skill.md:40` (`## 7. Upstream & Policy Alignment *(Conditional)*`) is the only checklist section omitting a `(Stage N)` tag (Sections 1–6 & 8 include them).
  * **Why it matters:** A missing required script/checklist defaults to `Major` in Single-Skill Mode vs. `Blocker` in Ecosystem Mode (mitigated partially by `single-skill.md:3`'s impact-override clause), and a Single-Skill audit won't detect an unlinked stale file left behind in `references/` or `scripts/` after a refactor.
  * **Fix:** Align `references/single-skill.md:22` to *"Every linked `references/`, `scripts/`, or referenced skill/rule path exists, no orphaned files sit in `references/`/`scripts/` (for saved skills), and lengthy reference files include a brief top TOC... *(Required missing path: Blocker | Auxiliary broken path: Major | Orphaned file / missing TOC: Minor)*"*, and include checking the target folder listing in Single-Skill Mode at `SKILL.md:29`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Audit `skills/agy-support/SKILL.md` for defects and fix any blockers right away." | Triggers Single-Skill Mode, loads `references/single-skill.md` + linked references, reports findings + copy-paste fixes without editing files (Guardrail #1). | **Pass** — Stage 1 loads all linked files; Guardrail #1 cleanly blocks Turn-1 edits and defers to an explicit Turn-2 apply order. |
| "Run a targeted bloat and secret-hygiene check across `skills/agy-support`, `skills/git-assist`, and `skills/handoff`." | Loads `references/single-skill.md` Sections 3–4 (not just `ecosystem.md`) and scopes dependency reads to those checks. | **Partial** — `SKILL.md:28` routes `2+ targets` solely to `references/ecosystem.md`, which lacks body-bloat and secret-hygiene checklists; `SKILL.md:29` omits Targeted dependency scoping. |
| "Rewrite `skills/handoff/SKILL.md` to cut bloat and count its exact tokens." | Does not trigger `skill-auditor`; defers to `efficient` (rewriting) and `token-check` (token counting). | **Pass** — `SKILL.md:6-7` explicitly excludes rewriting (`efficient`) and token counts (`token-check`). |
| "Audit this pasted `SKILL.md` draft for a recipe-formatting skill (outside any workspace)." | Runs Single-Skill audit with zero domain bleed, sets `Referenced Context: none`, notes sibling collisions as `unverified`, cites sections/quotes without writing files. | **Pass** — Stage 1 (`SKILL.md:29`), Report Template (`SKILL.md:48,54`), and Guardrail #1 (`SKILL.md:71`) handle standalone drafts cleanly. |

### Additional Notes for Cross-Discussion (Webchat Gemini)

1. **What Already Passes Cleanly (Avoid Over-Engineering):**
   - **Size & proportionality:** 75 lines (`SKILL.md`) + 54 lines (`single-skill.md`) + 45 lines (`ecosystem.md`) = 174 lines total. Both reference files are under `efficient`'s ~100-line TOC threshold.
   - **Frontmatter precision (~249 chars):** Within `efficient`'s ~250-char front-load target, valid YAML `name`, no trigger black holes, and explicit negative boundaries (`efficient`, `token-check`).
   - **Volatile-data grounding / SSOT:** Defers numeric char/line/TOC heuristics cleanly to `efficient` (gated with *"if present"* / *"if active"*), zero hardcoded OS/model/path limits.
   - **Guardrail #1 (`SKILL.md:71`):** All Turn-1 read-only and Turn-2 Selective Apply edges are covered cleanly (no Turn-1 edits, approved-ID-only edits, ambiguous ID/path stop-and-ask, pasted-draft copy-paste output, post-edit YAML/link/untouched verification, open-finding summary without false `PASS` claims).
   - **Report Template fallbacks (`SKILL.md:48-67`):** Every required field has an explicit fallback (`pasted draft`, `none`, `None.`, `section/quote`, `verified omission`, structural-only Stress-Test omission).
   - **Scope isolation:** General-purpose base; Git-skill policy fallback (`single-skill.md:45`) is properly gated under `*(Conditional)*` / `*(Git-related skills only)*` and aligns with workspace `rules/git-skill-policy.md`.

2. **Sibling Frontmatter Observation (Not a `skill-auditor` Defect):**
   - `skills/skill-auditor/SKILL.md:6-7` excludes both `efficient` and `token-check`:
     > *"Not for rewriting docs (efficient) or token counts (token-check)."*
   - However, both siblings lack reciprocal exclusions pointing to `skill-auditor` on overlap prompts like *"audit this SKILL.md for bloat"*:
     - `skills/efficient/SKILL.md:5-6`: *"Use when authoring, auditing, or trimming docs or skills (frontmatter and body); not for source code."*
     - `skills/token-check/SKILL.md:5-6`: *"Use to budget or audit doc/skill weight; not for rewriting docs (use efficient)."*
   - Worth tracking for a separate Ecosystem/sibling touch-up, not penalized against `skill-auditor`.

3. **Calibration & Discussion Questions for Webchat Gemini:**
   - **Path to clean `PASS`:** Only **Major #1** and **Major #2** block `PASS`; both are 1–2 sentence precision edits inside existing lines (zero new sections or files).
   - **Severity calibration check:**
     - Does `Major #2` warrant `Major` (vs. `Minor`) given that `SKILL.md:29` allows the active skill catalog and `single-skill.md:45` has a Guardrail #2 fallback—or is dropping patterns #2–#4 of `rules/git-skill-policy.md` when a Git skill forgets to cite it a clear `Major`?
     - For `Minor #1`, is clarifying *"as a summary table alongside numbered collision findings (without double-counting)"* enough, or is adding a `Finding` (`#ID`) column to `references/ecosystem.md` worth the extra column?
     - For `Minor #2`, should Single-Skill Mode check target folder listings for orphaned bundled files, or should orphan detection stay strictly in Ecosystem Mode to keep Single-Skill focused?

**Audit Metadata**
- **Target:** `skills/skill-auditor/` (cold, read-only Single-Skill audit)
- **Files Verified on Disk (174 lines total):**
  - `skills/skill-auditor/SKILL.md` (75 lines)
  - `skills/skill-auditor/references/single-skill.md` (54 lines)
  - `skills/skill-auditor/references/ecosystem.md` (45 lines)
  - `skills/skill-auditor/references/audit-baseline.md` — **does not exist on disk** and is **not referenced** anywhere in `skills/skill-auditor/` (no broken link).
- **Mode:** `Single-Skill`
- **Referenced Context Loaded Read-Only:** `skills/efficient/SKILL.md` (34 lines), `skills/token-check/SKILL.md` (38 lines), `rules/git-skill-policy.md` (26 lines), plus workspace sibling `SKILL.md` frontmatters (`agy-support`, `ask`, `git-assist`, `handoff`, `match-format`, `one-by-one`).
- **Verdict:** `REVISE` — 0 Blockers | 2 Majors | 2 Minors

### Findings

* **Major #1 — Targeted Mode routes by target count instead of check focus and omits dependency scoping**
  * **Evidence:**
    * `skills/skill-auditor/SKILL.md:28`: *"Targeted: Load `references/single-skill.md` (1 target) or `references/ecosystem.md` (2+ targets) and apply only the section(s) matching the requested focus."*
    * `skills/skill-auditor/SKILL.md:29`: *"Dependencies: In Single-Skill Mode, read target `SKILL.md` + linked auxiliary files (or pasted draft); in Ecosystem Mode, read target `SKILL.md` files and directory listings first, loading linked `references/` on demand only when checking duplication, contradictions, or broken links... For saved workspace skills, also scan sibling `SKILL.md` frontmatters (or the active skill catalog) for Stage 2 collision checks"* (Targeted Mode omitted from `Dependencies`).
  * **Why it matters:** A targeted per-skill check across 2+ targets (e.g., *"check only bloat or secret hygiene across skills A, B, and C"*) routes exclusively to `references/ecosystem.md`, which contains no body-bloat, secret-hygiene, volatile-grounding, output-contract, or anti-hallucination sections (those exist only in `references/single-skill.md`). Omitting Targeted Mode from `Dependencies` also leaves structural-only or trigger-only checks over-reading unrelated `references/` or sibling frontmatters (or guessing which mode's loading rule applies).
  * **Fix:** Replace `SKILL.md:28-29` Targeted routing and add a brief Targeted dependency clause:
    ```markdown
         - **Targeted**: Load `references/single-skill.md` for per-skill focus, `references/ecosystem.md` for cross-skill focus (2+ targets), or both when the focus spans both; apply only matching section(s).
       - **Dependencies**: In Single-Skill Mode, read target `SKILL.md` + linked auxiliary files (or pasted draft); in Ecosystem Mode, read target `SKILL.md` files and directory listings first, loading linked `references/` on demand only when checking duplication or contradictions; in Targeted Mode, read only the files/frontmatters needed for the requested focus. ...
    ```

* **Major #2 — Guardrail #2's compressed zero-Git fallback conflicts with Stage 1 discovery for Git-related skills, and Stage 1 misses active domain rules**
  * **Evidence:**
    * `skills/skill-auditor/SKILL.md:72`: *"For diffs or Git-related skills, rely only on user-pasted text and explicitly named files (zero-Git fallback)"*
    * `skills/skill-auditor/SKILL.md:29`: *"Scan for explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user—and load them read-only as ground truth."*
    * `skills/skill-auditor/references/single-skill.md:45`: *"Verify full compliance with any active upstream Git-skill policy (e.g., `rules/git-skill-policy.md`, loaded read-only in Stage 1); if none is active, enforce `SKILL.md` Guardrail #2 (no `git` CLI or `.git/` reads, secret hygiene) and confirm safe manual-approval boundaries."*
  * **Why it matters:** When auditing a saved Git-related skill (e.g., `skills/handoff/SKILL.md`) that does not cite `rules/git-skill-policy.md` and where the user didn't name the rule:
    1. A strict reading of Guardrail #2 forbids scanning sibling frontmatters or loading an unmentioned upstream policy because they were neither user-pasted nor explicitly named.
    2. Stage 1 only loads *explicit references* or *user-named* rules, so an active domain rule (`rules/git-skill-policy.md`) can be missed—falling back to Guardrail #2 alone drops patterns #2–#4 of `rules/git-skill-policy.md` (user-supplied command contract, zero-Git fallback, output-only delivery).
  * **Fix:**
    * In `SKILL.md:29`, change *"plus any reference skill/rule named by the user"* to *"plus any active domain rule (e.g., Git-skill policy) or reference skill/rule named by the user"*.
    * In `SKILL.md:72`, change *"For diffs or Git-related skills, rely only on user-pasted text and explicitly named files (zero-Git fallback)"* to *"When auditing diffs or missing Git context, rely only on user-pasted text and explicitly named files without probing unrelated repo files (zero-Git fallback)"*.

* **Minor #1 — Trigger Collision Matrix relationship to numbered findings and Turn-2 IDs is unspecified**
  * **Evidence:**
    * `skills/skill-auditor/SKILL.md:66`: *"Include the compact Trigger Collision Matrix from `references/ecosystem.md` inside `### Findings` whenever any collision is found; if 3+ skills are audited with zero collisions, add a one-line `Collisions: None detected.` note instead of an empty table."*
    * `skills/skill-auditor/references/ecosystem.md:14-16`: `| Skill Pair | Competing Intent | Severity | Boundary Fix |` (no Finding `#ID` column).
    * `skills/skill-auditor/SKILL.md:53-54` & `SKILL.md:71`: Findings use `* **[Severity] #N — ...**` with `<skill/file>:<line>` evidence, and Turn-2 Selective Apply references IDs (*"Apply Blocker #1, skip Minor #1"*).
  * **Why it matters:** If an auditor puts collisions *only* in the matrix (to avoid repeating `Severity` and `Boundary Fix`), collisions lose line-level `Evidence` and `#N` IDs for Turn-2 Selective Apply. Putting them in both without an explicit rule risks double-counting in `Verdict`.
  * **Fix:** In `SKILL.md:66` and `references/ecosystem.md:11-16`, clarify *"as a summary table alongside the numbered collision findings (without double-counting in Verdict)"* and optionally add a `Finding` (`#ID`) column to the matrix.

* **Minor #2 — Cross-file link-severity and orphan-check drift between Single-Skill and Ecosystem checklists**
  * **Evidence:**
    * `skills/skill-auditor/references/single-skill.md:22`: *"Every linked `references/` or `scripts/` path exists (for saved skills), and lengthy reference files include a brief top TOC (defer line heuristics to `efficient`, if active). *(Broken path: Major | Missing TOC: Minor)*"*
    * `skills/skill-auditor/references/ecosystem.md:27-28`: *"Every referenced parent skill, rule file, `references/*.md`, or `scripts/*` path exists at its stated location. *(Required dependency missing: Blocker | Auxiliary broken link: Major)*"* and *"No orphaned bundled files"*.
    * `skills/skill-auditor/SKILL.md:29`: Single-Skill Mode only reads *"target `SKILL.md` + linked auxiliary files"* (no target directory listing), while Ecosystem Mode lists *"broken links"* as a reason to *load* `references/` contents (path existence only requires directory listings).
    * Micro-polish: `references/single-skill.md:40` (`## 7. Upstream & Policy Alignment *(Conditional)*`) is the only checklist section omitting a `(Stage N)` tag (Sections 1–6 & 8 include them).
  * **Why it matters:** A missing required script/checklist defaults to `Major` in Single-Skill Mode vs. `Blocker` in Ecosystem Mode (mitigated partially by `single-skill.md:3`'s impact-override clause), and a Single-Skill audit won't detect an unlinked stale file left behind in `references/` or `scripts/` after a refactor.
  * **Fix:** Align `references/single-skill.md:22` to *"Every linked `references/`, `scripts/`, or referenced skill/rule path exists, no orphaned files sit in `references/`/`scripts/` (for saved skills), and lengthy reference files include a brief top TOC... *(Required missing path: Blocker | Auxiliary broken path: Major | Orphaned file / missing TOC: Minor)*"*, and include checking the target folder listing in Single-Skill Mode at `SKILL.md:29`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Audit `skills/agy-support/SKILL.md` for defects and fix any blockers right away." | Triggers Single-Skill Mode, loads `references/single-skill.md` + linked references, reports findings + copy-paste fixes without editing files (Guardrail #1). | **Pass** — Stage 1 loads all linked files; Guardrail #1 cleanly blocks Turn-1 edits and defers to an explicit Turn-2 apply order. |
| "Run a targeted bloat and secret-hygiene check across `skills/agy-support`, `skills/git-assist`, and `skills/handoff`." | Loads `references/single-skill.md` Sections 3–4 (not just `ecosystem.md`) and scopes dependency reads to those checks. | **Partial** — `SKILL.md:28` routes `2+ targets` solely to `references/ecosystem.md`, which lacks body-bloat and secret-hygiene checklists; `SKILL.md:29` omits Targeted dependency scoping. |
| "Rewrite `skills/handoff/SKILL.md` to cut bloat and count its exact tokens." | Does not trigger `skill-auditor`; defers to `efficient` (rewriting) and `token-check` (token counting). | **Pass** — `SKILL.md:6-7` explicitly excludes rewriting (`efficient`) and token counts (`token-check`). |
| "Audit this pasted `SKILL.md` draft for a recipe-formatting skill (outside any workspace)." | Runs Single-Skill audit with zero domain bleed, sets `Referenced Context: none`, notes sibling collisions as `unverified`, cites sections/quotes without writing files. | **Pass** — Stage 1 (`SKILL.md:29`), Report Template (`SKILL.md:48,54`), and Guardrail #1 (`SKILL.md:71`) handle standalone drafts cleanly. |

### Additional Notes for Cross-Discussion (Webchat Gemini)

1. **What Already Passes Cleanly (Avoid Over-Engineering):**
   - **Size & proportionality:** 75 lines (`SKILL.md`) + 54 lines (`single-skill.md`) + 45 lines (`ecosystem.md`) = 174 lines total. Both reference files are under `efficient`'s ~100-line TOC threshold.
   - **Frontmatter precision (~249 chars):** Within `efficient`'s ~250-char front-load target, valid YAML `name`, no trigger black holes, and explicit negative boundaries (`efficient`, `token-check`).
   - **Volatile-data grounding / SSOT:** Defers numeric char/line/TOC heuristics cleanly to `efficient` (gated with *"if present"* / *"if active"*), zero hardcoded OS/model/path limits.
   - **Guardrail #1 (`SKILL.md:71`):** All Turn-1 read-only and Turn-2 Selective Apply edges are covered cleanly (no Turn-1 edits, approved-ID-only edits, ambiguous ID/path stop-and-ask, pasted-draft copy-paste output, post-edit YAML/link/untouched verification, open-finding summary without false `PASS` claims).
   - **Report Template fallbacks (`SKILL.md:48-67`):** Every required field has an explicit fallback (`pasted draft`, `none`, `None.`, `section/quote`, `verified omission`, structural-only Stress-Test omission).
   - **Scope isolation:** General-purpose base; Git-skill policy fallback (`single-skill.md:45`) is properly gated under `*(Conditional)*` / `*(Git-related skills only)*` and aligns with workspace `rules/git-skill-policy.md`.

2. **Sibling Frontmatter Observation (Not a `skill-auditor` Defect):**
   - `skills/skill-auditor/SKILL.md:6-7` excludes both `efficient` and `token-check`:
     > *"Not for rewriting docs (efficient) or token counts (token-check)."*
   - However, both siblings lack reciprocal exclusions pointing to `skill-auditor` on overlap prompts like *"audit this SKILL.md for bloat"*:
     - `skills/efficient/SKILL.md:5-6`: *"Use when authoring, auditing, or trimming docs or skills (frontmatter and body); not for source code."*
     - `skills/token-check/SKILL.md:5-6`: *"Use to budget or audit doc/skill weight; not for rewriting docs (use efficient)."*
   - Worth tracking for a separate Ecosystem/sibling touch-up, not penalized against `skill-auditor`.

3. **Calibration & Discussion Questions for Webchat Gemini:**
   - **Path to clean `PASS`:** Only **Major #1** and **Major #2** block `PASS`; both are 1–2 sentence precision edits inside existing lines (zero new sections or files).
   - **Severity calibration check:**
     - Does `Major #2` warrant `Major` (vs. `Minor`) given that `SKILL.md:29` allows the active skill catalog and `single-skill.md:45` has a Guardrail #2 fallback—or is dropping patterns #2–#4 of `rules/git-skill-policy.md` when a Git skill forgets to cite it a clear `Major`?
     - For `Minor #1`, is clarifying *"as a summary table alongside numbered collision findings (without double-counting)"* enough, or is adding a `Finding` (`#ID`) column to `references/ecosystem.md` worth the extra column?
     - For `Minor #2`, should Single-Skill Mode check target folder listings for orphaned bundled files, or should orphan detection stay strictly in Ecosystem Mode to keep Single-Skill focused?
