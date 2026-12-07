# Audit Report — skill-auditor (20261207T1842Z)

- **Report ID:** `skill-auditor_20261207T1842Z`
- **Date:** `2026-12-07T18:42Z`
- **Target:** `skills/skill-auditor/` (`skills/skill-auditor/SKILL.md`, `skills/skill-auditor/references/report-and-prompts.md`) in `Polarbear-AI-Skills`
- **Mode:** `Targeted (Optional Report Log, Prior-Report Lookup, Guardrails #1/#3)`
- **Referenced Context:** `skills/skill-auditor/references/single-skill.md`, `skills/efficient/SKILL.md`, `rules/git-skill-policy.md`
- **Initial Verdict:** `Scoped REVISE (Optional Report Log, Prior-Report Lookup, Guardrails #1/#3)` — 0 Blockers | 3 Majors | 4 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only Targeted audit on skills/skill-auditor/ focusing on the updated Optional Report Log, Prompt Recommendation prior-report lookup, and Guardrails #1/#3 in skills/skill-auditor/SKILL.md and skills/skill-auditor/references/report-and-prompts.md (load references/single-skill.md; load skills/efficient/SKILL.md and rules/git-skill-policy.md read-only; do not read ~/.skill-auditor-report/). Check for UTC/fallback edge cases, same-minute _02 collisions, mixed legacy lookup ties, stale .machine leftovers, and Turn-1 read-only / cold-context isolation.
```

## 1. Audit Result

### Findings

* **Major #1 — Non-monotonic `Status` tie-breaker and missing mixed-UTC / `undated-*` lookup rules**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:47-49`:
    > `- Pick the chronologically newest match (<YYYYMMDD>T<HHMM>Z[_<NN>], or fallback <YYYYMMDD>-<NN>), guarding against non-lexicographic tokens (undated-*, legacy <DDMMYY>, or unmigrated _<machine>-<N> filenames):`
    > `- If legacy/fallback reports remain tied on a day-only Date (YYYY-MM-DD), resolve via clearer Status progression; if still ambiguous, ask the user which report to target (never rely on OS file modification time, which breaks across Git checkouts).`
  * **Why it matters:** Four concrete lookup failures occur in mixed folders:
    1. **Status-progression inversion:** Because Turn-2 edits update the *same* file in place (`report-and-prompts.md:22`), two distinct files on the same day are separate audit runs where any `Status` pair can occur in either chronological order (e.g., an earlier `Closed — PASS` baseline followed by a later `Open` or `Patched — Pending Cold Re-Audit` regression). Ranking by undefined `"clearer Status progression"` can select the older `Closed — PASS` report and silently drop unresolved findings.
    2. **Mixed UTC vs. same-day day-only blind spot:** Line 49 only covers ties `"on a day-only Date (YYYY-MM-DD)"`, and line 47 does not flag same-day `<YYYYMMDD>-<NN>` vs. `<YYYYMMDD>T<HHMM>Z`. Because `-` (45) < `T` (84) in ASCII, `20261208T0100Z` sorts after `20261208-01` even though a day-only report on `2026-12-08` (legacy or fallback, possibly unzoned local date) has unknown time-of-day and cannot be ordered against `2026-12-08T01:00Z`.
    3. **Missing `undated-*` (`Date: <TBD>`) rule:** Line 47 flags `undated-*` as non-lexicographic (`u` > `2`), but lines 48–49 define no rule once the header shows `Date: <TBD>`—leaving an agent to either silently drop a newer unresolved `undated-01` report or let an old `undated-01` mask newer dated reports.
    4. **Unnecessary ties on numbered sequences:** Same-day `<YYYYMMDD>-01` vs. `-02` or same-machine legacy `_<machine>-2` vs. `_<machine>-10` share a day-only `Date` yet have deterministic numeric order (`02 > 01`, `10 > 2`).
  * **Fix:** Replace `report-and-prompts.md:49` (and align line 47's guard list to include same-day `<YYYYMMDD>-<NN>` vs. `<YYYYMMDD>T<HHMM>Z`):
    ```markdown
    - Order candidates by parsed timestamp/date and numeric suffix (`<YYYYMMDD>T<HHMM>Z[_<NN>]`, same-day `<YYYYMMDD>-<NN>`, or same-machine legacy `_<machine>-<N>`), never by OS file modification time (which breaks across Git checkouts). Treat cross-format same-day pairs (UTC timestamp vs. day-only fallback/legacy on the same `YYYY-MM-DD`), cross-machine same-day legacy reports, and any matching `undated-*` (`Date: <TBD>`) alongside dated reports as chronologically ambiguous: inspect headers and ask the user which report to target (listing `Report ID`, `Date`, `Mode`, and `Status`) rather than guessing from `Status`.
    ```

* **Major #2 — Same-minute `_02` lookup inverts under `en_US.UTF-8` `ls`, and write logic permits gap-backfill**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:20-21`, `32`, and `47`:
    > `- **Same-minute collision**: Inspect existing folder filenames before writing; if the target filename already exists, append _<NN> starting at _02 (<prefix>_<YYYYMMDD>T<HHMM>Z_02.md) so it sorts strictly after .md (_ > . in ASCII) without overwriting.`
    > `- **Missing clock/timezone fallback**: ... use <prefix>_<YYYYMMDD>-<NN>.md (zero-padded starting at 01, inspecting existing filenames without overwriting)`
  * **Why it matters:**
    1. **Locale collation inversion on lookup:** Verified via `LC_ALL=C` vs. `LC_ALL=en_US.UTF-8` `sort`: while `_` > `.` in ASCII (`LC_ALL=C`), under default Linux/Fedora UTF-8 collation (`en_US.UTF-8`, used by `ls`), punctuation is ignored in primary collation so `foo_20261208T1745Z_02.md` sorts **before** `foo_20261208T1745Z.md` (`0` < `m`). Because both files have identical header `Date: 2026-12-08T17:45Z` (line 32), an agent taking the last listed filename picks the stale `.md` instead of `_02.md`.
    2. **Gap-backfill on write:** Checking only `"if the target filename already exists"` (line 20) or `"starting at 01 ... without overwriting"` (line 21) backfills `.md` or `-01` if the first report was deleted/moved while `_02` or `-02` remains, making the newer report sort older than the existing one; line 20 also does not explicitly state incrementing past existing `_02`/`_03`.
  * **Fix:** Update lines 20–21 to compute `max + 1` across matching prefix/timestamp tokens, and explicitly define parsed suffix ranking in line 47:
    ```markdown
    - **Same-minute collision**: Inspect all existing `<prefix>_<YYYYMMDD>T<HHMM>Z*.md` filenames before writing; if none exist, write `.md`, otherwise append zero-padded `_<NN>` using `max(existing <NN>, 1) + 1` (e.g., `_02`, `_03`) so it avoids overwriting, never backfills gaps, and sorts after `.md` in ASCII (`_` > `.`).
    - **Missing clock/timezone fallback**: If UTC time cannot be determined accurately (date-only harness or unknown numeric offset), use `<prefix>_<YYYYMMDD>-<NN>.md` with zero-padded `max(existing <NN>, 0) + 1` (starting at `01`, never backfilling deleted gaps); if date is also unavailable, use `<prefix>_undated-<NN>.md` with the same `max + 1` rule.
    ```
    And in line 47: explicitly rank `<YYYYMMDD>T<HHMM>Z[_<NN>]` by parsed UTC timestamp then numeric suffix (`bare Z` = `01` < `_02` < `_03`), independent of `ls`/locale collation order.

* **Major #3 — Load-order catch-22 on Turn-1 upfront report-save approval**
  * **Evidence:** `skills/skill-auditor/SKILL.md:78`, `89` and `skills/skill-auditor/references/report-and-prompts.md:3`:
    > `SKILL.md:78`: `on explicit approval, load references/report-and-prompts.md and follow Optional Report Log.`
    > `SKILL.md:89`: `(including Turn-1 audits with upfront report-save approval—complete Stages 1–4 cold first, then list folder filenames only to check collisions or compute <NN>)`
    > `report-and-prompts.md:3`: `Never load this file before completing Stages 1–4 of a Turn-1 audit (even when report saving is approved upfront)`
  * **Why it matters:** On a Turn-1 audit where the user approves report saving upfront, the agent has only read `SKILL.md`. `SKILL.md:78` instructs loading `references/report-and-prompts.md` on explicit approval without waiting for Stages 1–4, and Guardrail #3 (`SKILL.md:89`) defers only *listing folder filenames*—not loading `report-and-prompts.md`. The `"Never load this file before completing Stages 1–4"` gate lives exclusively inside `report-and-prompts.md:3`, making it unreachable until after the rule is already violated (loading 73 lines / ~11 KB including prior-report lookup rules into the cold audit context).
  * **Fix:** Mirror the post-Stages-1–4 load gate in `SKILL.md:78` and `SKILL.md:89`:
    ```markdown
    - **End of Turn 1** *(if report saving was not already requested)*: Ask in one line whether to save the report log. Never write/update a report or create `~/.skill-auditor-report/` without explicit save approval; on explicit approval (after completing Stages 1–4 for Turn-1 audits), load `references/report-and-prompts.md` and follow **Optional Report Log**.
    ```
    And in `SKILL.md:89`: `complete Stages 1–4 cold first, then load references/report-and-prompts.md and list folder filenames only to check collisions or compute <NN>`.

* **Minor #1 — 2–3-skill full-set lookup short-circuits on `ecosystem-<repo-slug>_*` and omits `<repo-slug>` lowercase normalization**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:28` (`ecosystem-<repo-slug>` with no lowercase requirement, unlike line 26's `"lowercase YAML name"`) and `46` (`match ecosystem-<repo-slug>_* first and fall back to ecosystem-<sorted-slugs>_* if none exists`).
  * **Why it matters:** If an `ecosystem-<repo-slug>_*` file exists from a different repo/subset (skipped in line 48) or is older than an unmigrated `ecosystem-<sorted-slugs>_*` report, `"if none exists"` stops before checking `ecosystem-<sorted-slugs>_*`. Mixed-case `<repo-slug>` (e.g., `Polarbear-AI-Skills` vs. `polarbear-ai-skills`) also causes lookup misses on case-sensitive Linux filesystems.
  * **Fix:** Specify lowercase hyphenated `<repo-slug>` / `<dir-slug>` in line 28, and change line 46's parenthetical to: `(for a 2–3-skill full set, pool both ecosystem-<repo-slug>_* and ecosystem-<sorted-slugs>_* matches before picking the newest valid Target)`.

* **Minor #2 — Unresolved `Targeted` report can mask an earlier unresolved full-mode report during full/general lookup**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:48`:
    > `or when one or more Targeted Closed — PASS reports mask an earlier unresolved full-mode report during a full/general recommendation`
  * **Why it matters:** If a `Single-Skill` audit (`Patched — Pending Cold Re-Audit`) is followed by a narrow `Targeted (bloat)` audit (`Open`), stopping at the newer `Targeted` report during a full/general recommendation drops the earlier unresolved full-mode findings.
  * **Fix:** Expand the clause to step past `Targeted` `Closed — PASS` reports and, when a newer unresolved `Targeted` report coexists with an earlier unresolved full-mode report during a full/general recommendation, surface both (or note the earlier unresolved full-mode report alongside the targeted one).

* **Minor #3 — Guardrail #1 combined Turn-2 apply+save wording tension and Guardrail #3 `"heavily edited"` loophole**
  * **Evidence:** `skills/skill-auditor/SKILL.md:85` (`write **only** to the non-skill report folder ... while keeping target skill files strictly read-only`) and `skills/skill-auditor/references/report-and-prompts.md:7` (`keep target skill files strictly read-only during report-save turns`) vs. `skills/skill-auditor/SKILL.md:87` (combined Turn-2 apply + report save/update); also `skills/skill-auditor/SKILL.md:89` (`drafted, heavily edited, or whose prior report was read`) vs. `skills/skill-auditor/references/report-and-prompts.md:38` (`Never set Status to Closed — PASS after Turn-2 edits until a cold re-audit confirms PASS`).
  * **Why it matters:** A literal reading of line 85 / line 7 conflicts with combined Turn-2 *"Apply Major #1 and save/update the report"* orders; `"heavily edited"` in Guardrail #3 implies small Turn-2 edits can be cold-re-audited in the same chat despite line 38 forbidding it.
  * **Fix:** Scope `SKILL.md:85` and `report-and-prompts.md:7` to `"report-save-only turns (unless paired with an explicit Turn-2 apply order)"`, and change `SKILL.md:89` from `"drafted, heavily edited,"` to `"drafted, edited,"`.

* **Minor #4 — Host-clock ambiguity vs. shell-approval boundary and blocked-listing fallback filename note**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:13` (hardcodes `instruct the user to create ~/.skill-auditor-report/` and omits filename/collision note when listing is blocked) and `18` (`converted from session time + timezone offset or host clock when available`).
  * **Why it matters:** Without stating preference for session metadata with a numeric offset (and falling back on ambiguous abbreviations like `CST`/`IST` or unapproved shell commands under `rules/git-skill-policy.md:10`), an agent may trigger unnecessary terminal clock calls or misconvert ambiguous timezone names. When listing is blocked on fallback (line 13), the agent cannot verify same-minute `_02` or `-<NN>` collisions, and custom user-specified folders shouldn't be overwritten with `~/.skill-auditor-report/` in the user prompt.
  * **Fix:** Clarify line 18: `(prefer session time + numeric timezone offset; use an exposed/permitted host UTC clock only if absent, otherwise use the fallback below)`. In line 13, say `create the target folder (default ~/.skill-auditor-report/ ...)` and note using base `.md` (or `-01`) with a 1-line warning that collision checks were skipped when listing was blocked.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Audit `skills/foo/` and save the report to `~/.skill-auditor-report/`."* | Run Stages 1–4 cold first (do not load `report-and-prompts.md` or read prior reports), then load `report-and-prompts.md`, list filenames only, save UTC report without `.machine` sidecars, keep `skills/foo/` read-only. | **Partial** — `SKILL.md:84,89` keep `skills/foo/` read-only and block prior-report content reads (and zero `.machine` leftovers exist), but `SKILL.md:78,89` omit deferring `report-and-prompts.md` load until after Stages 1–4 (Major #3). |
| *"Recommend an audit prompt for `skills/foo/`."* (folder on Linux `en_US.UTF-8` contains `foo_20261208T1745Z.md` and `foo_20261208T1745Z_02.md`) | Select `foo_20261208T1745Z_02.md` as newest despite `ls` sorting `_02.md` before `.md` and identical header `Date: 2026-12-08T17:45Z`. | **Fail** — `report-and-prompts.md:47` does not specify parsed timestamp + numeric `_<NN>` ranking (`bare Z` = `01` < `_02`) independent of locale collation (Major #2). |
| *"Draft a follow-up audit prompt for `skills/foo/`."* (folder has `foo_20261208T0100Z.md` `Open`, legacy `foo_081226_fedora-1.md` `Date: 2026-12-08` `Closed — PASS`, and `foo_undated-01.md` `Date: <TBD>` `Open`) | Detect mixed-granularity same-day tie and `undated-*` ambiguity; ask user to choose instead of picking `Closed — PASS` via `Status` progression. | **Fail** — `report-and-prompts.md:47-49` lacks UTC-vs-day-only and `undated-*` tie rules, and `"clearer Status progression"` risks picking `Closed — PASS` over `Open` (Major #1). |
| *"Save the report log."* (harness shows `2026-12-08 01:30 CST`, folder listing/writing blocked) | Avoid shell clock/guessing `CST` offset, use `foo_20261208-01.md`, avoid `.git`/`.machine`, fall back to copy-paste Markdown in chat noting skipped collision check. | **Partial** — Date-only fallback, zero `.machine`/`.git` usage, and immediate chat Markdown fallback trigger cleanly; minor gaps on ambiguous tz/host-clock preference and skipped-collision note (Minor #4). |
| *"Audit `skills/foo/` for trigger issues."* (no save approval) | Stay strictly read-only, never load `report-and-prompts.md`, never list or create `~/.skill-auditor-report/`, end Turn 1 with a 1-line save question. | **Pass** — `SKILL.md:78,84,89` enforce strict Turn-1 read-only and cold-context isolation. |

**Verified Clean:** Zero stale `.machine` leftovers across `skills/skill-auditor/` (directory listing and `grep` confirm the only `machine` mention is the intentional legacy filename guard at `report-and-prompts.md:47`); full compliance with `rules/git-skill-policy.md` (no `git` CLI, `.git/`, `.env*`, or OS mtime reliance).

## 2. User Fix Decision

- **Approved:** `Major #1`, `Major #2`, `Major #3`, `Minor #1`, `Minor #2`, `Minor #3`, `Minor #4`
- **Skipped / Deferred:** `None`
- **User Notes / Constraints:** Apply all 7 findings with `/efficient` to repo files `skills/skill-auditor/SKILL.md` and `skills/skill-auditor/references/report-and-prompts.md` only (never edit `~/.gemini/config/` directly; no `git` CLI or `.git/` reads; keep wording concise and unambiguous); update this report in place (`Patched — Pending Cold Re-Audit`, not `Closed — PASS`) and output a copy-paste cold re-audit prompt.

## 3. Fix Result

- **Applied:** `Major #1`, `Major #2`, `Major #3`, `Minor #1`, `Minor #2`, `Minor #3`, `Minor #4`
- **Skipped:** `None`
- **Remaining Open Findings:** `None` *(pending cold re-audit confirmation)*
- **Modified Files & Diff Summary:**
  - `skills/skill-auditor/SKILL.md` (`+3/-3` lines; 91 lines unchanged):
    - `L78`, `L89` (`Major #3`): Mirrored the post-Stages-1–4 load gate so Turn-1 audits with upfront report-save approval complete Stages 1–4 cold before loading `references/report-and-prompts.md` or listing folder filenames.
    - `L85`, `L89` (`Minor #3`): Scoped report-save read-only isolation to Turn-1 upfront saves and report-save-only turns unless paired with an explicit Turn-2 apply order; changed Guardrail #3 from `"drafted, heavily edited,"` to `"drafted, edited,"`.
  - `skills/skill-auditor/references/report-and-prompts.md` (`+12/-11` lines; 73 → 74 lines):
    - `L7` (`Minor #3`): Scoped report-save read-only wording to report-save-only turns and Turn-1 upfront saves unless paired with an explicit Turn-2 apply order.
    - `L13`, `L18` (`Minor #4`): Generalized folder-creation fallback text to the target folder (default `~/.skill-auditor-report/`), added base-filename (`.md`, `-01`, `undated-01`) + skipped-collision warning when listing is blocked, and required preferring session time + numeric timezone offset (forbidding unapproved shell clock calls and ambiguous `CST`/`IST` timezone guesses).
    - `L20–L21`, `L47–L48` (`Major #2`): Switched collision numbering to `max(existing <NN>, 1) + 1` across `<prefix>_<YYYYMMDD>T<HHMM>Z*.md` (treating bare `Z.md` as `1`) and `max(existing <NN>, 0) + 1` for `-<NN>` / `undated-<NN>` to prevent gap-backfilling; specified locale-independent parsed UTC timestamp + numeric `_<NN>` ranking (`bare Z` = `01` < `_02` < `_03`) to avoid `en_US.UTF-8` `ls` inversion.
    - `L28`, `L46` (`Minor #1`): Specified lowercase hyphenated `<repo-slug>` / `<dir-slug>` and pooled both `ecosystem-<repo-slug>_*` and `ecosystem-<sorted-slugs>_*` matches for 2–3-skill full-set lookup.
    - `L49` (`Minor #2`): Expanded full/general lookup step-back so a newer unresolved `Targeted` report does not silently mask an earlier unresolved full-mode report (reading and surfacing both).
    - `L47–L50` (`Major #1`): Replaced `"clearer Status progression"` with parsed timestamp/date + numeric suffix ordering (never OS mtime) and explicit user disambiguation (`Report ID`, `Date`, `Mode`, `Status`) for cross-format same-day pairs, cross-machine same-day legacy reports, and valid-`Target` `undated-*` reports alongside dated reports.
- **Post-Edit Verification:** Re-read both modified repo files (`skills/skill-auditor/SKILL.md` and `skills/skill-auditor/references/report-and-prompts.md`) and listed `skills/skill-auditor/references/` (`single-skill.md`, `ecosystem.md`, `report-and-prompts.md`). Verified valid YAML frontmatter, intact relative links, untouched unapproved sections, no new bloat (`+1` net line across both files), zero edits to `~/.gemini/config/`, and zero `git` CLI or `.git/` reads.
- **Follow-Up:** Run the cold re-audit prompt below in a fresh chat session to confirm a clean `Scoped PASS` (no Ecosystem follow-up needed since YAML triggers/`description`, negative boundaries, handoffs, co-active defaults, and shared-rule contracts were untouched):

```text
/skill-auditor Run a cold, read-only Targeted re-audit on skills/skill-auditor/ focusing on Optional Report Log, Prior-Report Lookup, and Guardrails #1/#3 in skills/skill-auditor/SKILL.md and skills/skill-auditor/references/report-and-prompts.md (load references/single-skill.md; load skills/efficient/SKILL.md and rules/git-skill-policy.md read-only; do not read ~/.skill-auditor-report/). Verify: (1) Turn-1 upfront report-save defers loading references/report-and-prompts.md and listing filenames until after Stages 1–4, (2) report-save isolation permits paired Turn-2 apply+save while Guardrail #3 covers any edited skill, (3) session-time + numeric-offset preference, blocked-listing base-filename/skipped-collision warning, and generalized target-folder fallback, (4) max+1 non-backfilling collision numbering and locale-independent UTC + numeric _<NN> lookup (en_US.UTF-8), (5) parsed timestamp/date/numeric ordering with explicit user disambiguation for cross-format same-day, cross-machine legacy, and undated-* ties (no Status-progression guessing), and (6) lowercase hyphenated repo/dir slugs, pooled 2–3-skill full-set lookup, and unresolved Targeted reports not masking earlier unresolved full-mode reports. Confirm whether this reaches a clean Scoped PASS.
```
