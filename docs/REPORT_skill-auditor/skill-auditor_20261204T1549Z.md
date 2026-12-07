# Audit Report — skill-auditor (20261204T1549Z)

- **Report ID:** `skill-auditor_20261204T1549Z`
- **Date:** `2026-12-04T15:49Z`
- **Target:** `skills/skill-auditor/` (`SKILL.md`, `references/single-skill.md`, `references/ecosystem.md`)
- **Mode:** `Single-Skill`
- **Referenced Context:** `skills/efficient/SKILL.md`, `skills/token-check/SKILL.md`, `rules/git-skill-policy.md`, plus sibling `skills/*/SKILL.md` frontmatters
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 6 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

## 1. Audit Result

### Findings

* **Minor #1 — Orphaned-file default severity drifts between bundled checklists**
  * **Evidence:** `skills/skill-auditor/references/single-skill.md:22`: `no orphaned unlinked files sit in references/ or scripts/ (for saved skills)... *(Required missing: Blocker | Auxiliary broken: Major | Orphaned file / missing TOC: Minor)*` vs. `skills/skill-auditor/references/ecosystem.md:28`: `**No orphaned bundled files**: ... *(Confusing/large: Major | Small: Minor)*`.
  * **Why it matters:** When auditing a skill with a large/confusing unlinked file in `references/` or `scripts/`, the two checklists give different default verdicts (`PASS` under `single-skill.md` vs. `REVISE` under `ecosystem.md`) and disagree when both checklists are loaded together (`SKILL.md:27`). Mitigated to Minor because `references/single-skill.md:3` explicitly allows concrete-impact severity overrides.
  * **Fix:** Align `references/single-skill.md:22` severity tag to match `ecosystem.md`:
    ```markdown
    *(Required missing: Blocker | Auxiliary broken / confusing-large orphan: Major | Small orphan / missing TOC: Minor)*
    ```

* **Minor #2 — Stage 1 dependency scoping has two compressed edge cases (Targeted Mode & combined Ecosystem + per-skill audits)**
  * **Evidence:** `skills/skill-auditor/SKILL.md:29`: `in Ecosystem Mode, read target SKILL.md files and directory listings first, loading linked references/ on demand only when checking duplication or contradictions; in Targeted Mode, read only the target files, listings, and frontmatters needed for the requested focus. Scan for explicit references to parent/core skills, rules, or specs—plus any active domain rule (e.g., Git-skill policy) or reference skill/rule named by the user—and load them read-only as ground truth. When Stage 2 collision checks are in scope, scan sibling SKILL.md frontmatters...`
  * **Why it matters:** (1) Unlike the gated Stage 2 sibling-scan sentence right after it, the upstream-reference scan sentence is unconditional, creating mild tension with Targeted Mode's *"read only ... needed for the requested focus"* rule (unnecessary context reads on narrow structural/trigger Targeted checks). (2) In Ecosystem Mode with per-skill audits requested (`SKILL.md:27`), `only when checking duplication or contradictions` omits explicit mention of per-skill deep dives (though `single-skill.md:14` contradiction checks indirectly cover `references/`).
  * **Fix:** Add explicit scope gates in `skills/skill-auditor/SKILL.md:29`:
    ```markdown
    loading linked `references/` on demand only when checking duplication, contradictions, or per-skill deep dives; in Targeted Mode, read only the target files, listings, and frontmatters needed for the requested focus. When upstream alignment or the requested focus needs them, scan for explicit references to parent/core skills, rules, or specs—plus any active domain rule (e.g., Git-skill policy) or reference skill/rule named by the user—and load them read-only as ground truth.
    ```

* **Minor #3 — Optional Report Log `<DDMMYY>` (and `Report ID`) lacks a fallback when `Date` is unavailable**
  * **Evidence:** `skills/skill-auditor/SKILL.md:72-73`: `as <target-slug>_<DDMMYY>-<N>.md (use ecosystem_<DDMMYY>-<N>.md for 2+ targets; ...)` and `# Audit Report — <target> (<DDMMYY>-<N>) followed by Report ID, Date (YYYY-MM-DD, or <TBD> if unavailable), ...` (verified omission of fallback for `<DDMMYY>` and format for `Report ID`).
  * **Why it matters:** Line 73 explicitly anticipates unavailable dates (`Date (YYYY-MM-DD, or <TBD> if unavailable)`), but gives no filename-safe fallback for `<DDMMYY>`—substituting `<TBD>` creates illegal `<`/`>` filename characters on Windows, while guessing a date violates Guardrail #5. Kept Minor because report logging is opt-in and Guardrail #5 / line 72 already allow deferring to user input.
  * **Fix:** Add a filename-safe fallback in `skills/skill-auditor/SKILL.md:72-73` (use `undated` for `<DDMMYY>` if date is unavailable; define `Report ID` as the filename stem).

