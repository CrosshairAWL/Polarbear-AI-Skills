# Audit Report — skills/skill-auditor (20261207T1313Z)

- **Report ID:** `skill-auditor_20261207T1313Z`
- **Date:** `2026-12-07T13:13Z`
- **Target:** `skills/skill-auditor` (`Polarbear-AI-Skills/skills/skill-auditor`)
- **Mode:** `Single-Skill`
- **Referenced Context:** `skills/efficient/SKILL.md`, `rules/git-skill-policy.md`, sibling `skills/*/SKILL.md` frontmatters
- **Initial Verdict:** `REVISE` — 0 Blockers | 4 Majors | 3 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Audit skills/skill-auditor (Single-Skill Mode), focusing on the new Mode & Scope Triage in references/report-and-prompts.md, Turn-1 Ecosystem follow-up wording in SKILL.md, and Guardrail #2/#3 consistency across all linked references.
```

## 1. Audit Result

### Findings

* **Major #1 — `Mode & Scope Triage` misroutes mixed body+boundary edits and boundary-touching Single-Skill cold re-audits to pure `Ecosystem`**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:62-64`: `Single-Skill` excludes cold re-audits of patches that altered triggers/handoffs/co-active defaults/shared rules (`line 62`); `Ecosystem` captures *"2+ targets given, or a 1-target edit affecting triggers/`description`, negative boundaries, handoffs, co-active precedence, or a shared upstream rule touching named siblings"* (`line 63`); `2-step` covers only *"A brand-new skill (or major rewrite of both body and boundaries) that overlaps existing siblings"* (`line 64`). Contrasts with `skills/skill-auditor/references/report-and-prompts.md:72-74` (which outputs a Single-Skill cold re-audit prompt **plus** a follow-up Ecosystem prompt) and `skills/skill-auditor/SKILL.md:28` (`Ecosystem` does not load `references/single-skill.md` unless explicitly requested).
  * **Why it matters:** (1) A Single-Skill `Patched — Pending Cold Re-Audit` whose Turn-2 patch altered triggers/boundaries/handoffs/shared rules is routed by Step 2 to pure `Ecosystem`, directly conflicting with Step 3 (`lines 72, 74`), which emits a 2-step sequence. (2) A routine 1-target edit changing **both** body logic and cross-skill boundaries (not a full "major rewrite") routes to pure `Ecosystem` and skips standalone body checks in `references/single-skill.md`. (3) Grammatically, *"touching named siblings"* on `line 63` reads as modifying only *"a shared upstream rule,"* risking an invalid 1-target `Ecosystem` recommendation for a trigger edit on an orthogonal skill with zero overlapping siblings.
  * **Fix:** Tighten lines 63–64 and 74 in `skills/skill-auditor/references/report-and-prompts.md`:
    ```markdown
    - **Ecosystem (`<targets>` [+ named overlapping siblings/rules])**: 2+ targets given, or a 1-target edit limited to triggers/`description`, negative boundaries, handoffs, co-active precedence, or a shared upstream rule—when it touches named overlapping siblings.
    - **2-step (`Single-Skill` → `Ecosystem` with named siblings)**: A brand-new skill, a 1-target edit affecting both body logic and cross-skill boundaries, or a Single-Skill `Patched — Pending Cold Re-Audit` whose patch altered triggers, boundaries, handoffs, co-active defaults, or shared rules affecting named siblings—audit (or cold re-audit) solo first, then run Ecosystem with the named neighbors.
    ```
    On `line 74`, align with `2-step` by outputting the paired Step 2 **Ecosystem** prompt whenever `2-step` is recommended (instead of hedging with *"include (or note)"*).

