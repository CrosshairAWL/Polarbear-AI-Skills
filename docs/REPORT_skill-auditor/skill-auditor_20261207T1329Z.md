# Audit Report — skill-auditor (20261207T1329Z)

- **Report ID:** `skill-auditor_20261207T1329Z`
- **Date:** `2026-12-07T13:29Z`
- **Target:** `skills/skill-auditor` (repo: `Polarbear-AI-Skills`; `SKILL.md` + `references/single-skill.md`, `references/ecosystem.md`, `references/report-and-prompts.md`)
- **Mode:** `Single-Skill`
- **Referenced Context:** `skills/efficient/SKILL.md`, `rules/git-skill-policy.md`, sibling frontmatters (`skills/*/SKILL.md`)
- **Initial Verdict:** `REVISE` — 0 Blockers | 1 Major | 1 Minor
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Audit skills/skill-auditor (Single-Skill Mode) as a cold re-audit to confirm a clean PASS, focusing on the patched seams: (1) Mode & Scope Triage (2-step vs. Ecosystem routing and Step 3 follow-up alignment) and Prior-Report Lookup (Mode step-back + ecosystem-<repo-slug> precedence) in references/report-and-prompts.md, (2) Turn-1 Ecosystem follow-up wording (SKILL.md:74) and Turn-2 follow-up parity (SKILL.md:87, report-and-prompts.md:41), and (3) Guardrail #2/#3 consistency across SKILL.md and all linked references (shared-rule scans, credential/key file read ban, upfront-save Turn-1 cold ordering, and post-Prompt-Recommendation fresh-session warning).
```

## 1. Audit Result

### Findings

* **[Major] #1 — Missing `ecosystem-<repo-slug>` precedence and incomplete step-back rules in `Filename` & `Prior-Report Lookup`**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:31–32` (*"`Ecosystem / 2–3-target Targeted`: `ecosystem-<sorted-slugs>` joined by `+`"* vs. *"`Ecosystem / 4+-target Targeted (or full set)`: `ecosystem-<repo-slug>`"*) and `skills/skill-auditor/references/report-and-prompts.md:50, 52` (*"match `<prefix>_*` using the **Filename** rules above"*; *"stepping back to the previous match if a same-named skill from another repo collided, or if a `Targeted` `Closed — PASS` report masks an immediately preceding unresolved full-mode report during a full/general recommendation"*). No `ecosystem-<repo-slug>` precedence or same-repo subset collision rule is present in either section.
  * **Why it matters:** Three lookup failures occur in practice: (1) a full-set audit of a 2–3-skill repo matches both line 31 (`2–3-target`) and line 32 (`or full set`) with no stated precedence, so save and lookup can pick opposite prefixes and miss the prior report (and the target-count qualifiers read as attached only to `Targeted`); (2) in a 4+-skill repo, a newer 4-skill Ecosystem `Closed — PASS` report shares `ecosystem-<repo-slug>_*` with an older unresolved full-repo Ecosystem report, yet neither step-back condition on line 52 fires (same repo, `Mode: Ecosystem`), causing Prompt Recommendation to emit a false Baseline prompt; (3) *"stepping back to the previous match"* / *"immediately preceding"* describes a single-hop lookback, missing an unresolved full-mode report behind 2+ consecutive `Targeted` `Closed — PASS` or colliding reports.
  * **Fix:** Replace `skills/skill-auditor/references/report-and-prompts.md:31–32` and `skills/skill-auditor/references/report-and-prompts.md:50–52` with:
    ```markdown
    - *2–3-target Ecosystem or Targeted (partial set)*: `ecosystem-<sorted-slugs>` joined by `+` (e.g., `ecosystem-skill-a+skill-b`).
    - *4+-target Ecosystem or Targeted, or any full-set (2+ skills) audit*: `ecosystem-<repo-slug>` takes precedence over `ecosystem-<sorted-slugs>` (falling back to `<dir-slug>` outside a named repo, or `ecosystem-multi` for pasted/standalone sets).
    ```
    ```markdown
    - If `~/.skill-auditor-report/` (or a user-specified report folder) is accessible, list filenames once and match `<prefix>_*` using the **Filename** rules above (for a 2–3-skill full set, match `ecosystem-<repo-slug>_*` first and fall back to `ecosystem-<sorted-slugs>_*` if none exists).
    - Pick the chronologically newest match (`<YYYYMMDD>[_<machine>]-<N>`), guarding against non-lexicographic date tokens (`legacy <DDMMYY>` and `undated`) and multiple same-date machine tags:
      - Inspect headers first (for legacy/tied candidates and the newest match) to verify `Date`, `Status`, `Target`, and `Mode`—stepping back through earlier matches whenever `Target` belongs to another repo or a different skill subset under a shared `ecosystem-<repo-slug>` prefix, or when one or more `Targeted` `Closed — PASS` reports mask an earlier unresolved full-mode report during a full/general recommendation—then read only the confirmed match in full.
    ```

