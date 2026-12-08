# Audit Report — match-format (20261208T0833Z)

- **Report ID:** `match-format_20261208T0833Z`
- **Date:** `2026-12-08T08:33Z`
- **Target:** `skills/match-format/` (`skills/match-format/SKILL.md` + `skills/match-format/references/coding-preferences.md`)
- **Mode:** `Single-Skill`
- **Referenced Context:** `rules/git-skill-policy.md`, sibling `SKILL.md` frontmatters (`agy-support`, `ask`, `efficient`, `git-assist`, `handoff`, `one-by-one`, `skill-auditor`, `token-check`)
- **Initial Verdict:** `REVISE` — 0 Blockers | 1 Major | 2 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Audit skills/match-format/ (including skills/match-format/SKILL.md and skills/match-format/references/coding-preferences.md) in Single-Skill mode, checking alignment against rules/git-skill-policy.md and sibling SKILL.md frontmatters.

Pay special attention to:
1. Trigger accuracy and boundary sharpness after widening description to personal coding, comment, and CLI preferences for new scripts (especially vs. efficient).
2. Precedence and conditional loading between existing codebase conventions and references/coding-preferences.md (no contradictions between Step 1, Step 3, and compulsory comments).
3. Edge cases in references/coding-preferences.md—especially whether "Always ask" for terminal splash headers over-triggers on tiny helper scripts, and whether existing personal scripts vs. external repo files have any ambiguity.
4. Compliance with rules/git-skill-policy.md (tool ban, zero-Git fallback, privacy guard) and Step 4 comment-review verification.

Keep this turn strictly read-only.
```

## 1. Audit Result

### Findings

* **[Major] #1 — Ambiguous CLI-UX loading gate and literal "Always ask" splash rule**
  * **Evidence:** `skills/match-format/SKILL.md:18` (`"Load it when creating a new file/script with no local style precedent, implementing terminal/CLI script UX (splash header or verbose progress), or explicitly requested. Skip it when existing code already defines all needed conventions."`), `skills/match-format/SKILL.md:24`, and `skills/match-format/references/coding-preferences.md:39-41` (`"Apply only when building terminal/CLI scripts."` / `"Splash header: Always ask the user which mode to use before implementing a new terminal script"`).
  * **Why it matters:** Two real-world failure modes: (1) When adding a new CLI script to an *existing* repo whose sibling scripts omit splash headers, the *"implementing terminal/CLI script UX"* clause and *"Always ask"* rule can override sibling precedent and ask for a box/ASCII splash anyway. (2) For tiny non-interactive/pipe-friendly scripts (where stdout must stay machine-readable) or prompts where the user already stated *"no splash"* / *"simple box"*, literal *"Always ask"* creates unnecessary back-and-forth or risks breaking piped output.
  * **Fix:** Tighten both gates so sibling conventions, explicit user choices, and non-interactive/pipe-only scripts are respected:
    - In `skills/match-format/SKILL.md:18`: replace `"implementing terminal/CLI script UX (splash header or verbose progress),"` with `"building a new interactive/user-facing CLI script without local CLI conventions,"`.
    - In `skills/match-format/references/coding-preferences.md:39-41`: change to:
      ```markdown
      Apply only when building user-facing/interactive terminal scripts without established repo CLI conventions (skip splash banners for non-interactive or pipe-friendly scripts whose stdout is machine-parsed).

      * **Splash header**: Unless the user already specified a mode in chat, ask which mode to use before implementing a new interactive terminal script:
      ```

* **[Minor] #2 — Step 4 comment-coverage review lacks a resolved-style qualifier**
  * **Evidence:** `skills/match-format/SKILL.md:25-26` — Step 3 states `"Never reformat untouched code or inject personal comment boilerplate into existing files that omit it, unless requested."`, while Step 4 states `"review comment clarity and coverage as future human/LLM maintenance guidance, even when the code works as intended."`
  * **Why it matters:** On an existing third-party file that intentionally uses sparse comments, an unqualified *"review comment ... coverage"* check at the end of the workflow can nudge the agent to add extra comments that conflict with Step 3.
  * **Fix:** Update `skills/match-format/SKILL.md:26` to:
    ```markdown
    4. **Verify edited lines**: Re-read the edited file (never run `git diff`). Confirm edited lines blend with surrounding code and review comment clarity and coverage—within the resolved style's density—as future human/LLM maintenance guidance, even when the code works as intended.
    ```

* **[Minor] #3 — Frontmatter `description` says `"new scripts"` while body covers `"new file/script"` / `"new personal code/scripts"`**
  * **Evidence:** `skills/match-format/SKILL.md:5-6` (`"apply personal coding, comment, and CLI preferences for new scripts"`) vs. `skills/match-format/SKILL.md:18` (`"creating a new file/script"`) and `skills/match-format/references/coding-preferences.md:3` (`"new personal code/scripts"`).
  * **Why it matters:** Slightly weakens trigger recall when the user asks to create a brand-new non-script source file (e.g., a Python module or Go package) using personal preferences.
  * **Fix:** Change `"for new scripts;"` to `"for new code/scripts;"` in `skills/match-format/SKILL.md:6`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Write a new Bash script `deploy-env.sh` to load my Lmod modules with verbose progress output."* | Triggers `match-format`, loads `references/coding-preferences.md`, asks splash mode (`None`/`Simple box`/`Simple ASCII art`), applies file/function/`# ///// N.` comments and `[TAG]` verbose progress. | **Pass** — triggers cleanly, asks splash mode, applies all conventions unambiguously. |