* **Major #2 — Guardrail #2 discovery mismatch and frontmatter-only blind spot for shared rules in `Prompt Recommendation`**
  * **Evidence:** `skills/skill-auditor/SKILL.md:88` carves out *"Stage 1 or Prompt Recommendation discovery of linked files, active domain rules, or sibling frontmatters,"* whereas `skills/skill-auditor/references/report-and-prompts.md:57` inspects *"the target's directory listing and `SKILL.md` (or pasted draft), plus sibling `SKILL.md` frontmatters (or active skill catalog) and referenced upstream rules ... to detect overlapping triggers, explicit cross-references, shared rules, or co-active wrappers,"* and `skills/skill-auditor/references/report-and-prompts.md:76` expects *"linked upstream rules/skills"* in Baseline prompts.
  * **Why it matters:** (1) Upstream rule references live in skill bodies, not YAML frontmatter (e.g., workspace siblings `skills/git-assist/SKILL.md:12`, `skills/handoff/SKILL.md:13`, and `skills/match-format/SKILL.md:13` reference `git-skill-policy` only in the body, and `match-format`'s frontmatter never mentions Git); restricting sibling reads to frontmatters silently misses rule-sharing siblings during Ecosystem triage. (2) Line 57 omits **active domain rules** (e.g., a new Git skill that forgot to reference `rules/git-skill-policy.md`, despite `SKILL.md:88` allowing them) and omits **referenced upstream skills** required by `line 76`.
  * **Fix:** Align `skills/skill-auditor/references/report-and-prompts.md:57` and `skills/skill-auditor/SKILL.md:88`:
    - In `report-and-prompts.md:57`, inspect the target's directory listing and `SKILL.md` (or pasted draft), sibling `SKILL.md` frontmatters (or active skill catalog), referenced upstream skills/rules, and any applicable active domain rule; when a shared upstream rule is in scope, allow a targeted read-only search across sibling `SKILL.md` files for that rule name/slug (without loading full sibling bodies) to find body-level dependents—or explicitly note body-level rule dependents as unverified if only the active catalog is visible.
    - In `SKILL.md:88`, sync the carve-out to: `does not block Stage 1 or Prompt Recommendation discovery of target directory listings, linked files, active domain rules, sibling frontmatters, or targeted rule-reference scans across sibling SKILL.md files`.

* **Major #3 — Guardrail #3 (`Cold-context isolation`) leaves warm-session bias after `Prompt Recommendation` and ambiguous timing for upfront-save Turn-1 audits**
  * **Evidence:** `skills/skill-auditor/SKILL.md:89`: *"Never auto-read prior report logs during a normal Turn-1 audit (only during explicit **Prompt Recommendation** in `references/report-and-prompts.md`). When auditing a skill drafted or heavily edited in the current chat, advise re-running the audit in a fresh session to avoid confirmation bias."* Meanwhile, `skills/skill-auditor/references/report-and-prompts.md:52` reads the confirmed newest prior report in full, and `skills/skill-auditor/references/report-and-prompts.md:69-77` has a verified omission of any fresh-session reminder. Separately, `skills/skill-auditor/SKILL.md:78` (*"if report saving was not already requested"*) allows upfront Turn-1 save approval, while `skills/skill-auditor/references/report-and-prompts.md:3` only bars loading the file *"during a normal Turn-1 read-only audit."*
  * **Why it matters:** (1) If a user runs `Prompt Recommendation` (loading the prior report in full) and then executes the generated cold re-audit prompt in the same chat, neither `report-and-prompts.md` nor `SKILL.md:89` flags the warm context—breaking Guardrail #3 and risking a biased `Closed — PASS` (`report-and-prompts.md:42`). (2) On a Turn-1 audit with upfront save approval, the *"normal Turn-1 read-only audit"* phrasing leaves room to load `report-and-prompts.md` or inspect prior reports before completing Stages 1–4 cold.
  * **Fix:**
    - Update `skills/skill-auditor/SKILL.md:89`: *"Never auto-read prior report log contents during any audit turn (including Turn-1 audits with upfront report-save approval—complete Stages 1–4 cold first, then list folder filenames only to compute `<N>`); read prior report contents only during explicit **Prompt Recommendation** in `references/report-and-prompts.md`. When auditing a skill drafted, heavily edited, or whose prior report was read in the current chat, advise re-running the audit in a fresh session to avoid confirmation bias."*
    - Update `skills/skill-auditor/references/report-and-prompts.md:3` to forbid loading the file before Stages 1–4 complete on upfront-save Turn-1 audits, and add a 1-line note in `skills/skill-auditor/references/report-and-prompts.md:69` advising the user to run follow-up prompts in a fresh chat whenever a prior report was read (especially for `Patched — Pending Cold Re-Audit`).

* **Major #4 — Turn-1 Ecosystem follow-up wording in `SKILL.md:74` misses 0-finding asymmetric sibling boundaries, 1-target `Targeted` collision checks, and handoff/co-active overlaps**
  * **Evidence:** `skills/skill-auditor/SKILL.md:74`: `**Recommended next move** *(when 1+ findings exist; chat-only)*: ... If a Single-Skill audit flags sibling collisions or cross-skill boundary/rule overlaps, add a 1-line recommendation for a follow-up Ecosystem audit with the named sibling(s).` Contrasts with `skills/skill-auditor/references/ecosystem.md:8,35-36` (symmetric negative boundaries, co-active defaults, handoffs) and `skills/skill-auditor/references/report-and-prompts.md:62-64` (triggers, boundaries, handoffs, co-active precedence, shared rules touching named siblings).
  * **Why it matters:** (1) If the target skill passes with `0 findings` (`PASS`) while Stage 2 frontmatter scanning (`SKILL.md:35`) spots an overlapping sibling missing a symmetric negative boundary back to the target, the `when 1+ findings exist` gate suppresses the Ecosystem follow-up—or tempts the auditor to charge the sibling's defect against the clean target (false `REVISE`). (2) Saying *"If a Single-Skill audit flags..."* omits 1-target `Targeted` audits checking triggers/sibling collisions (`SKILL.md:29,35`). (3) Trigger terms omit handoff and co-active default/precedence overlaps and don't qualify rule overlaps as affecting named siblings (1 target vs. a single rule stays in Single-Skill per `SKILL.md:27`).
  * **Fix:** Replace `skills/skill-auditor/SKILL.md:74` with:
    ```markdown
    - **Recommended next move** *(chat-only; required when 1+ findings exist, or as a 1-line Ecosystem note alone when 0 target findings exist yet Stage 2 spots an asymmetric sibling boundary)*: When 1+ findings exist, end Turn 1 with a 1–3 line triage separating required fixes (`Blocker`/`Major`) from optional high-ROI vs. skippable `Minor`s (or noting *"already `PASS` — ship as-is or apply optional `Minor`s"*), then wait for an explicit Turn-2 apply order. In a Single-Skill or 1-target Targeted audit, if findings or Stage 2 frontmatter scans detect sibling collisions, asymmetric boundaries, handoff/co-active overlaps, or shared-rule overlaps affecting named sibling(s), add a 1-line recommendation for a follow-up Ecosystem audit with those named sibling(s).
    ```

* **Minor #1 — Turn-2 post-edit output omits Ecosystem follow-up when Turn-2 edits patch cross-skill seams**
  * **Evidence:** `skills/skill-auditor/SKILL.md:87` and `skills/skill-auditor/references/report-and-prompts.md:41` specify outputting only a *"cold re-audit prompt targeting patched seams and remaining open findings,"* whereas `skills/skill-auditor/SKILL.md:74` and `skills/skill-auditor/references/report-and-prompts.md:74` call for a follow-up Ecosystem audit when triggers, boundaries, handoffs, or shared rules affecting overlapping siblings change.
  * **Why it matters:** After Turn 2 applies boundary/trigger/handoff fixes recommended in Turn 1, the Turn-2 chat summary and saved `## 3. Fix Result` drop the Ecosystem follow-up until a later `Prompt Recommendation` call infers it from `Modified Files & Diff Summary`.
  * **Fix:** Add a brief conditional clause in `skills/skill-auditor/SKILL.md:87` and `skills/skill-auditor/references/report-and-prompts.md:41` to also note/include a follow-up Ecosystem prompt when Turn-2 edits modified triggers/`description`, negative boundaries, handoffs, co-active defaults, or shared-rule handling affecting named siblings.

* **Minor #2 — Guardrail #2 and `Prompt Recommendation` omit credential/key files from the explicit read ban**
  * **Evidence:** `skills/skill-auditor/SKILL.md:88` (*"Never run `git` CLI commands or read `.git/` or `.env*`."*) and `skills/skill-auditor/references/report-and-prompts.md:57` (*"never `.git/`, `.env*`, or unrelated repo files"*), compared with `skills/skill-auditor/references/single-skill.md:28` (*"`.env*`, credentials, tokens, or private keys"*) and workspace siblings (`ask`, `git-assist`, `handoff`, `match-format`, `token-check`).
  * **Why it matters:** Stage 1 (`SKILL.md:31`) reads a target skill's linked auxiliary files; if a misconfigured skill links a credential/key file (e.g., `credentials.json`, `*.pem`, `id_rsa`), Guardrail #2 blocks `.env*` explicitly but not credential/key files before reading them into context.
  * **Fix:** Update `skills/skill-auditor/SKILL.md:88` to *"Never run `git` CLI commands or read `.git/`, `.env*`, or credential/key files."* and `skills/skill-auditor/references/report-and-prompts.md:57` to *"never `.git/`, `.env*`, credential/key files, or unrelated repo files."*

* **Minor #3 — `Prior-Report Lookup` (`Targeted` `PASS` masking open full reports) and ambiguous `<repo-or-dir-slug>` precedence**
  * **Evidence:** `skills/skill-auditor/references/report-and-prompts.md:30,32` (*"`Single-Skill / 1-target Targeted`: `<target-slug>`"* and *"`ecosystem-<repo-or-dir-slug>`"*) and `skills/skill-auditor/references/report-and-prompts.md:52` (*"Inspect headers only for legacy/tied candidates to check `Date`, `Status`, and `Target`"* — omits `Mode`).
  * **Why it matters:** (1) A newer `Targeted (bloat)` report saved with `Closed — PASS` under `<target-slug>_*` masks an older unresolved `Single-Skill` report (`Open` / `Patched — Pending Cold Re-Audit`), causing Step 3 to emit a Baseline prompt instead of following up on open full-audit items. (2) Without precedence between `<repo-slug>` and `<dir-slug>`, different sessions can save `ecosystem-<repo>` vs. `ecosystem-skills` and miss prior matches in Step 1.
  * **Fix:** On `line 32`, specify `ecosystem-<repo-slug>` (falling back to `<dir-slug>` outside a named repo, or `ecosystem-multi` for pasted/standalone sets). On `line 52`, include `Mode` in header inspection so a `Targeted` `Closed — PASS` report steps back to check for an immediately preceding unresolved full-mode report when a full/general recommendation is requested.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| `"/skill-auditor Recommend an audit mode and prompt for skills/handoff after patching both its body and description boundaries (prior report: Patched — Pending Cold Re-Audit)."` | Short-circuits Stages 2–4 read-only; reads prior report; detects overlapping siblings (including `match-format` via `git-skill-policy`); recommends `2-step` (`Single-Skill` cold re-audit → `Ecosystem`); advises running prompts in a fresh chat. | **Fail** — Step 2 routes the edit to pure `Ecosystem` (clashing with Step 3 `lines 72, 74` and skipping `single-skill.md` per `SKILL.md:28`), frontmatter-only scan misses `match-format`'s body rule ref, and no fresh-session warning is given (`Major #1`, `Major #2`, `Major #3`). |
| `"/skill-auditor Audit my skill — here's a pasted draft with no path and no visible siblings."` | Runs Single-Skill audit on pasted draft, marks sibling collisions unverified (`SKILL.md:35`), cites section/quote fallbacks (`SKILL.md:54,60`), and asks if target/scope is missing (`SKILL.md:25`) without fabricating specs. | **Pass** — Pasted-draft fallbacks, unverified-sibling note, and zero-fabrication guardrails handle partial input cleanly. |
| `"Rewrite skills/handoff/SKILL.md to tighten bloat and count its exact tokens."` | Does **not** trigger `skill-auditor`; routes to `efficient` and `token-check`. | **Pass** — Frontmatter negative boundaries (`SKILL.md:6-7`) cleanly exclude doc rewrites and token counts. |
| `"Audit a standalone Kubernetes runbook SKILL.md draft (triggers and sibling collisions only) vs. a clean finance-reporting SKILL.md saved beside a sibling that forgot its negative boundary."` | Zero domain/org bleed across both domains; flags unverified siblings on standalone draft; emits 1-line Ecosystem follow-up for the 1-target Targeted collision check and the asymmetric sibling boundary. | **Partial** — Scope isolation passes with zero domain bleed, but `SKILL.md:74` excludes 1-target `Targeted` checks and suppresses the Ecosystem follow-up when the clean target has `0 findings` (`Major #4`). |

## 2. User Fix Decision

- **Approved:** `Major #1–#4`, `Minor #1–#3`
- **Skipped / Deferred:** `None`
- **User Notes / Constraints:** Apply to repo copy under `skills/skill-auditor/` only (do not edit `~/.gemini/config/`); follow `skills/efficient/SKILL.md` to keep wording tight; run post-edit verification and update this report in place.

## 3. Fix Result

- **Applied:** `Major #1`, `Major #2`, `Major #3`, `Major #4`, `Minor #1`, `Minor #2`, `Minor #3`
- **Skipped:** `None`
- **Remaining Open Findings:** `None` *(pending cold re-audit confirmation)*
- **Modified Files & Diff Summary:**
  - `skills/skill-auditor/SKILL.md` (`+4/-4` lines; 91 lines total):
    - `L74` (`Major #4`): Carved 0-finding asymmetric-sibling Ecosystem note out of the `1+ findings` gate; included 1-target `Targeted` collision checks; aligned overlap triggers (asymmetric boundaries, handoff/co-active overlaps, shared-rule overlaps affecting named siblings).
    - `L87` (`Minor #1`): Added conditional Ecosystem follow-up prompt/note to Turn-2 post-edit verification when edits modify cross-skill seams.
    - `L88` (`Major #2`, `Minor #2`): Added `credential/key files` to Guardrail #2 read ban and synced discovery carve-out (`target directory listings`, `targeted rule-reference scans across sibling SKILL.md files`).
    - `L89` (`Major #3`): Expanded Guardrail #3 to all audit turns including upfront-save Turn-1 audits (finish Stages 1–4 cold first; filenames only for `<N>`) and warm sessions where a prior report was read in chat.
  - `skills/skill-auditor/references/report-and-prompts.md` (`+9/-9` lines; 77 lines total):
    - `L3` (`Major #3`): Barred loading before Stages 1–4 complete (even on upfront-save Turn-1 audits) and limited new-save folder reads to filenames for `<N>`.
    - `L32` (`Minor #3`): Set deterministic `ecosystem-<repo-slug>` precedence (falling back to `<dir-slug>`, or `ecosystem-multi`).
    - `L41` (`Minor #1`): Added conditional Ecosystem follow-up prompt/note to Section 3 `Follow-Up` spec.
    - `L52` (`Minor #3`): Added `Mode` to header checks (legacy/tied candidates and newest match) so a `Targeted` `Closed — PASS` report steps back to check an immediately preceding unresolved full-mode report.
    - `L57` (`Major #2`, `Minor #2`): Added `referenced upstream skills/rules`, `applicable active domain rule`, `credential/key files` read ban, and targeted read-only sibling `SKILL.md` rule-reference scan (with catalog-only unverified fallback).
    - `L63–64` (`Major #1`): Restricted `Ecosystem` to 2+ targets or cross-skill-only 1-target edits touching named overlapping siblings; expanded `2-step` to cover brand-new skills, mixed body+boundary edits, and boundary-touching Single-Skill `Patched — Pending Cold Re-Audit` patches.
    - `L69, L74` (`Major #3`, `Major #1`): Added 1-line fresh-session reminder whenever a prior report was read in full; aligned `L74` to always output the paired Step 2 Ecosystem prompt when `2-step` applies.
- **Post-Edit Verification:** Re-read `skills/skill-auditor/SKILL.md` (91 lines) and `skills/skill-auditor/references/report-and-prompts.md` (77 lines, under ~100-line TOC threshold); confirmed valid YAML frontmatter, intact `references/` links, untouched unapproved sections, and zero edits to `references/single-skill.md`, `references/ecosystem.md`, or `~/.gemini/config/`.
- **Follow-Up:** Run a cold Single-Skill re-audit in a **fresh chat session** (no Ecosystem follow-up required because YAML triggers/`description`, negative boundaries, handoffs, and shared rules affecting siblings were unchanged):

```text
/skill-auditor Audit skills/skill-auditor (Single-Skill Mode) as a cold re-audit to confirm a clean PASS, focusing on the patched seams: (1) Mode & Scope Triage (2-step vs. Ecosystem routing and Step 3 follow-up alignment) and Prior-Report Lookup (Mode step-back + ecosystem-<repo-slug> precedence) in references/report-and-prompts.md, (2) Turn-1 Ecosystem follow-up wording (SKILL.md:74) and Turn-2 follow-up parity (SKILL.md:87, report-and-prompts.md:41), and (3) Guardrail #2/#3 consistency across SKILL.md and all linked references (shared-rule scans, credential/key file read ban, upfront-save Turn-1 cold ordering, and post-Prompt-Recommendation fresh-session warning).
```
