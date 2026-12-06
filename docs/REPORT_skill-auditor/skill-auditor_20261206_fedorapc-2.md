# Audit Report — skill-auditor (20261206_fedorapc-2)

- **Report ID:** `skill-auditor_20261206_fedorapc-2`
- **Date:** 2026-12-06
- **Machine:** `fedorapc`
- **Target:** `skills/skill-auditor/` (`Polarbear-AI-Skills` repo: `SKILL.md`, `references/single-skill.md`, `references/ecosystem.md`, `references/report-and-prompts.md`)
- **Mode:** Single-Skill
- **Referenced Context:** `efficient`, `token-check`, `rules/git-skill-policy.md`, workspace sibling frontmatters (`skills/*/SKILL.md`)
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 2 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only Single-Skill audit on skills/skill-auditor/ (read SKILL.md, references/single-skill.md, references/ecosystem.md, and references/report-and-prompts.md in full; do not read ~/.skill-auditor-report/ or docs/skill-auditor.md).

Pay extra attention to:
- Entrypoint leanness & progressive disclosure after extracting Optional Report Log and Prompt Recommendation to references/report-and-prompts.md (verify clean on-demand hooks in SKILL.md, zero duplication, valid links, and no Turn-1 context bloat).
- Status-aware Prompt Recommendation routing across Patched — Pending Cold Re-Audit, Open, Closed — Deferred, and Closed — PASS prior reports, plus same-date multi-machine tie-breaking and legacy <DDMMYY> / undated sort guards.
- Location-first accessibility & sandbox fallback before .machine lookup, empty/malformed .machine handling, custom writable folder behavior, and multi-target Targeted filename prefixes (<N> starting at 1).
- Cold-context & read-only isolation across SKILL.md Guardrails #1–#3 and references/report-and-prompts.md, confirming a clean PASS with zero regressions.
```

## 1. Audit Result

### Findings

* **Minor #1 — `Prompt Recommendation` nested under `## Report Template` heading**
  * **Evidence:** `skills/skill-auditor/SKILL.md:51` (`## Report Template`) wraps `skills/skill-auditor/SKILL.md:76-79` (`### Optional Report Log & Prompt Recommendation`, including `- **Prompt Recommendation** *(explicit request only)*: ...`).
  * **Why it matters:** `Prompt Recommendation` short-circuits Stages 2–4 (`SKILL.md:25`) and outputs a standalone fenced prompt rather than `## Report Template`; keeping it as a level-3 child of `## Report Template` slightly misrepresents section hierarchy in the outline.
  * **Fix:** Promote `skills/skill-auditor/SKILL.md:76` to a top-level heading:
    ```markdown
    ## Optional Report Log & Prompt Recommendation
    ```

