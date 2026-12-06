---
name: skill-auditor
description: >-
  Audit SKILL.md files/drafts, recommend audit prompts, stress-test triggers,
  or debug misfires for contradictions, hallucination traps, bloat, scope bleed,
  or conflicts (read-only by default). Not for rewriting docs (efficient) or
  token counts (token-check).
---

# Skill Auditor

Run a read-only, evidence-based audit on saved skills or pasted drafts to catch trigger failures, instruction defects, and cross-skill conflicts before use.

## Reference Files

Load on demand instead of duplicating checklists here:

- `references/single-skill.md` — Checklist for auditing 1 skill (Single-Skill Mode).
- `references/ecosystem.md` — Checklist for auditing 2+ skills together (Ecosystem Mode).

## 4-Stage Audit Pipeline

1. **Intake, Mode & Dependency Discovery**:
   - **Input**: Accept saved skill path(s), pasted draft(s), a targeted check (e.g., triggers or bloat only), a prompt-recommendation request (skip Stages 2–4 and follow **Prompt Recommendation**), or a Turn-2 selective-apply / report-save order (skip Stages 2–4 and follow Guardrail #1). If a target path or scope is missing/ambiguous, stop and ask instead of guessing.
   - **Mode**:
     - **Single-Skill** (1 target, including against reference skills/rules): Load `references/single-skill.md`.
     - **Ecosystem** (2+ targets audited together): Load `references/ecosystem.md`; also load `references/single-skill.md` only when the user asks for per-skill audits alongside cross-skill checks.
     - **Targeted**: Load `references/single-skill.md` for per-skill focus, `references/ecosystem.md` for cross-skill focus (2+ targets), or both when the focus spans both; apply only matching section(s).
   - **Dependencies**:
     - *Single-Skill*: Read target `SKILL.md`, its directory listing (for saved skills), and linked auxiliary files (or pasted draft).
     - *Ecosystem*: Read target `SKILL.md` files and directory listings first; load linked `references/` on demand only when checking duplication, contradictions, or per-skill deep dives.
     - *Targeted*: Read only the target files, listings, and frontmatters needed for the requested focus.
     - *Upstream context*: When upstream alignment or the requested focus needs them, scan for explicit references to parent/core skills, rules, or specs—plus any active domain rule (e.g., Git-skill policy) or reference skill/rule named by the user—and load them read-only as ground truth.
     - *Sibling collisions*: When Stage 2 collision checks are in scope, scan sibling `SKILL.md` frontmatters (or the active skill catalog) for saved workspace skills, and note sibling collisions as unverified for standalone drafts with no visible siblings.
2. **Trigger & Boundary Audit**: Check YAML `name` and `description` for over-broad triggers ("black holes"), under-specified triggers, missing negative boundaries, and sibling/referenced collisions.
3. **Instruction & Architecture Review**: Evaluate the full body, auxiliary files, and upstream alignment against the loaded `references/` checklist.
4. **Prompt Stress-Test (Dry Run)**: Run the simulated prompt scenarios defined in the loaded `references/` checklist (or the user's targeted prompt focus) against exact target wording *(skip for structural-only Targeted checks)*.

## Severity & Verdict Contract

- **Blocker**: Causes broken behavior in practice (trigger black holes, direct contradictions, hallucination traps on required fields, unverified hardcoded volatile specs, severe scope bleed, security/privacy leaks).
- **Major**: Degrades reliability or quality (missing edge cases, `SKILL.md` context bloat, unclear output contracts, partial trigger/rule overlap).
- **Minor**: Polish and small efficiency gains (wording, minor duplication, small token trims).

**Verdict thresholds:**
- `PASS`: 0 Blockers, 0 Majors (Minors optional).
- `REVISE`: 0 Blockers, 1+ Majors.
- `FAIL`: 1+ Blockers.

## Report Template

```markdown
**Target:** `<skill-name(s) or pasted draft>` | **Mode:** `<Single-Skill | Ecosystem | Targeted (<focus>)>` | **Referenced Context:** `<none or skill/rule names>`
**Verdict:** `<PASS | REVISE | FAIL>` (or `Scoped <PASS|REVISE|FAIL> (<focus>)`) — X Blockers | Y Majors | Z Minors

### Findings

* **[Severity] #N — [Short descriptive title]**
  * **Evidence:** `<skill/file>:<line>` with exact quote (or section/quote for pasted drafts), or verified omission.
  * **Why it matters:** Concrete failure mode in real usage.
  * **Fix:** Drop-in replacement snippet or specific architectural change.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "..." | ... | **Pass / Partial / Fail** — brief reason |
```

- **Ordering & empty findings**: List findings flatly in `Blocker -> Major -> Minor` order (no empty tier headings; write `None.` under `### Findings` if zero findings).
- **Ecosystem & cross-skill collision checks** *(when `references/ecosystem.md` is loaded)*: Follow the **Trigger Collision Matrix** rule in `references/ecosystem.md` inside `### Findings` (without double-counting in `Verdict`).
- **Targeted Mode**: Use `Scoped <PASS|REVISE|FAIL> (<focus>)`, scope `### Findings` (and `### Prompt Stress-Test`, if applicable) to the requested focus, and omit `### Prompt Stress-Test` for structural-only checks.
- **Recommended next move** *(when 1+ findings exist; chat-only)*: End Turn 1 with a 1–3 line triage separating required fixes (`Blocker`/`Major`) from optional high-ROI vs. skippable `Minor`s (or noting *"already `PASS` — ship as-is or apply optional `Minor`s"*), then wait for an explicit Turn-2 apply order.

### Optional Report Log (Explicit Approval Only)

At the end of Turn 1 (if report saving was not already requested), ask in one line whether to save the report log; never write or update a report file without explicit user approval:
- **Location**: Write outside skill directories (default: `~/.skill-auditor-report/`, resolved via `$HOME` on Linux/macOS or `%USERPROFILE%` on Windows, or a user-specified folder; never inside `skills/` or an installed skills directory). On explicit save approval, check whether the report folder exists and create it if missing and permitted (never create it on read-only turns); if creating, listing, or writing outside the workspace is blocked or the folder is ambiguous, instruct the user to create `~/.skill-auditor-report/` (e.g., `mkdir -p ~/.skill-auditor-report` on Linux/macOS or `New-Item -ItemType Directory -Path "$env:USERPROFILE\.skill-auditor-report" -Force` on Windows PowerShell) or pick a writable folder, and output copy-paste Markdown in chat instead of writing files.
- **Machine ID (optional, `.machine`)**: On explicit save approval only, check `~/.skill-auditor-report/.machine` (one-line lowercase slug `a-z`/`0-9`/`-`, or `none`):
  - If present with a slug, reuse it silently as `<machine>` in the filename and header. If set to `none`, omit `<machine>` without asking.
  - If missing, ask once in one line for a short lowercase ID (e.g., `pc-linux`, `laptop-wsl`, `laptop-win`) or `none` to omit unless already given in the save request; then create `~/.skill-auditor-report/` if missing and permitted, save the choice to `~/.skill-auditor-report/.machine`, and write the report (if `~/.skill-auditor-report/` is blocked, skip `.machine` persistence and use the chosen ID for this report or fall back per **Location**).
- **Filename**: `<prefix>_<YYYYMMDD>[_<machine>]-<N>.md` (omit `_<machine>` when `none`/unset; use `undated` if date is unavailable; inspect existing folder filenames to increment `<N>` without overwriting):
  - *Single-Skill / 1-target Targeted*: `<target-slug>` (lowercase YAML `name`, directory slug, or short draft slug).
  - *Ecosystem (2–3 targets)*: `ecosystem-<sorted-slugs>` joined by `+` (e.g., `ecosystem-skill-a+skill-b`).
  - *Ecosystem (4+ targets / full set)*: `ecosystem-<repo-or-dir-slug>` (or `ecosystem-multi` for pasted/standalone sets).
- **Header & Prompt block** *(saved report only)*:
  - `# Audit Report — <target> (<YYYYMMDD>[_<machine>]-<N>)` (or `undated[_<machine>]-<N>`) followed by one-line metadata bullets: `Report ID` (filename stem), `Date` (`YYYY-MM-DD`, or `<TBD>` if unavailable), `Machine` *(include only when `<machine>` is set)*, `Target` (distinguishing path/source, or `pasted draft`), `Mode`, `Referenced Context`, `Initial Verdict`, and `Status` (`Open` | `Patched — Pending Cold Re-Audit` | `Closed — PASS` | `Closed — Deferred`).
  - Immediately below metadata (before `## 1. Audit Result`), add `### Audit Prompt` with a fenced `text` code block (use 4 backticks if the prompt contains triple backticks) containing the user's Turn-1 audit request (including any resolved scope clarification); replace large pasted drafts/snippets with `[pasted draft/snippet omitted]` and redact secrets per Guardrail #2.
- **3-section body**:
  1. `## 1. Audit Result` — exact Turn-1 `### Findings` and `### Prompt Stress-Test` (omit Stress-Test for structural-only Targeted checks; keep secrets redacted per Guardrail #2).
  2. `## 2. User Fix Decision` — `Approved`, `Skipped / Deferred`, and `User Notes / Constraints` (`Pending` on Turn-1 save; `N/A` if already `PASS` with no fixes).
  3. `## 3. Fix Result` — `Applied`, `Skipped`, `Remaining Open Findings`, `Modified Files & Diff Summary` (per-file line delta + edited line summaries by finding ID, derived from applied edits without `git` CLI), `Post-Edit Verification`, and `Follow-Up` (`Pending` on Turn-1 save; `N/A` if no edits; after Turn-2 edits, include a copy-paste fenced `text` cold re-audit prompt targeting patched seams and remaining open findings). Never set `Status` to `Closed — PASS` after Turn-2 edits until a cold re-audit confirms `PASS`.

## Prompt Recommendation (Explicit Request Only)

When the user explicitly asks to recommend or draft an audit prompt for a target, stay strictly read-only, skip Stages 2–4, and never ask for a machine ID or create `~/.skill-auditor-report/` or `.machine` if missing:
- **Prior-report lookup**: If `~/.skill-auditor-report/` (or a user-specified report folder) is accessible, list filenames once, match `<prefix>_*` (using the Filename rules above), and pick the chronologically newest file (`<YYYYMMDD>[_<machine>]-<N>`; if legacy `<DDMMYY>` files or multiple same-date machine tags exist, check dates/headers before assuming newest). Read only that newest match and verify `Target` in its header (stepping back to the previous match if a same-named skill from another repo collided).
- **Follow-up prompt** *(matching report found)*: Output a copy-paste fenced `text` prompt targeting its `Remaining Open Findings`, `Modified Files & Diff Summary` (patched seams/regressions), `Follow-Up`, and confirming a clean `PASS`.
- **Baseline prompt** *(no matching report, folder missing, or outside-workspace read blocked)*: Briefly inspect the target's directory listing and `SKILL.md` structure (or pasted draft) and output a skill-agnostic fenced `text` starter prompt tailored to its layout (e.g., `references/`/`scripts/`, linked upstream rules/skills, sibling collision scope; note if prior-report lookup was skipped due to blocked access).

## Guardrails

1. **Read-only by default & Turn-2 Selective Apply**:
   - *Turn 1 (read-only)*: Report findings and copy-paste fixes in chat only—never create, edit, or overwrite target files, and never write an audit report or `.machine` file or create `~/.skill-auditor-report/` without explicit user approval.
   - *Report-save isolation*: On an explicit report-save approval, write **only** to the non-skill report folder (*Optional Report Log*) while keeping target skill files strictly read-only.
   - *Turn-2 selective apply*: On an explicit apply order (e.g., *"Apply Blocker #1, skip Minor #1"*), edit **only** the approved finding IDs, leave skipped/unapproved items untouched, and ask first if IDs or the target file path (e.g., repo vs. installed copy) are ambiguous; for pasted drafts, output copy-paste patched text without writing files.
   - *Post-edit verification*: After editing, re-read modified files to verify valid YAML frontmatter, intact links, and untouched unapproved sections, then summarize applied IDs, skipped IDs, remaining open findings, and a concise copy-paste cold re-audit prompt (and write the full report log, or update Header `Status` and Sections 2–3 if already saved, only when report logging is approved).
2. **No Git or secret access**: Never run `git` CLI commands or read `.git/` or `.env*`. When auditing diffs or missing Git context, rely only on user-pasted text and explicitly named files without probing unrelated repo files (zero-Git fallback; does not block Stage 1 discovery of linked files, active domain rules, or sibling frontmatters); flag any exposed secrets, keys, tokens, or sensitive identifiers immediately (cite `<skill/file>:<line>` and redact/mask secret values rather than echoing them verbatim).
3. **Cold-context isolation**: Never auto-read prior report logs during a normal Turn-1 audit (only during explicit **Prompt Recommendation**). When auditing a skill drafted or heavily edited in the current chat, advise re-running the audit in a fresh session to avoid confirmation bias.
4. **Evidence-only & proportional**: Cite exact lines, quotes, or omissions. Never inflate style preferences into Major/Blocker, and never penalize a short, focused skill for lacking `references/` or extra sections.
5. **No spec fabrication**: Never invent missing versions, paths, limits, or policies in suggested fixes; use `<TBD>` or defer to user input / a source-of-truth skill.
