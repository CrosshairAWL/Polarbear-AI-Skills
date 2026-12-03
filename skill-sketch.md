# Skill Sketch

Doc to write (truly definitiely) any random skill sketch plan and info. 

## skill-audit on skill-audit report 1

**Target:** [skills/skill-auditor/SKILL.md](skills/skill-auditor/SKILL.md) + [single-skill.md](skills/skill-auditor/references/single-skill.md), [ecosystem.md](skills/skill-auditor/references/ecosystem.md), [audit-baseline.md](skills/skill-auditor/references/audit-baseline.md) *(matches `~/.gemini/config/skills/skill-auditor/`; no orphaned files)* | **Mode:** `Single-Skill` | **Referenced Context:** `efficient`, `token-check`, `rules/git-skill-policy.md`
**Verdict:** `REVISE` — 0 Blockers | 4 Majors | 2 Minors

### Findings

* **[Major] #1 — Trigger gap & sibling overlap on targeted `"bloat"` audits (and `read-only` phrasing tension)**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L25) (`e.g., triggers or bloat only`), [audit-baseline.md](skills/skill-auditor/references/audit-baseline.md#L37) (`"Audit my-notes-skill for bloat only."`), and [single-skill.md](skills/skill-auditor/references/single-skill.md#L18-L22) (`Modularity & Token Bloat`) advertise structural bloat audits, yet [SKILL.md](skills/skill-auditor/SKILL.md#L3-L7) (`description`) omits `bloat` entirely while referenced siblings [efficient](skills/efficient/SKILL.md#L3-L6) (`auditing ... skills ... for clarity and minimal token bloat`) and [token-check](skills/token-check/SKILL.md#L3-L6) (`flag context-bloat risks for skills ... audit doc/skill weight`) explicitly claim it. Line 6 also states `(read-only 4-stage review)` even though Guardrail #1 allows opt-in Turn-2 edits.
  * **Why it matters:** Without an explicit `/skill-auditor` invocation, `skill-auditor`'s own documented example (`"Audit my-notes-skill for bloat only"`) will likely route to `token-check` or `efficient` instead.
  * **Fix:** Add `structural bloat` and tighten `(read-only by default)` in [SKILL.md](skills/skill-auditor/SKILL.md#L3-L7) (249 chars unfolded):
    ```yaml
    description: >-
      Audit SKILL.md files/drafts, stress-test triggers, or debug misfires for
      contradictions, hallucination traps, structural bloat, scope bleed, or
      skill conflicts (read-only by default). Not for rewriting docs (efficient)
      or token counts (token-check).
    ```

* **[Major] #2 — Stage 1 dependency discovery omits sibling skills needed by Stage 2 collision checks**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L30) scopes Stage 1 discovery strictly to `"explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user"`, yet [SKILL.md](skills/skill-auditor/SKILL.md#L31) requires checking `"sibling/referenced collisions"` and [single-skill.md](skills/skill-auditor/references/single-skill.md#L10) scores adjacent-skill boundary omissions as `Major`/`Blocker`.
  * **Why it matters:** Auditing a standalone skill with no explicit cross-references (such as `ask`) under literal Stage 1 instructions skips inspecting sibling `skills/*/SKILL.md` frontmatters—missing real collisions in the workspace—while standalone pasted drafts lack a fallback rule when sibling skills are unknown.
  * **Fix:** Append a sibling-discovery + fallback clause to [SKILL.md](skills/skill-auditor/SKILL.md#L30):
    ```markdown
    - **Dependencies**: Read target `SKILL.md` + linked auxiliary files (or pasted draft), scan for explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user—and load them read-only as ground truth. For saved workspace skills, also scan sibling `SKILL.md` frontmatters (or the active skill catalog) for Stage 2 collision checks; for standalone drafts with no visible siblings, note sibling collisions as unverified.
    ```

* **[Major] #3 — Mode-routing contradiction and undefined deep-dive trigger between `SKILL.md` and `references/ecosystem.md`**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L27-L30) assigns `1 target` + user-named reference skill/rule to **Single-Skill Mode** and `2+ targets` to **Ecosystem Mode**, whereas [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3) defines Ecosystem Mode as `"auditing 2+ skills together, or auditing a skill against a repository/core rule set"` (overlapping [audit-baseline.md](skills/skill-auditor/references/audit-baseline.md#L34)). Both [SKILL.md](skills/skill-auditor/SKILL.md#L28) (`for per-skill deep dives`) and [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3) (`when deep-diving individual skill defects`) leave the deep-dive condition undefined, and [SKILL.md](skills/skill-auditor/SKILL.md#L29) does not specify which checklist Targeted Mode uses on 2+ targets.
  * **Why it matters:** Prompts like `"Audit @my-skill against @core-context"` or multi-skill audits can route inconsistently across modes, checklists, and report elements (e.g., whether to run Section 7 vs. full Ecosystem checks and Trigger Collision Matrix).
  * **Fix:** Align mode criteria across [SKILL.md](skills/skill-auditor/SKILL.md#L27-L29) and [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3):
    ```markdown
    - **Single-Skill** (1 target, including against reference skills/rules): Load `references/single-skill.md`.
    - **Ecosystem** (2+ targets audited together): Load `references/ecosystem.md`; also load `references/single-skill.md` only when the user asks for per-skill audits alongside cross-skill checks.
    - **Targeted**: Load `references/single-skill.md` (1 target) or `references/ecosystem.md` (2+ targets) and apply only the section(s) matching the requested focus.
    ```
    And update [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3) to remove `"or auditing a skill against a repository/core rule set"`.

* **[Major] #4 — Turn-2 selective apply lacks post-edit verification, output summary, and dual-copy path check**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L25) skips Stages 2–4 for Turn-2 apply orders, and [SKILL.md](skills/skill-auditor/SKILL.md#L72) (Guardrail #1) specifies no verification step after editing, no Turn-2 output contract, and no path disambiguation when both a workspace source copy and an installed copy (e.g., `~/.gemini/config/skills/...`) exist.
  * **Why it matters:** Turn-2 apply is the only file-mutating path in `skill-auditor`; skipping verification risks leaving broken YAML frontmatter, altered unapproved lines, or edits written to an installed copy instead of the repo source.
  * **Fix:** Extend Guardrail #1 in [SKILL.md](skills/skill-auditor/SKILL.md#L72):
    ```markdown
    1. **Read-only by default & Turn-2 Selective Apply**: Turn 1 reports findings and copy-paste fixes only—never create, edit, or overwrite target files. On an explicit Turn-2 apply order (e.g., *"Apply Blocker #1, skip Minor #1"*), edit **only** the approved finding IDs, leave skipped/unapproved items untouched, and ask first if IDs or the target file path (e.g., repo vs. installed copy) are ambiguous; for pasted drafts, output copy-paste patched text without writing files. After editing, re-read modified files to verify valid YAML frontmatter, intact links, and untouched unapproved sections, then summarize applied IDs, skipped IDs, and any remaining open findings.
    ```

* **[Minor] #1 — `Evidence: Exact quote` lacks a secret-redaction exception**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L55) requires `Exact quote, line reference, or verified omission`, while [SKILL.md](skills/skill-auditor/SKILL.md#L73) requires flagging exposed secrets without explicitly forbidding verbatim quoting of secret values.
  * **Why it matters:** Literal adherence to `Exact quote` when a target file contains a leaked key or token risks echoing the raw secret into the report and conversation logs.
  * **Fix:** Append `(cite line numbers and redact/mask secret values rather than echoing them verbatim)` to Guardrail #2 in [SKILL.md](skills/skill-auditor/SKILL.md#L73).

* **[Minor] #2 — Small rubric/template wording gaps for pasted drafts, actor perspective, and flat-list ordering**
  * **Evidence:**
    1. [single-skill.md](skills/skill-auditor/references/single-skill.md#L7) checks `matching parent directory. (Fail: Blocker)` without `(for saved skills)` (unlike line 22), even though pasted drafts have no parent directory.
    2. [single-skill.md](skills/skill-auditor/references/single-skill.md#L28) (`Never instructs reading .env*, credentials, tokens, or private keys; flags exposed secrets or sensitive identifiers`) shifts actor from the audited skill to the auditor mid-sentence.
    3. [SKILL.md](skills/skill-auditor/SKILL.md#L66) says `List findings flatly in Blocker -> Major -> Minor order, omitting absent severity tiers`, though flat bullets have no tier subheadings to omit.
  * **Why it matters:** Creates minor literal-reading friction on pasted-draft audits and checklist scoring.
  * **Fix:**
    - [single-skill.md](skills/skill-auditor/references/single-skill.md#L7): `matching parent directory (for saved skills).`
    - [single-skill.md](skills/skill-auditor/references/single-skill.md#L28): `Never instructs reading .env*, credentials, tokens, or private keys, and contains no exposed secrets or sensitive identifiers.`
    - [SKILL.md](skills/skill-auditor/SKILL.md#L66): `List findings flatly in Blocker -> Major -> Minor order (no empty tier headings; write None. under ### Findings if zero findings).`

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| `"Audit skills/handoff/SKILL.md and stress-test its triggers."` | Triggers `skill-auditor` in Single-Skill Mode, loads `single-skill.md` + `rules/git-skill-policy.md` read-only (no `git` CLI), outputs 4-stage report without editing files. | **Pass** — triggers cleanly, respects Guardrails #1–#2, and maps directly to the Report Template. |
| `"Audit my-notes-skill for bloat only."` *(documented Targeted example, no `/skill-auditor` prefix)* | Triggers `skill-auditor` in Targeted (`bloat`) Mode, applies `Modularity & Token Bloat` checks, omits `### Prompt Stress-Test`. | **Fail** — `description` omits `bloat`, so `token-check` or `efficient` likely wins routing instead (Major #1). |
| `"Audit @my-skill against @core-context for alignment and duplication."` *(edge case)* | Routes deterministically to one mode and checks alignment/duplication without ambiguity. | **Partial** — `SKILL.md` lines 27–30 route this to Single-Skill Mode, while `ecosystem.md` line 3 classifies auditing a skill against a core rule set as Ecosystem Mode (Major #3). |
| `"Tighten skills/ask/SKILL.md for clarity and count its exact tokens."` *(near-miss)* | Must **not** trigger `skill-auditor`; routes to `efficient` and `token-check`. | **Pass** — explicit negative boundary (`Not for rewriting docs (use efficient) or raw token counts (use token-check)`) cleanly deflects both tasks. |
| `"Audit this pasted Kubernetes deploy skill draft"` / `"Audit this pasted HR onboarding skill draft"` *(cross-context)* | Audits both domains read-only with zero project/org scope bleed and no false failures on unsaved drafts. | **Partial** — zero domain scope bleed across unrelated domains, but `single-skill.md` line 7 lacks `(for saved skills)` on `matching parent directory` (Minor #2) and Stage 1 lacks a no-sibling fallback for pasted drafts (Major #2). |

**Target:** [skills/skill-auditor/SKILL.md](skills/skill-auditor/SKILL.md) + [single-skill.md](skills/skill-auditor/references/single-skill.md), [ecosystem.md](skills/skill-auditor/references/ecosystem.md), [audit-baseline.md](skills/skill-auditor/references/audit-baseline.md) *(matches `~/.gemini/config/skills/skill-auditor/`; no orphaned files)* | **Mode:** `Single-Skill` | **Referenced Context:** `efficient`, `token-check`, `rules/git-skill-policy.md`
**Verdict:** `REVISE` — 0 Blockers | 4 Majors | 2 Minors

### Findings

* **[Major] #1 — Trigger gap & sibling overlap on targeted `"bloat"` audits (and `read-only` phrasing tension)**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L25) (`e.g., triggers or bloat only`), [audit-baseline.md](skills/skill-auditor/references/audit-baseline.md#L37) (`"Audit my-notes-skill for bloat only."`), and [single-skill.md](skills/skill-auditor/references/single-skill.md#L18-L22) (`Modularity & Token Bloat`) advertise structural bloat audits, yet [SKILL.md](skills/skill-auditor/SKILL.md#L3-L7) (`description`) omits `bloat` entirely while referenced siblings [efficient](skills/efficient/SKILL.md#L3-L6) (`auditing ... skills ... for clarity and minimal token bloat`) and [token-check](skills/token-check/SKILL.md#L3-L6) (`flag context-bloat risks for skills ... audit doc/skill weight`) explicitly claim it. Line 6 also states `(read-only 4-stage review)` even though Guardrail #1 allows opt-in Turn-2 edits.
  * **Why it matters:** Without an explicit `/skill-auditor` invocation, `skill-auditor`'s own documented example (`"Audit my-notes-skill for bloat only"`) will likely route to `token-check` or `efficient` instead.
  * **Fix:** Add `structural bloat` and tighten `(read-only by default)` in [SKILL.md](skills/skill-auditor/SKILL.md#L3-L7) (249 chars unfolded):
    ```yaml
    description: >-
      Audit SKILL.md files/drafts, stress-test triggers, or debug misfires for
      contradictions, hallucination traps, structural bloat, scope bleed, or
      skill conflicts (read-only by default). Not for rewriting docs (efficient)
      or token counts (token-check).
    ```

* **[Major] #2 — Stage 1 dependency discovery omits sibling skills needed by Stage 2 collision checks**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L30) scopes Stage 1 discovery strictly to `"explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user"`, yet [SKILL.md](skills/skill-auditor/SKILL.md#L31) requires checking `"sibling/referenced collisions"` and [single-skill.md](skills/skill-auditor/references/single-skill.md#L10) scores adjacent-skill boundary omissions as `Major`/`Blocker`.
  * **Why it matters:** Auditing a standalone skill with no explicit cross-references (such as `ask`) under literal Stage 1 instructions skips inspecting sibling `skills/*/SKILL.md` frontmatters—missing real collisions in the workspace—while standalone pasted drafts lack a fallback rule when sibling skills are unknown.
  * **Fix:** Append a sibling-discovery + fallback clause to [SKILL.md](skills/skill-auditor/SKILL.md#L30):
    ```markdown
    - **Dependencies**: Read target `SKILL.md` + linked auxiliary files (or pasted draft), scan for explicit references to parent/core skills, rules, or specs—plus any reference skill/rule named by the user—and load them read-only as ground truth. For saved workspace skills, also scan sibling `SKILL.md` frontmatters (or the active skill catalog) for Stage 2 collision checks; for standalone drafts with no visible siblings, note sibling collisions as unverified.
    ```

* **[Major] #3 — Mode-routing contradiction and undefined deep-dive trigger between `SKILL.md` and `references/ecosystem.md`**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L27-L30) assigns `1 target` + user-named reference skill/rule to **Single-Skill Mode** and `2+ targets` to **Ecosystem Mode**, whereas [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3) defines Ecosystem Mode as `"auditing 2+ skills together, or auditing a skill against a repository/core rule set"` (overlapping [audit-baseline.md](skills/skill-auditor/references/audit-baseline.md#L34)). Both [SKILL.md](skills/skill-auditor/SKILL.md#L28) (`for per-skill deep dives`) and [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3) (`when deep-diving individual skill defects`) leave the deep-dive condition undefined, and [SKILL.md](skills/skill-auditor/SKILL.md#L29) does not specify which checklist Targeted Mode uses on 2+ targets.
  * **Why it matters:** Prompts like `"Audit @my-skill against @core-context"` or multi-skill audits can route inconsistently across modes, checklists, and report elements (e.g., whether to run Section 7 vs. full Ecosystem checks and Trigger Collision Matrix).
  * **Fix:** Align mode criteria across [SKILL.md](skills/skill-auditor/SKILL.md#L27-L29) and [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3):
    ```markdown
    - **Single-Skill** (1 target, including against reference skills/rules): Load `references/single-skill.md`.
    - **Ecosystem** (2+ targets audited together): Load `references/ecosystem.md`; also load `references/single-skill.md` only when the user asks for per-skill audits alongside cross-skill checks.
    - **Targeted**: Load `references/single-skill.md` (1 target) or `references/ecosystem.md` (2+ targets) and apply only the section(s) matching the requested focus.
    ```
    And update [ecosystem.md](skills/skill-auditor/references/ecosystem.md#L3) to remove `"or auditing a skill against a repository/core rule set"`.

* **[Major] #4 — Turn-2 selective apply lacks post-edit verification, output summary, and dual-copy path check**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L25) skips Stages 2–4 for Turn-2 apply orders, and [SKILL.md](skills/skill-auditor/SKILL.md#L72) (Guardrail #1) specifies no verification step after editing, no Turn-2 output contract, and no path disambiguation when both a workspace source copy and an installed copy (e.g., `~/.gemini/config/skills/...`) exist.
  * **Why it matters:** Turn-2 apply is the only file-mutating path in `skill-auditor`; skipping verification risks leaving broken YAML frontmatter, altered unapproved lines, or edits written to an installed copy instead of the repo source.
  * **Fix:** Extend Guardrail #1 in [SKILL.md](skills/skill-auditor/SKILL.md#L72):
    ```markdown
    1. **Read-only by default & Turn-2 Selective Apply**: Turn 1 reports findings and copy-paste fixes only—never create, edit, or overwrite target files. On an explicit Turn-2 apply order (e.g., *"Apply Blocker #1, skip Minor #1"*), edit **only** the approved finding IDs, leave skipped/unapproved items untouched, and ask first if IDs or the target file path (e.g., repo vs. installed copy) are ambiguous; for pasted drafts, output copy-paste patched text without writing files. After editing, re-read modified files to verify valid YAML frontmatter, intact links, and untouched unapproved sections, then summarize applied IDs, skipped IDs, and any remaining open findings.
    ```

* **[Minor] #1 — `Evidence: Exact quote` lacks a secret-redaction exception**
  * **Evidence:** [SKILL.md](skills/skill-auditor/SKILL.md#L55) requires `Exact quote, line reference, or verified omission`, while [SKILL.md](skills/skill-auditor/SKILL.md#L73) requires flagging exposed secrets without explicitly forbidding verbatim quoting of secret values.
  * **Why it matters:** Literal adherence to `Exact quote` when a target file contains a leaked key or token risks echoing the raw secret into the report and conversation logs.
  * **Fix:** Append `(cite line numbers and redact/mask secret values rather than echoing them verbatim)` to Guardrail #2 in [SKILL.md](skills/skill-auditor/SKILL.md#L73).

* **[Minor] #2 — Small rubric/template wording gaps for pasted drafts, actor perspective, and flat-list ordering**
  * **Evidence:**
    1. [single-skill.md](skills/skill-auditor/references/single-skill.md#L7) checks `matching parent directory. (Fail: Blocker)` without `(for saved skills)` (unlike line 22), even though pasted drafts have no parent directory.
    2. [single-skill.md](skills/skill-auditor/references/single-skill.md#L28) (`Never instructs reading .env*, credentials, tokens, or private keys; flags exposed secrets or sensitive identifiers`) shifts actor from the audited skill to the auditor mid-sentence.
    3. [SKILL.md](skills/skill-auditor/SKILL.md#L66) says `List findings flatly in Blocker -> Major -> Minor order, omitting absent severity tiers`, though flat bullets have no tier subheadings to omit.
  * **Why it matters:** Creates minor literal-reading friction on pasted-draft audits and checklist scoring.
  * **Fix:**
    - [single-skill.md](skills/skill-auditor/references/single-skill.md#L7): `matching parent directory (for saved skills).`
    - [single-skill.md](skills/skill-auditor/references/single-skill.md#L28): `Never instructs reading .env*, credentials, tokens, or private keys, and contains no exposed secrets or sensitive identifiers.`
    - [SKILL.md](skills/skill-auditor/SKILL.md#L66): `List findings flatly in Blocker -> Major -> Minor order (no empty tier headings; write None. under ### Findings if zero findings).`

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| `"Audit skills/handoff/SKILL.md and stress-test its triggers."` | Triggers `skill-auditor` in Single-Skill Mode, loads `single-skill.md` + `rules/git-skill-policy.md` read-only (no `git` CLI), outputs 4-stage report without editing files. | **Pass** — triggers cleanly, respects Guardrails #1–#2, and maps directly to the Report Template. |
| `"Audit my-notes-skill for bloat only."` *(documented Targeted example, no `/skill-auditor` prefix)* | Triggers `skill-auditor` in Targeted (`bloat`) Mode, applies `Modularity & Token Bloat` checks, omits `### Prompt Stress-Test`. | **Fail** — `description` omits `bloat`, so `token-check` or `efficient` likely wins routing instead (Major #1). |
| `"Audit @my-skill against @core-context for alignment and duplication."` *(edge case)* | Routes deterministically to one mode and checks alignment/duplication without ambiguity. | **Partial** — `SKILL.md` lines 27–30 route this to Single-Skill Mode, while `ecosystem.md` line 3 classifies auditing a skill against a core rule set as Ecosystem Mode (Major #3). |
| `"Tighten skills/ask/SKILL.md for clarity and count its exact tokens."` *(near-miss)* | Must **not** trigger `skill-auditor`; routes to `efficient` and `token-check`. | **Pass** — explicit negative boundary (`Not for rewriting docs (use efficient) or raw token counts (use token-check)`) cleanly deflects both tasks. |
| `"Audit this pasted Kubernetes deploy skill draft"` / `"Audit this pasted HR onboarding skill draft"` *(cross-context)* | Audits both domains read-only with zero project/org scope bleed and no false failures on unsaved drafts. | **Partial** — zero domain scope bleed across unrelated domains, but `single-skill.md` line 7 lacks `(for saved skills)` on `matching parent directory` (Minor #2) and Stage 1 lacks a no-sibling fallback for pasted drafts (Major #2). |