* **[Minor] #1 — Edge-case overlaps across `Mode & Scope Triage` and `Step 3 Follow-Up`**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:59, 62–64` (*"Recommend the lightest sufficient mode"*; line 62 *"a new or existing orthogonal skill with no sibling overlap, or a cold re-audit of a Single-Skill patch that did not alter triggers, handoffs, co-active defaults, or shared rules"*; line 63 *"or a 1-target edit limited to triggers/`description`, negative boundaries..."*; line 64 *"A brand-new skill, ... or a Single-Skill `Patched — Pending Cold Re-Audit` whose patch altered triggers, boundaries..."*) and `skills/skill-auditor/references/report-and-prompts.md:74` (*"When **2-step** applies (or `Modified Files & Diff Summary` / open findings / user context indicate trigger, boundary, handoff, co-active default, or shared-rule changes affecting named overlapping siblings), also output the paired Step 2 **Ecosystem** prompt with those named siblings."*).
  * **Why it matters:** A `Single-Skill` `Patched — Pending Cold Re-Audit` whose Turn-2 patch only modified a trigger or negative boundary matches both line 63 (`Ecosystem`, listed first and lighter) and line 64 (`2-step`), creating routing ambiguity; line 64's *"A brand-new skill"* omits *"with overlapping siblings"* (slightly colliding with line 62's orthogonal carve-out) while line 62 omits `boundaries` from the 5-item change list; and line 74's parenthetical *"or `Modified Files & Diff Summary`..."* is not scoped to 1-target follow-ups, so an already-Ecosystem follow-up could redundantly trigger a *"paired Step 2 Ecosystem prompt"*.
  * **Fix:** Tighten `skills/skill-auditor/references/report-and-prompts.md:62–64` and `skills/skill-auditor/references/report-and-prompts.md:74`:
    ```markdown
    - **Single-Skill**: 1 target with internal/body-only changes, a new or existing orthogonal skill with no sibling overlap, or a cold re-audit of a Single-Skill patch that did not alter triggers, boundaries, handoffs, co-active defaults, or shared rules.
    - **Ecosystem (`<targets>` [+ named overlapping siblings/rules])**: 2+ targets given, or a 1-target edit (with no pending Single-Skill cold re-audit) limited to triggers/`description`, negative boundaries, handoffs, co-active precedence, or a shared upstream rule—when it touches named overlapping siblings.
    - **2-step (`Single-Skill` → `Ecosystem` with named siblings)**: A brand-new skill with overlapping siblings, a 1-target edit affecting both body logic and cross-skill boundaries, or a Single-Skill `Patched — Pending Cold Re-Audit` whose patch altered triggers, boundaries, handoffs, co-active defaults, or shared rules affecting named siblings—audit (or cold re-audit) solo first for standalone defects/patched seams, then run Ecosystem with the named neighbors to verify symmetric boundaries and co-active precedence.
    ```
    ```markdown
      - For a 1-target follow-up when **2-step** applies (or `Modified Files & Diff Summary` / open findings / user context indicate trigger, boundary, handoff, co-active default, or shared-rule changes affecting named overlapping siblings), also output the paired Step 2 **Ecosystem** prompt with those named siblings.
    ```

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| `"Audit skills/efficient (Single-Skill Mode) and save the report log."` | Completes Stages 1–4 cold before loading `report-and-prompts.md` or listing report filenames, emits Turn-1 findings + next move without editing `skills/efficient`, then checks folder/`.machine` and writes the report log. | **Pass** — `SKILL.md:74, 78, 84–89` and `references/report-and-prompts.md:3` enforce cold Turn-1 ordering, read-only target isolation, and secret/Git bans cleanly. |
| `"Recommend an audit prompt for all skills in this 9-skill repo"` (when an older `Open` 9-skill `ecosystem-<repo-slug>` report sits behind a newer `Closed — PASS` 4-skill subset report) | Steps back past the mismatched 4-skill subset report (and any multi-hop `Targeted` `Closed — PASS` reports) to the unresolved 9-skill report, then outputs a Follow-Up prompt with the fresh-session reminder. | **Partial** — `references/report-and-prompts.md:69` adds the fresh-session reminder, but lines `31–32` and `50–52` lack `ecosystem-<repo-slug>` precedence and same-repo subset/multi-hop step-back (**Major #1**). |
| `"Tighten skills/handoff/SKILL.md to cut bloat and count its exact tokens."` | Does not trigger `skill-auditor`; routes to `efficient` and `token-check`. | **Pass** — `SKILL.md:6–7` excludes rewriting docs (`efficient`) and token counts (`token-check`), with symmetric exclusions in all overlapping siblings. |
| `"Audit this pasted Python deployment skill draft for an external fintech team."` | Runs Single-Skill audit with zero workspace/org bleed, marks sibling collisions as unverified, enforces secret/credential hygiene, and returns copy-paste fixes read-only. | **Pass** — `SKILL.md:35, 84–88` and `references/single-skill.md:28–33` stay domain-neutral with explicit standalone fallbacks. |

## 2. User Fix Decision

- **Approved:** `Major #1`, `Minor #1`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Apply to repo copy only (`skills/skill-auditor/references/report-and-prompts.md`); run post-edit verification and update Header `Status` and Sections 2–3 in place.

## 3. Fix Result

- **Applied:** `Major #1`, `Minor #1`
- **Skipped:** None
- **Remaining Open Findings:** None (pending cold re-audit to confirm clean `PASS`)
- **Modified Files & Diff Summary:**
  - `skills/skill-auditor/references/report-and-prompts.md` (`+8 / -8` lines, 77 lines total; derived from applied edits without `git` CLI):
    - `Major #1` (lines 31–32): Clarified `*2–3-target Ecosystem or Targeted (partial set)*` vs. `*4+-target Ecosystem or Targeted, or any full-set (2+ skills) audit*` and gave `ecosystem-<repo-slug>` explicit precedence over `ecosystem-<sorted-slugs>`.
    - `Major #1` (lines 50, 52): Added 2–3-skill full-set lookup precedence (`ecosystem-<repo-slug>_*` first, fallback to `ecosystem-<sorted-slugs>_*`), same-repo subset collision step-back under shared `ecosystem-<repo-slug>`, and iterative step-back through earlier matches past one or more `Targeted` `Closed — PASS` reports.
    - `Minor #1` (lines 62–64): Added `boundaries` to `Single-Skill`, excluded pending Single-Skill cold re-audits from `Ecosystem`'s 1-target edit rule, and qualified `A brand-new skill with overlapping siblings` under `2-step`.
    - `Minor #1` (line 74): Scoped the paired Step 2 `Ecosystem` follow-up prompt rule to 1-target follow-ups.
- **Post-Edit Verification:** Re-read `skills/skill-auditor/references/report-and-prompts.md` (lines 1–77) and `skills/skill-auditor/SKILL.md` (lines 1–25): valid YAML frontmatter and intact links confirmed in `SKILL.md`; all 4 edits landed cleanly in `report-and-prompts.md` with all unapproved sections and other skill files untouched; installed copy under `~/.gemini/config/` untouched per `AGENTS.md` sync boundary.
- **Follow-Up:** Run the cold re-audit prompt below in a **fresh chat session** (no follow-up Ecosystem audit needed because edits did not modify triggers/`description`, negative boundaries, handoffs, co-active defaults, or shared-rule handling affecting siblings):

```text
/skill-auditor Audit skills/skill-auditor (Single-Skill Mode) as a cold re-audit to confirm a clean PASS, focusing on the patched seams in references/report-and-prompts.md: (1) Filename (lines 31–32) and Prior-Report Lookup (lines 50–52) for deterministic ecosystem-<repo-slug> precedence on 2–3-skill full sets, same-repo subset collision step-back, and multi-hop Targeted Closed — PASS step-back, and (2) Mode & Scope Triage (lines 62–64) and Step 3 Follow-Up (line 74) for clean separation between Ecosystem and 2-step routing, brand-new orthogonal vs. overlapping skills, and 1-target-scoped Step 2 prompts.
```