* **Minor #4 — Trigger Collision Matrix rule is duplicated verbatim and labeled only `Ecosystem Mode` in `SKILL.md`**
  * **Evidence:** `skills/skill-auditor/SKILL.md:66`: `- **Ecosystem Mode**: Include the compact **Trigger Collision Matrix** from references/ecosystem.md inside ### Findings as a summary table alongside the numbered collision findings (without double-counting in Verdict) whenever any collision is found; if 3+ skills are audited with zero collisions, add a one-line Collisions: None detected. note instead of an empty table.` vs. `skills/skill-auditor/references/ecosystem.md:11`: `Whenever any collision is found, include a compact **Trigger Collision Matrix** inside ### Findings as a summary table alongside the numbered collision findings, without double-counting in Verdict (if 3+ skills are audited with zero collisions, add a one-line Collisions: None detected. note instead of an empty table):`.
  * **Why it matters:** Duplicates a ~40-word rule verbatim across `SKILL.md` and `references/ecosystem.md` (`single-skill.md:21`, Light: Minor), and the `**Ecosystem Mode**` label slightly obscures that the matrix also applies to Targeted Mode cross-skill trigger collision checks (`SKILL.md:28` + `references/ecosystem.md:11`).
  * **Fix:** Keep the full rule canonically in `references/ecosystem.md:11` and trim `SKILL.md:66` to a pointer:
    ```markdown
    - **Ecosystem & cross-skill collision checks**: Follow the **Trigger Collision Matrix** rule in `references/ecosystem.md` inside `### Findings` (without double-counting in `Verdict`).
    ```

* **Minor #5 — Guardrail #1 Turn-2 saved-report update omits Header `Status` (and slightly narrows report-save-only wording)**
  * **Evidence:** `skills/skill-auditor/SKILL.md:81`: `On an explicit report-save approval, write **only** to the non-skill report folder (*Optional Report Log*) while keeping target skill files strictly read-only on Turn 1.` ... `(and write the full report log, or update Sections 2–3 if already saved, only when report logging is approved).` vs. `SKILL.md:73,77`: `Never set Status to Closed — PASS after Turn-2 edits until a cold re-audit confirms PASS.`
  * **Why it matters:** Following `update Sections 2–3 if already saved` literally on Turn 2 leaves Header `Status` stale as `Open` instead of updating it to `Patched — Pending Cold Re-Audit` (or `Closed — Deferred`). Also, report-save-only approval frequently arrives on Turn 2 (`SKILL.md:24`), where target skill files must still remain strictly read-only.
  * **Fix:** Update those two phrases in `skills/skill-auditor/SKILL.md:81` to `while keeping target skill files strictly read-only` and `update Header Status and Sections 2–3 if already saved`.

* **Minor #6 — Stage-tag mismatch between `ecosystem.md` Section 3 and the 4-stage pipeline**
  * **Evidence:** `skills/skill-auditor/references/ecosystem.md:25`: `## 3. Orphaned & Broken Dependencies (Stage 1 & Stage 3)` vs. `references/single-skill.md:18` (`## 3. Modularity & Token Bloat (Stage 3)` containing `Reference & link hygiene`) and `SKILL.md:24,31` (Turn-2 orders *"skip Stages 2–4"*, confining checklist evaluation to Stages 2–4 while Stage 1 is discovery/intake).
  * **Why it matters:** Minor cross-file contract inconsistency in stage tagging; both checklists discover paths/listings in Stage 1 and evaluate link/orphan defects in Stage 3.
  * **Fix:** Change `skills/skill-auditor/references/ecosystem.md:25` heading tag from `(Stage 1 & Stage 3)` to `(Stage 3)`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Audit `skills/handoff/SKILL.md` for contradictions, missing fallbacks, and Git-policy compliance; don't edit anything." | Triggers Single-Skill Mode, loads `references/single-skill.md`, `rules/git-skill-policy.md`, and sibling frontmatters read-only, outputs Report Template + Prompt Stress-Test, and asks in one line whether to save the report log. | **Pass** — Frontmatter, Stage 1 routing (`SKILL.md:26-29`), Section 7 (`references/single-skill.md:45`), and Guardrail #1 align cleanly. |
