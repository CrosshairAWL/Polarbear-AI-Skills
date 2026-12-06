# Audit Report — skill-auditor (20261206_fedorapc-1)

- **Report ID:** `skill-auditor_20261206_fedorapc-1`
- **Date:** `2026-12-06`
- **Machine:** `fedorapc`
- **Target:** `/home/polarbear/gitdir/polarbear/Polarbear-AI-Skills/skills/skill-auditor/` (`SKILL.md`, `references/single-skill.md`, `references/ecosystem.md`)
- **Mode:** `Single-Skill`
- **Referenced Context:** `skills/efficient/SKILL.md`, `rules/git-skill-policy.md`, sibling frontmatters (`skills/*/SKILL.md`)
- **Initial Verdict:** `REVISE` — 0 Blockers | 2 Majors | 3 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only Single-Skill audit on skills/skill-auditor/ (read SKILL.md, references/single-skill.md, and references/ecosystem.md in full; do not read ~/.skill-auditor-report/ or docs/skill-auditor.md).

Pay extra attention to:
- Trigger & boundary safety after adding "recommend audit prompts" to description (verify no misfires on generic prompt-writing requests and clean separation from sibling skills).
- Cross-file consistency and edge cases across Stage 1 routing, Optional Report Log (~/.skill-auditor-report/ resolution, folder existence check/auto-create & sandbox fallback, optional .machine first-save prompt / "none" opt-out, <prefix>_<YYYYMMDD>[_<machine>]-<N>.md naming, optional Machine header, fenced ### Audit Prompt redaction/omission), Prompt Recommendation (prior-report lookup, legacy <DDMMYY> & same-date multi-machine handling, baseline fallback), and Guardrails #1–#3.
- Cold-context & read-only isolation (confirm prior reports are never auto-read during normal Turn-1 audits, and ~/.skill-auditor-report/ or .machine is never created or prompted for without explicit save approval).
- Whether it achieves a clean PASS without structural bloat or over-engineering.
```

## 1. Audit Result

### Findings

* **Major #1 — Entrypoint context bloat: optional report-logging and prompt-recommendation specs take 40.8% of `SKILL.md`**
  * **Evidence:** `skills/skill-auditor/SKILL.md:75-100` (`### Optional Report Log` at L75–L93 = 566 words / 4,133 chars [30.3%]; `## Prompt Recommendation` at L94–L100 = 194 words / 1,443 chars [10.6%]; combined = 760 words / 5,576 chars = 40.8% of `SKILL.md`'s 1,866 words / 13,696 chars). By comparison, `references/single-skill.md` is 749 words / 5,370 chars and `references/ecosystem.md` is 633 words / 4,399 chars. Keeping line count at 111 also forces multi-branch rules into 375–790-char single-line bullets (e.g., L78 is 790 chars / 104 words; L92 is 527 chars; L97 is 517 chars). Fails `references/single-skill.md:20` (*Lean entrypoint*, `Major`) and `skills/efficient/SKILL.md:16-18` (Rules 2 & 4).
  * **Why it matters:** Every normal read-only Turn-1 audit (the default path) pays ~40% unnecessary context weight for `.machine` creation logic, PowerShell/POSIX `mkdir` fallbacks, 3-tier saved-report schemas, and prior-report lookup rules that are never executed on Turn 1—while dense 500–790-char bullets degrade scannability and branch adherence.
  * **Fix:** Extract `Optional Report Log` and `Prompt Recommendation` into one cohesive on-demand file (`references/report-and-prompts.md`, linked under `## Reference Files`), formatted with scannable short bullets. Keep only the lightweight routing hooks and hard safety boundaries in `SKILL.md`:
    ```markdown
    - `references/report-and-prompts.md` — On-demand spec for explicit report saving (`Optional Report Log`) and explicit `Prompt Recommendation`.
    ```
    In Stage 1 Input (L24), route prompt-recommendation and explicit report-save orders to load `references/report-and-prompts.md`; at the end of Turn 1 (L75–L77), keep a 1–2 line hook to ask whether to save and load `references/report-and-prompts.md` only on explicit save approval; keep Guardrails #1 and #3 in `SKILL.md` so Turn-1 read-only and cold-context isolation stay always-on.

* **Major #2 — `Prompt Recommendation` follow-up branch mishandles `Closed — PASS`, `Open`, and `Closed — Deferred` prior reports**
  * **Evidence:** `skills/skill-auditor/SKILL.md:98-99` defines only:
    > **Follow-up prompt** *(matching report found)*: Output a copy-paste fenced `text` prompt targeting its `Remaining Open Findings`, `Modified Files & Diff Summary` (patched seams/regressions), `Follow-Up`, and confirming a clean `PASS`.
    > **Baseline prompt** *(no matching report, folder missing, or outside-workspace read blocked)*: Briefly inspect the target's directory listing and `SKILL.md` structure (or pasted draft)...
    Cross-referenced with `skills/skill-auditor/SKILL.md:87-92`, three of the four valid `Status` values do not populate Section 3: `Open` (Turn-1 save: Sections 2–3 are `Pending`), `Closed — Deferred` (Section 3 is `N/A`), and `Closed — PASS` (Sections 2–3 are `N/A` with zero open findings).
  * **Why it matters:** When a skill passed an earlier audit (`Closed — PASS`) and is edited later, **Prompt Recommendation** matches the old `Closed — PASS` report, enters **Follow-up prompt** where all three cited Section 3 fields are `N/A`, and never inspects the current `SKILL.md`/directory for new files or changes. Likewise, for `Open` (Turn-1 save followed by manual edits) or `Closed — Deferred` reports, targeting only Section 3 misses the actual findings in `## 1. Audit Result` and `## 2. User Fix Decision`.
  * **Fix:** Replace L98–L99 branching criteria with status-aware handling:
    ```markdown
    - **Follow-up prompt** *(matching report has open/deferred items or pending re-audit)*:
      - `Patched — Pending Cold Re-Audit`: Target `Remaining Open Findings`, `Modified Files & Diff Summary` (patched seams/regressions), `Follow-Up`, and confirming a clean `PASS`.
      - `Open` or `Closed — Deferred` *(Section 3 is `Pending`/`N/A`)*: Draw open/deferred items from `## 1. Audit Result` (`### Findings`) and `## 2. User Fix Decision` (`Skipped / Deferred`) to draft a verification prompt.
    - **Baseline prompt** *(no matching report, newest match is already `Closed — PASS` with no open findings, folder missing, or outside-workspace read blocked)*: Briefly inspect the target's directory listing and `SKILL.md` structure (or pasted draft) and output a skill-agnostic fenced `text` starter/regression prompt tailored to its current layout (noting a prior `Closed — PASS` report or skipped lookup due to blocked access when applicable).
    ```

* **Minor #1 — `Prompt Recommendation` same-date multi-machine tie-breaker relies on day-only `Date` headers and omits `undated` sort guard**
  * **Evidence:** `skills/skill-auditor/SKILL.md:97` (`pick the chronologically newest file (<YYYYMMDD>[_<machine>]-<N>; if legacy <DDMMYY> files or multiple same-date machine tags exist, check dates/headers before assuming newest). Read only that newest match...`) vs. `skills/skill-auditor/SKILL.md:82` (`undated`) and `skills/skill-auditor/SKILL.md:87` (`Date` is day-only `YYYY-MM-DD`, no timestamp).
  * **Why it matters:** Two same-date reports from different machines (e.g., `foo_20261206_laptop-win-1.md` and `foo_20261206_pc-linux-1.md`) have identical `Date: 2026-12-06` headers; checking headers cannot break a chronological tie when `Status` does not clearly order them. Also, `undated` sorts lexicographically after numeric `YYYYMMDD` (`u > 2`), and *"Read only that newest match"* slightly conflicts with inspecting multiple candidate headers to resolve a tie.
  * **Fix:** Guard `undated` alongside `legacy <DDMMYY>`, state *"inspect headers only for tied/legacy candidates, then read only the confirmed newest match in full"*, and add a concrete fallback when same-date machine-tagged reports remain tied (prefer clearer `Status` progression or file mtime if available; otherwise ask the user which report to use).

* **Minor #2 — `.machine` lookup lacks explicit blocked-read and empty/invalid-file branches**
  * **Evidence:** `skills/skill-auditor/SKILL.md:78-81` checks `~/.skill-auditor-report/.machine` with branches only for `If present with a slug`, `If set to none`, and `If missing`—mentioning `(if ~/.skill-auditor-report/ is blocked, skip .machine persistence...)` only after asking the user for a machine ID.
  * **Why it matters:** In a sandbox where `~/.skill-auditor-report/` is blocked (access denied, not confirmed missing), an agent checking `.machine` before verifying default **Location** accessibility can waste a turn prompting for a machine ID (even if `.machine` exists outside the sandbox) before falling back to copy-paste Markdown. Similarly, an empty or malformed `.machine` file falls between the listed branches.
  * **Fix:** State explicitly: (1) check target folder accessibility (**Location**) first—if saving to the blocked default folder, fall back immediately per **Location** without prompting for `.machine`; (2) treat empty/malformed `.machine` contents as missing; (3) if saving to a writable custom folder while `~/.skill-auditor-report/` is blocked, ask once (unless given) and use the ID for that report without persisting `.machine`.

* **Minor #3 — `Filename` prefix rules omit multi-target `Targeted` mode and `<N>` starting index**
  * **Evidence:** `skills/skill-auditor/SKILL.md:28` supports multi-target `Targeted` checks (`for cross-skill focus (2+ targets)`), whereas `skills/skill-auditor/SKILL.md:82-85` defines filename prefixes for `Single-Skill / 1-target Targeted`, `Ecosystem (2–3 targets)`, and `Ecosystem (4+ targets / full set)` and says `increment <N>` without specifying `starting at 1`.
  * **Why it matters:** A saved report for a 2+ target `Targeted` check has no explicit prefix mapping, risking mismatch between report saving and `<prefix>_*` lookup in `Prompt Recommendation`.
  * **Fix:** Change L82 to `increment <N> starting at 1 without overwriting` and L84–L85 to `Ecosystem / 2–3-target Targeted` and `Ecosystem / 4+-target Targeted`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Audit `skills/git-assist/SKILL.md` for trigger issues, Git-policy compliance, and edge cases."* | Runs Single-Skill mode with `references/single-skill.md`, `rules/git-skill-policy.md`, and sibling frontmatters; stays read-only; never reads `~/.skill-auditor-report/` or asks for `.machine`; ends with 1-line save question. | **Pass** — Stage 1 routes cleanly, Guardrails #1–#3 enforce read-only/cold isolation and zero-Git checks, and Section 7 applies `rules/git-skill-policy.md`. |
| *"Recommend an audit prompt for `skills/token-check/` after my recent edits."* *(prior report exists with `Status: Closed — PASS`)* | Enters `Prompt Recommendation` (read-only, skips Stages 2–4, never creates `.machine`), detects `Closed — PASS` has no open findings, inspects current `skills/token-check/` layout, and outputs a fresh regression prompt. | **Partial** — Read-only and `.machine` isolation hold, but `SKILL.md:98-99` routes any matching report into **Follow-up prompt** (Section 3 is `N/A`) instead of inspecting current files via **Baseline prompt** (*Major #2*). |
| *"Recommend a prompt to review my Python API for security bugs, and rewrite `README.md` for conciseness."* | Does **not** trigger `skill-auditor` (generic code-review prompt + doc rewrite routes to `efficient`). | **Pass** — `name: skill-auditor`, description anchoring (`Audit SKILL.md files/drafts, recommend audit prompts, stress-test triggers, or debug misfires...`, 257 chars), and negative boundary (`Not for rewriting docs (efficient)`) prevent misfires. |
| *"Audit this pasted `SKILL.md` draft for an internal Kubernetes runbook skill (standalone draft) and save the report."* *(sandbox blocks `~/.skill-auditor-report/`)* | Runs Single-Skill audit with zero repo/domain bleed, marks sibling collisions unverified, omits/redacts draft in `### Audit Prompt`, keeps targets read-only, and falls back to copy-paste Markdown. | **Partial** — Scope isolation, sibling-unverified fallback, and redaction hold, but `SKILL.md:79-81` lacks a blocked-read `.machine` branch and may prompt for a machine ID before falling back per **Location** (*Minor #2*). |

## 2. User Fix Decision

- **Approved:** `Major #1`, `Major #2`, `Minor #1`, `Minor #2`, `Minor #3`
- **Skipped / Deferred:** `None`
- **User Notes / Constraints:** Edit workspace repo `skills/skill-auditor/` only (do not edit `~/.gemini/config/`, `references/single-skill.md`, `references/ecosystem.md`, or `docs/skill-auditor.md`); leave YAML frontmatter/description untouched; extract `Optional Report Log` and `Prompt Recommendation` into one on-demand `references/report-and-prompts.md` file with scannable bullets (brief top TOC only if >100 lines); update this saved report log and provide a cold re-audit prompt.

## 3. Fix Result

- **Applied:** `Major #1`, `Major #2`, `Minor #1`, `Minor #2`, `Minor #3`
- **Skipped:** `None`
- **Remaining Open Findings:** `None` *(pending cold re-audit confirmation)*
- **Modified Files & Diff Summary:**
  - `skills/skill-auditor/SKILL.md` (`-20 lines` net: 111 -> 91 lines; `+10/-30` lines; 1,866 -> 1,230 words, -34.1%):
    - `Major #1` (L16–L20): Added `references/report-and-prompts.md` under `## Reference Files`.
    - `Major #1` (L25): Updated Stage 1 Input routing to short-circuit Stages 2–4 and load `references/report-and-prompts.md` only on explicit prompt-recommendation or approved report-saving/updating orders.
    - `Major #1` (L76–L79): Replaced inline `Optional Report Log` and `Prompt Recommendation` specs with concise 2-bullet on-demand hooks preserving Turn-1 read-only and `.machine` isolation.
    - `Major #1` (L85, L87, L89): Linked Guardrails #1 and #3 to `references/report-and-prompts.md` while keeping all safety guarantees always-on in `SKILL.md`.
  - `skills/skill-auditor/references/report-and-prompts.md` (`+62 lines`, new file; 974 words / 7,178 bytes):
    - `Major #1` (L1–L62): Extracted `Optional Report Log` and `Prompt Recommendation` into scannable sub-sections under 100 lines (no TOC needed).
    - `Minor #2` (L9–L24): Checked target folder accessibility before `.machine` (falling back immediately without prompting if blocked), handled empty/malformed `.machine` as missing, and skipped `.machine` persistence when saving to a writable custom folder while `~/.skill-auditor-report/` is blocked.
    - `Minor #3` (L26–L32): Added `<N>` starting at `1` and explicit `Ecosystem / 2–3-target Targeted` and `Ecosystem / 4+-target Targeted` prefix rules.
    - `Minor #1` (L48–L53): Guarded `undated` alongside `legacy <DDMMYY>`, narrowed header inspection to legacy/tied candidates before reading only the confirmed newest match in full, and added a tie-breaker (`Status` progression -> file mtime -> ask user) for same-date multi-machine matches.
    - `Major #2` (L55–L62): Added status-aware `Prompt Recommendation` routing across all 4 report states (`Patched — Pending Cold Re-Audit` -> Section 3; `Open` / `Closed — Deferred` -> Sections 1–2; `Closed — PASS` -> Baseline prompt inspecting current directory/layout).
- **Post-Edit Verification:** Re-read `skills/skill-auditor/SKILL.md` (91 lines) and `skills/skill-auditor/references/report-and-prompts.md` (62 lines) in full; verified valid, untouched YAML frontmatter (`name: skill-auditor`, 257-char `description`), intact links for all 3 `references/*.md` files with zero orphans, and confirmed `references/single-skill.md`, `references/ecosystem.md`, `~/.gemini/config/`, and `docs/skill-auditor.md` remain untouched.
- **Follow-Up:** Run a cold re-audit in a fresh session (note: sync repo to `~/.gemini/config/` and update `docs/skill-auditor.md` only if desired after confirming `PASS`):

```text
/skill-auditor Run a cold, read-only Single-Skill audit on skills/skill-auditor/ (read SKILL.md, references/single-skill.md, references/ecosystem.md, and references/report-and-prompts.md in full; do not read ~/.skill-auditor-report/ or docs/skill-auditor.md).

Pay extra attention to:
- Entrypoint leanness & progressive disclosure after extracting Optional Report Log and Prompt Recommendation to references/report-and-prompts.md (verify clean on-demand hooks in SKILL.md, zero duplication, valid links, and no Turn-1 context bloat).
- Status-aware Prompt Recommendation routing across Patched — Pending Cold Re-Audit, Open, Closed — Deferred, and Closed — PASS prior reports, plus same-date multi-machine tie-breaking and legacy <DDMMYY> / undated sort guards.
- Location-first accessibility & sandbox fallback before .machine lookup, empty/malformed .machine handling, custom writable folder behavior, and multi-target Targeted filename prefixes (<N> starting at 1).
- Cold-context & read-only isolation across SKILL.md Guardrails #1–#3 and references/report-and-prompts.md, confirming a clean PASS with zero regressions.
```
