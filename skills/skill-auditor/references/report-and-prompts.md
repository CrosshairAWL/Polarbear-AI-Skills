# Report Logging & Prompt Recommendation

On-demand rules loaded **only** on explicit report-save approval or an explicit prompt/mode-recommendation request. Never load this file before completing Stages 1–4 of a Turn-1 audit (even when report saving is approved upfront), and never read prior report contents outside explicit **Prompt Recommendation** (for new report saves, list folder filenames only to compute `<N>`).

## Optional Report Log (Explicit Approval Only)

Never write or update a report file without explicit user approval; keep target skill files strictly read-only during report-save turns.

### 1. Location & Sandbox Fallback

- **Destination**: Write outside skill directories—default `~/.skill-auditor-report/` (resolved via `$HOME` on Linux/macOS or `%USERPROFILE%` on Windows) or a user-specified writable folder; never inside `skills/` or an installed skills directory.
- **Check accessibility first**: On explicit save approval, check target folder accessibility before `.machine`:
  - If creating, listing, or writing to the target folder is blocked (or the folder is ambiguous), fall back immediately without prompting for `.machine`: instruct the user to create `~/.skill-auditor-report/` (e.g., `mkdir -p ~/.skill-auditor-report` on Linux/macOS or `New-Item -ItemType Directory -Path "$env:USERPROFILE\.skill-auditor-report" -Force` on Windows PowerShell) or pick a writable folder, and output copy-paste Markdown in chat instead of writing files.
  - Otherwise, create the target folder if missing and permitted (never create it on read-only turns).

### 2. Machine ID (Optional, `.machine`)

On explicit save approval only (after confirming the target folder is writable), check `~/.skill-auditor-report/.machine` (one-line lowercase slug `a-z`/`0-9`/`-`, or `none`):

- **Present with valid slug**: Reuse silently as `<machine>` in the filename and header (unless overridden in the save request).
- **Set to `none`**: Omit `<machine>` without asking (unless overridden in the save request).
- **Missing, empty, or malformed** *(or `~/.skill-auditor-report/` is blocked while saving to a writable custom folder)*: Ask once in one line for a short lowercase ID (e.g., `pc-linux`, `laptop-wsl`, `laptop-win`) or `none` to omit, unless already given in the save request.
  - If `~/.skill-auditor-report/` is accessible/permitted, create it if missing, save the choice to `~/.skill-auditor-report/.machine`, and write the report.
  - If `~/.skill-auditor-report/` is blocked (custom writable folder case), skip `.machine` persistence and use the chosen ID for this report only.

### 3. Filename

Pattern: `<prefix>_<YYYYMMDD>[_<machine>]-<N>.md` (omit `_<machine>` when `none`/unset; use `undated` if date is unavailable; for new reports, inspect existing folder filenames and increment `<N>` starting at `1` without overwriting—for Turn-2 updates on a report already saved in the current session, update Header `Status` and Sections 2–3 in place):

- *Single-Skill / 1-target Targeted*: `<target-slug>` (lowercase YAML `name`, directory slug, or short draft slug).
- *2–3-target Ecosystem or Targeted (partial set)*: `ecosystem-<sorted-slugs>` joined by `+` (e.g., `ecosystem-skill-a+skill-b`).
- *4+-target Ecosystem or Targeted, or any full-set (2+ skills) audit*: `ecosystem-<repo-slug>` takes precedence over `ecosystem-<sorted-slugs>` (falling back to `<dir-slug>` outside a named repo, or `ecosystem-multi` for pasted/standalone sets).

### 4. Header, Prompt Block & 3-Section Body