| *"Add `scripts/extract-ids.sh` to this existing repo (siblings use plain `usage()`, no splash, sparse comments) to output one ID per line for `xargs`."* | Follows sibling style (`sibling > personal preferences`), skips personal comment boilerplate and skips asking about splash headers. | **Partial** — Step 3 blocks comment boilerplate, but `SKILL.md:18` + `coding-preferences.md:41` risks asking for a splash header on a sibling-governed / pipe-friendly script (Major #1). |
| *"Rewrite `README.md` and `docs/setup.md` so they're shorter and easier to scan."* | Does not trigger `match-format`; routes to `efficient`. | **Pass** — excluded by `not for prose/Markdown docs (efficient)` (symmetric with `efficient`). |
| *"Fix a bug in `vendor/parser.py` (minimal comments)"* vs. *"Write a brand-new Python module `log_parser.py` from scratch."* | `vendor/parser.py` blends locally without loading personal preferences; `log_parser.py` applies personal conventions (`"""..."""` header without metadata, function headers, `# ///// N.` dividers). | **Partial** — `vendor/parser.py` avoids loading personal defaults, though Step 4's unqualified *"comment coverage"* slightly nudges extra comments (Minor #2), and `"new scripts"` in `description` is slightly narrow for `"new Python module"` (Minor #3). |

## 2. User Fix Decision

- **Approved:** `Major #1`, `Minor #2`, `Minor #3`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Apply all three findings and generate complete report.

## 3. Fix Result

- **Applied:** `Major #1`, `Minor #2`, `Minor #3`
- **Skipped:** None
- **Remaining Open Findings:** None *(pending cold re-audit verification)*
- **Modified Files & Diff Summary:**
  - `skills/match-format/SKILL.md` (`+3/-3` lines):
    - Line 6 (`Minor #3`): Changed `for new scripts;` to `for new code/scripts;`.
    - Line 18 (`Major #1`): Changed CLI-UX loading condition to `building a new interactive/user-facing CLI script without local CLI conventions,`.
    - Line 26 (`Minor #2`): Qualified Step 4 comment-coverage check with `—within the resolved style's density—`.
  - `skills/match-format/references/coding-preferences.md` (`+3/-3` lines):
    - Lines 39–41 (`Major #1`): Scoped Terminal Script UI/UX to user-facing/interactive terminal scripts without established repo CLI conventions (skipping splash banners for non-interactive/pipe-friendly scripts) and gated the splash prompt with `Unless the user already specified a mode in chat, ask which mode to use before implementing a new interactive terminal script:`.
- **Post-Edit Verification:** Re-read both modified files; verified valid YAML frontmatter, intact relative link (`references/coding-preferences.md`), intact `git-skill-policy` guard, and untouched unapproved sections.
- **Follow-Up:**
  - **Cold Re-Audit Prompt (run in a fresh chat session):**
    ```text
    /skill-auditor Run a cold Single-Skill re-audit of skills/match-format/ (skills/match-format/SKILL.md and skills/match-format/references/coding-preferences.md) against rules/git-skill-policy.md and sibling SKILL.md frontmatters. Verify the patched seams—frontmatter description ("new code/scripts" at SKILL.md:6), CLI-UX conditional loading and interactive/pipe-friendly splash gating (SKILL.md:18, coding-preferences.md:39-41), and Step 4 resolved-style comment review (SKILL.md:26)—for regressions and confirm a clean PASS. Keep this turn strictly read-only.
    ```
  - **Optional Follow-Up Ecosystem Prompt (since `SKILL.md:6` updated `description`):**
    ```text
    /skill-auditor Run an Ecosystem audit across skills/match-format/ and skills/efficient/ (with rules/git-skill-policy.md as referenced context) to verify symmetric triggers, negative boundaries (new code/scripts vs. prose/Markdown docs), and co-active precedence. Keep this turn strictly read-only.
    ```