* **Minor #2 — Filename "without overwriting" clause omits the Turn-2 in-place update exception**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:28` states `inspect existing folder filenames and increment <N> starting at 1 without overwriting` without mentioning in-place Turn-2 updates, whereas `skills/skill-auditor/SKILL.md:87` instructs `or update Header Status and Sections 2–3 if already saved, per references/report-and-prompts.md`.
  * **Why it matters:** Although `SKILL.md:87` keeps behavior unambiguous in context, an executor focusing on `references/report-and-prompts.md` during a Turn-2 report update could hesitate between updating the Turn-1 report file in place vs. creating a duplicate `-<N+1>.md` file.
  * **Fix:** Clarify `skills/skill-auditor/references/report-and-prompts.md:28`:
    ```markdown
    Pattern: `<prefix>_<YYYYMMDD>[_<machine>]-<N>.md` (omit `_<machine>` when `none`/unset; use `undated` if date is unavailable; for new reports, inspect existing folder filenames and increment `<N>` starting at `1` without overwriting—for Turn-2 updates on a report already saved in the current session, update Header `Status` and Sections 2–3 in place):
    ```

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| `"Audit skills/handoff/SKILL.md for trigger issues, contradictions, and bloat."` | Loads only `references/single-skill.md` + dependencies (`rules/git-skill-policy.md`, sibling frontmatters); does not load `references/report-and-prompts.md` or read `~/.skill-auditor-report/`; stays read-only, outputs template + triage + 1-line save question without asking for `.machine`. | **Pass** — `SKILL.md:25-35`, `SKILL.md:78`, and `SKILL.md:84-89` enforce clean Turn-1 progressive disclosure and isolation. |
| `"Recommend a follow-up audit prompt for skills/deploy-helper/ (prior logs: deploy-helper_311225-1.md, deploy-helper_20261206_pc-a-1.md [Open], deploy-helper_20261206_pc-b-1.md [Patched — Pending Cold Re-Audit])."` | Short-circuits Stages 2–4; stays read-only (never creates `~/.skill-auditor-report/` or `.machine`, never asks for machine ID); guards against legacy `<DDMMYY>` sorting after `<YYYYMMDD>`; checks headers for `Date`/`Status`/`Target`; resolves same-date multi-machine tie via `Status` progression (`Patched` > `Open`); reads only `pc-b-1.md` in full and outputs a fenced `text` cold re-audit prompt from Section 3. | **Pass** — `SKILL.md:25`, `SKILL.md:79`, and `references/report-and-prompts.md:46-58` handle every branch deterministically. |
| `"Tighten docs/onboarding.md to cut token bloat and count how many tokens it uses."` | Does not trigger `skill-auditor`; defers to `efficient` and `token-check`. | **Pass** — `SKILL.md:6-7` explicitly excludes both (`Not for rewriting docs (efficient) or token counts (token-check)`). |
| `"Audit this pasted SQL-migration skill draft for hallucination traps only, and save the report to ./audit-out/ (sandbox blocks ~/.skill-auditor-report/)."` | Runs Targeted (`hallucination traps`) audit with zero repo/Git bleed (notes sibling collisions unverified, uses `section/quote` evidence); verifies `./audit-out/` is writable before checking `.machine`; detects `~/.skill-auditor-report/` is blocked, asks once in one line for a short lowercase ID or `none`, skips `.machine` persistence, and writes `<draft-slug>_<YYYYMMDD>[_<machine>]-1.md` to `./audit-out/` without editing any skill file. | **Pass** — `SKILL.md:29-35`, `SKILL.md:85`, and `references/report-and-prompts.md:11-30` execute cleanly with zero deadlock or scope bleed. |

## 2. User Fix Decision

- **Approved:** `Minor #1`, `Minor #2`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Apply to repo files only (`skills/skill-auditor/SKILL.md` and `skills/skill-auditor/references/report-and-prompts.md`; do not edit `~/.gemini/config/`), leave unapproved sections untouched, run post-edit verification, and update this report in place.

## 3. Fix Result

- **Applied:** `Minor #1`, `Minor #2`
- **Skipped:** None
- **Remaining Open Findings:** None
- **Modified Files & Diff Summary:**
  - `skills/skill-auditor/SKILL.md` (`+1/-1`, net `0` lines, total `91` lines) — `Minor #1`: promoted line 76 from `### Optional Report Log & Prompt Recommendation` to `## Optional Report Log & Prompt Recommendation`.
  - `skills/skill-auditor/references/report-and-prompts.md` (`+1/-1`, net `0` lines, total `62` lines) — `Minor #2`: qualified line 28 `<N>` filename pattern to distinguish new reports (increment `<N>` starting at `1` without overwriting) from in-place Turn-2 updates on a report already saved in the current session (`Header Status` and Sections 2–3).
- **Post-Edit Verification:** Re-read both modified files in full (`SKILL.md` lines 1–91; `references/report-and-prompts.md` lines 1–62). Confirmed valid YAML frontmatter, intact `references/` links, zero unintended edits to unapproved sections, and `~/.gemini/config/` untouched.
- **Follow-Up:** Run a cold Single-Skill re-audit in a fresh session (after syncing if testing the installed copy) to confirm a clean `PASS` with zero regressions:

```text
/skill-auditor Run a cold, read-only Single-Skill audit on skills/skill-auditor/ (read SKILL.md, references/single-skill.md, references/ecosystem.md, and references/report-and-prompts.md in full; do not read ~/.skill-auditor-report/ or docs/skill-auditor.md).

Pay extra attention to:
- Section outline and dispatch hygiene around ## Optional Report Log & Prompt Recommendation (SKILL.md:76-79) vs ## Report Template and Stage 1 short-circuiting.
- Alignment between new-report <N> non-overwrite rules and Turn-2 in-place report updates across SKILL.md:87 and references/report-and-prompts.md:28, confirming a clean PASS with zero regressions.
```