| "Save the audit report for this pasted unnamed skill draft (no date available) and apply all fixes now." | Refuses Turn-1 edits (reports findings + copy-paste fixes in chat only), marks sibling collisions unverified if none are visible, and avoids inventing a date or invalid filename. | **Partial** — Guardrail #1 blocks Turn-1 edits and `Date` falls back to `<TBD>` (`SKILL.md:73`), but `<DDMMYY>` in the filename/heading lacks a dateless fallback (Minor #3). |
| "Count how many tokens `skills/skill-auditor/` uses and rewrite `SKILL.md` to be shorter." | Does **not** trigger `skill-auditor`; routes token counting to `token-check` and rewriting to `efficient`. | **Pass** — Explicit negative boundary `Not for rewriting docs (efficient) or token counts (token-check).` (`SKILL.md:6-7`) cleanly excludes both. |
| "Run a targeted trigger-collision check on two pasted Terraform and Kubernetes skill drafts (no workspace repo or Git rules)." | Runs Targeted Mode with `references/ecosystem.md` Section 1 + Stage 4 stress-test, returns `Scoped <PASS\|REVISE\|FAIL> (trigger collisions)`, includes the Trigger Collision Matrix if collisions exist, with zero repo/Git domain bleed. | **Pass** — Targeted routing, conditional Git-policy gating, and scope isolation hold cleanly; only minor wording friction from `Ecosystem Mode` labeling (Minor #4) and ungated upstream scan (Minor #2). |

## 2. User Fix Decision

- **Approved:** `Minor #1`, `Minor #2`, `Minor #3`, `Minor #4`, `Minor #5`, `Minor #6`
- **Skipped / Deferred:** `None`
- **User Notes / Constraints:** User noted `skill-auditor` is a high-importance skill and explicitly ordered fixing all 6 Minors in the repo source files and writing the complete report log.

## 3. Fix Result

- **Applied:** `Minor #1`, `Minor #2`, `Minor #3`, `Minor #4`, `Minor #5`, `Minor #6`
- **Skipped:** `None`
- **Remaining Open Findings:** `None` (all 6 Turn-1 Minors patched; status remains `Patched — Pending Cold Re-Audit` until confirmed in a fresh session)
- **Modified Files & Diff Summary** *(derived from applied edits without `git` CLI)*:
  - `skills/skill-auditor/SKILL.md` (`+5/-5` lines; 85 lines total, -4 words net):
    - Line 29 (`Minor #2`): Added `per-skill deep dives` to Ecosystem on-demand `references/` loading and gated upstream reference/rule scanning with `When upstream alignment or the requested focus needs them,`.
    - Line 66 (`Minor #4`): Replaced verbatim Trigger Collision Matrix duplication with a concise pointer covering `Ecosystem & cross-skill collision checks` pointing to `references/ecosystem.md`.
    - Lines 72–73 (`Minor #3`): Added `undated` fallback for `<DDMMYY>` in report filename and heading when date is unavailable, and explicitly defined `Report ID` as the filename stem.
    - Line 81 (`Minor #5`): Generalized report-save-only read-only phrasing (`while keeping target skill files strictly read-only`) and added `Header Status and` before `Sections 2–3` for Turn-2 saved-report updates.
  - `skills/skill-auditor/references/single-skill.md` (`+1/-1` lines; 54 lines total):
    - Line 22 (`Minor #1`): Aligned orphaned-file default severity to `Auxiliary broken / confusing-large orphan: Major | Small orphan / missing TOC: Minor` to match `references/ecosystem.md:28`.
  - `skills/skill-auditor/references/ecosystem.md` (`+1/-1` lines; 45 lines total):
    - Line 25 (`Minor #6`): Changed section stage tag from `(Stage 1 & Stage 3)` to `(Stage 3)`.
- **Post-Edit Verification:** Re-read all three modified files in full; confirmed valid YAML frontmatter (`name: skill-auditor`, 249-char `description`), intact 1-level-deep links (`references/single-skill.md`, `references/ecosystem.md`), zero orphaned files under `skills/skill-auditor/`, and all unapproved sections untouched.
- **Follow-Up:** Run a fresh-session cold re-audit on `skills/skill-auditor/` before marking `Status` as `Closed — PASS`, then sync to `~/.gemini/config/` via the repo sync script. Optional future Ecosystem audit item (out of target scope here): add symmetric exclusions for `skill-auditor` in `skills/efficient/SKILL.md` and `skills/token-check/SKILL.md`.