- **Header**: `# Audit Report — <target> (<YYYYMMDD>[_<machine>]-<N>)` (or `undated[_<machine>]-<N>`) followed by one-line metadata bullets: `Report ID` (filename stem), `Date` (`YYYY-MM-DD`, or `<TBD>` if unavailable), `Machine` *(include only when `<machine>` is set)*, `Target` (distinguishing path/source, or `pasted draft`), `Mode`, `Referenced Context`, `Initial Verdict`, and `Status` (`Open` | `Patched — Pending Cold Re-Audit` | `Closed — PASS` | `Closed — Deferred`).
- **`### Audit Prompt`** *(immediately below metadata, before `## 1. Audit Result`)*: Fenced `text` code block (use 4 backticks if the prompt contains triple backticks) with the user's Turn-1 audit request (including any resolved scope clarification); replace large pasted drafts/snippets with `[pasted draft/snippet omitted]` and redact secrets per Guardrail #2.
- **3-section body**:
  1. `## 1. Audit Result` — exact Turn-1 `### Findings` and `### Prompt Stress-Test` (omit Stress-Test for structural-only Targeted checks; keep secrets redacted per Guardrail #2).
  2. `## 2. User Fix Decision` — `Approved`, `Skipped / Deferred`, and `User Notes / Constraints` (`Pending` on Turn-1 save; `N/A` if already `PASS` with no fixes).
  3. `## 3. Fix Result` — `Applied`, `Skipped`, `Remaining Open Findings`, `Modified Files & Diff Summary` (per-file line delta + edited line summaries by finding ID, derived from applied edits without `git` CLI), `Post-Edit Verification`, and `Follow-Up` (`Pending` on Turn-1 save; `N/A` if no edits; after Turn-2 edits, include a copy-paste fenced `text` cold re-audit prompt targeting patched seams and remaining open findings, plus a follow-up Ecosystem prompt or 1-line note if edits modified triggers/`description`, negative boundaries, handoffs, co-active defaults, or shared-rule handling affecting named siblings).
- **Status guard**: Never set `Status` to `Closed — PASS` after Turn-2 edits until a cold re-audit confirms `PASS`.

## Prompt Recommendation (Explicit Request Only)

When the user explicitly asks to recommend an audit mode/scope or draft an audit prompt for a target, stay strictly read-only, skip Stages 2–4, and never ask for a machine ID or create `~/.skill-auditor-report/` or `.machine` if missing.

### 1. Prior-Report Lookup

- If `~/.skill-auditor-report/` (or a user-specified report folder) is accessible, list filenames once and match `<prefix>_*` using the **Filename** rules above (for a 2–3-skill full set, match `ecosystem-<repo-slug>_*` first and fall back to `ecosystem-<sorted-slugs>_*` if none exists).
- Pick the chronologically newest match (`<YYYYMMDD>[_<machine>]-<N>`), guarding against non-lexicographic date tokens (`legacy <DDMMYY>` and `undated`) and multiple same-date machine tags:
  - Inspect headers first (for legacy/tied candidates and the newest match) to verify `Date`, `Status`, `Target`, and `Mode`—stepping back through earlier matches whenever `Target` belongs to another repo or a different skill subset under a shared `ecosystem-<repo-slug>` prefix, or when one or more `Targeted` `Closed — PASS` reports mask an earlier unresolved full-mode report during a full/general recommendation—then read only the confirmed match in full.
  - If same-date multi-machine reports remain tied (`Date` is day-only `YYYY-MM-DD`), resolve via clearer `Status` progression or file modification time if available; if still ambiguous, ask the user which report to target.

### 2. Mode & Scope Triage

Inspect the target's directory listing and `SKILL.md` (or pasted draft), plus sibling `SKILL.md` frontmatters (or active skill catalog), referenced upstream skills/rules, and any applicable active domain rule for saved workspace skills (never `.git/`, `.env*`, credential/key files, or unrelated repo files), to detect overlapping triggers, explicit cross-references, shared rules, or co-active wrappers. When a shared upstream rule is in scope, run a targeted read-only search across sibling `SKILL.md` files for that rule name/slug (without loading full sibling bodies) to catch body-level dependents—or note body-level rule dependents as unverified if only the active catalog is visible. For standalone drafts with no visible siblings, note sibling/Ecosystem scope as unverified.

Recommend the lightest sufficient mode (never hardcode repo-specific groups or auto-expand an explicit audit scope without stating why):

- **Targeted**: User requested one narrow check (e.g., triggers, bloat, or cross-skill collisions only).
- **Single-Skill**: 1 target with internal/body-only changes, a new or existing orthogonal skill with no sibling overlap, or a cold re-audit of a Single-Skill patch that did not alter triggers, boundaries, handoffs, co-active defaults, or shared rules.
- **Ecosystem (`<targets>` [+ named overlapping siblings/rules])**: 2+ targets given, or a 1-target edit (with no pending Single-Skill cold re-audit) limited to triggers/`description`, negative boundaries, handoffs, co-active precedence, or a shared upstream rule—when it touches named overlapping siblings.
- **2-step (`Single-Skill` → `Ecosystem` with named siblings)**: A brand-new skill with overlapping siblings, a 1-target edit affecting both body logic and cross-skill boundaries, or a Single-Skill `Patched — Pending Cold Re-Audit` whose patch altered triggers, boundaries, handoffs, co-active defaults, or shared rules affecting named siblings—audit (or cold re-audit) solo first for standalone defects/patched seams, then run Ecosystem with the named neighbors to verify symmetric boundaries and co-active precedence.
- **Unspecified change type** *(1 saved target with overlapping siblings)*: Default the primary prompt to **Single-Skill** (noting sibling collision scope), and add a 1-line callout naming the overlapping sibling(s)/rule(s) to bundle into an **Ecosystem** (or **2-step**) audit if newly added or if triggers, handoffs, or shared rules changed.

### 3. Follow-Up vs. Baseline Output

State the **Recommended Mode** (and any named sibling(s)/upstream rule(s) with a 1-line reason), then output matching copy-paste fenced `text` prompt(s); whenever a prior report was read in full (especially for `Patched — Pending Cold Re-Audit`), add a 1-line reminder to run the prompt(s) in a fresh chat session to preserve Guardrail #3 cold-context isolation:

- **Follow-up prompt** *(matching report has open/deferred items or pending re-audit)*:
  - `Patched — Pending Cold Re-Audit`: Output a fenced `text` prompt targeting `Remaining Open Findings`, `Modified Files & Diff Summary` (patched seams/regressions), `Follow-Up`, and confirming a clean `PASS`.
  - `Open` or `Closed — Deferred` *(Section 3 is `Pending`/`N/A`)*: Draw open/deferred items from `## 1. Audit Result` (`### Findings`) and `## 2. User Fix Decision` (`Skipped / Deferred`) to draft a verification prompt confirming fixes and a clean `PASS`.
  - For a 1-target follow-up when **2-step** applies (or `Modified Files & Diff Summary` / open findings / user context indicate trigger, boundary, handoff, co-active default, or shared-rule changes affecting named overlapping siblings), also output the paired Step 2 **Ecosystem** prompt with those named siblings.
- **Baseline prompt** *(no matching report, newest match is already `Closed — PASS`, folder missing, or outside-workspace read blocked)*:
  - Output a skill-agnostic fenced `text` starter/regression prompt tailored to the recommended mode, target layout (`references/`/`scripts/`), linked upstream rules/skills, and named sibling scope (outputting both Step 1 and Step 2 prompts when **2-step** is recommended).
  - Note briefly if a prior `Closed — PASS` report existed (mentioning unapplied optional `Minor`s only if relevant) or if prior-report lookup was skipped due to blocked access.
