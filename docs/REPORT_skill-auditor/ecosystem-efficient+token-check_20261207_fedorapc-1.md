# Audit Report — skills/efficient/, skills/token-check/ (20261207_fedorapc-1)

- **Report ID:** `ecosystem-efficient+token-check_20261207_fedorapc-1`
- **Date:** `2026-12-07`
- **Machine:** `fedorapc`
- **Target:** `skills/efficient/` (`SKILL.md`), `skills/token-check/` (`SKILL.md`, `scripts/count_tokens.py`) — workspace repo (`Polarbear-AI-Skills`)
- **Mode:** `Ecosystem + Single-Skill`
- **Referenced Context:** `skills/skill-auditor/SKILL.md`, `skills/match-format/SKILL.md`, sibling frontmatters (`agy-support`, `ask`, `git-assist`, `handoff`, `one-by-one`)
- **Initial Verdict:** `REVISE` — 0 Blockers | 5 Majors | 5 Minors *(Per-skill: `efficient` = `REVISE` [0B/2M/0m], `token-check` = `REVISE` [0B/2M/4m], Ecosystem = `REVISE` [0B/1M/1m])*
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only audit on skills/efficient/ and skills/token-check/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Read skills/efficient/SKILL.md, skills/token-check/SKILL.md, and skills/token-check/scripts/count_tokens.py in full (inspect the script read-only; do not edit files). Load skills/skill-auditor/SKILL.md and skills/match-format/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Evaluate:
- Full Single-Skill checks on both skills: triggers/boundaries, contradictions, explicit decision rules, output/edge handling, modularity/proportionality, volatile-data grounding, anti-hallucination fallbacks, and secret/privacy hygiene.
- Script-to-doc alignment for token-check: verify every documented script path, CLI flag, verdict tier, diagnostic name, exit-code behavior, and offline fallback in skills/token-check/SKILL.md matches scripts/count_tokens.py.
- Cross-skill boundaries, handoffs, and non-overlapping ownership between efficient, token-check, and referenced siblings.
- Stage 4 dry-run prompt stress-tests (per-skill edge cases and chained handoffs).
```

## 1. Audit Result

### Findings

* **Major #1 — `token-check`: Undocumented `--budget` exit code `2` and partial-result exit `1` behavior**
  * **Evidence:** `skills/token-check/SKILL.md:25` lists `--budget <N>` and `skills/token-check/SKILL.md:36` documents only `"Missing path (exit 1): report missing path and ask for corrected location."` In `skills/token-check/scripts/count_tokens.py:689-695`, `914`, and `943-947`, exceeding `--budget` compares against `raw_total` (not overhead-adjusted total), prints the full report + `[HIGH] BUDGET_EXCEEDED`, and exits `2` (`argparse` errors also exit `2` with stderr only; `missing_paths` exit `1` takes precedence over exit `2` while still printing results for any valid paths).
  * **Why it matters:** When `--budget <N>` triggers exit `2`, an agent can mistake the non-zero exit for a CLI crash/failure rather than presenting the printed `BUDGET_EXCEEDED` report, or misstate that `--budget` checks overhead-adjusted tokens; on mixed valid + invalid paths, it can discard valid partial output on exit `1`.
  * **Fix:** Expand `3. Edge cases` in `skills/token-check/SKILL.md:35-38`:
    ```markdown
    * Missing path (exit 1): report any valid partial output alongside missing path(s), then ask for corrected location(s) (exit 1 overrides exit 2 if both occur).
    * Budget exceeded (exit 2 with report + `BUDGET_EXCEEDED`): `--budget <N>` checks `raw_total`; present the printed report and highlight the overrun (distinct from exit 2 `argparse` usage errors with no report).
    ```

* **Major #2 — `token-check`: Missing rules for omitted/ambiguous targets and parent folders passed without `--all-skills`**
  * **Evidence:** `skills/token-check/SKILL.md:15` (`"Pass all user-specified skills, files, or folders directly to scripts/count_tokens.py"`), `SKILL.md:21-24`, and verified omission in `SKILL.md:35-38` vs. `skills/token-check/scripts/count_tokens.py:362-376`, `512-519`, and `918-919`.
  * **Why it matters:** (1) If the user omits a path or pastes raw chat text, there is no stop-and-ask rule (`count_tokens.py` exits `2` on empty args, or the agent guesses paths / reads files, breaking Rule #1). (2) Passing a multi-skill parent directory (e.g., `skills/`) *without* `--all-skills` hits `count_tokens.py:515-519` (`else`), classifying every `SKILL.md` and `scripts/*` file as a plain `extra_doc`—inflating `raw_total` with 0-cost executable scripts and suppressing `Always-on`, `Per-trigger`, `FRONTMATTER_HEAVY`, and `SKILL_BODY_LARGE`. (3) Passing a folder with zero `SKILL.md` files to `--all-skills` silently exits `0` with `0` tokens and `Verdict: LIGHT`.
  * **Fix:** Add an input/routing rule in `skills/token-check/SKILL.md:13-25` and edge case in `SKILL.md:35-38`:
    ```markdown
    * **Missing/ambiguous target**: If no path/folder is given (or user asks to count pasted chat text), stop and ask for target path(s) or whether to run `--all-skills`—never guess or browse target contents.
    * **Parent skill folders**: Always pass `--all-skills <dir>` for directories containing multiple skill folders (without it, `SKILL.md` and `scripts/*` are miscounted as plain `extra_doc`s). If `--all-skills` finds 0 skills (`raw_total=0`), report that no `SKILL.md` files were found rather than reporting `LIGHT`.
    ```

* **Major #3 — `efficient`: Unconfirmed file deletion/splitting and missing post-edit verification**
  * **Evidence:** `skills/efficient/SKILL.md:19-20`: `"move bulky specs, templates, or references into linked files"` and `"restructure, merge, or drop redundant sections/files when asked to tighten or rewrite."` Verified omission of any approval gate before deleting/splitting files or post-edit verification check across lines 14–35.
  * **Why it matters:** On a broad request like *"Tighten `skills/foo/`"*, an agent following Rule #5 literally can silently delete `references/` files or create split files without user confirmation, breaking cross-file links, sync expectations, or valid YAML frontmatter—violating the same verification standard `efficient` prescribes to other skills at `SKILL.md:34`.
  * **Fix:** Tighten Rules #5–#6 in `skills/efficient/SKILL.md:20-21`:
    ```markdown
    5. **Match scope when editing**: Keep existing layout and tone for targeted edits; restructure or merge sections when asked to tighten or rewrite. Confirm with the user before deleting files or splitting content into new files.
    6. **Final trim & verify pass**: Merge overlapping points and cut redundant words without dropping required detail, safety guardrails, or trigger cues. After edits, verify intact relative links (and valid YAML frontmatter when editing `SKILL.md`).
    ```

* **Major #4 — `efficient`: Missing fallback for omitted targets, edit-vs-draft mode, or undocumented facts**
  * **Evidence:** Verified omission in `skills/efficient/SKILL.md:14-35` (line 34 instructs *authored* procedural skills to handle ambiguity, not `efficient` itself), combined with `SKILL.md:33` (`"Use exact commands/scripts for fragile or destructive steps"`).
  * **Why it matters:** `efficient` is synced globally and runs outside repos that have `AGENTS.md`. On sparse or ambiguous prompts (e.g., *"Write a `SKILL.md` for our deploy script"* or *"Tighten the docs"* without paths or facts), it has no stop-and-ask or `<TBD>` fallback—risking fabricated commands/paths/rules or unintended file writes when the user expected a chat draft.
  * **Fix:** Add one concise rule to `## Rules` in `skills/efficient/SKILL.md:14-22`:
    ```markdown
    7. **Ask, don't invent**: If the target file, edit-vs-draft mode, or required facts (paths, commands, policies) are missing or ambiguous, stop and ask—or mark `<TBD>` in drafts rather than fabricating details.
    ```

* **Major #5 — Ecosystem: Missing handoff gates and co-active precedence across `token-check` -> `skill-auditor` -> `efficient`**
  * **Evidence:**
    * `skills/token-check/SKILL.md:15` enforces an unconditional `"Never read_file targets"` and `SKILL.md:34` only says to *"suggest `/efficient` ... or `/skill-auditor`"*, without stating a no-edit boundary or a pre-flight pause rule when chained in one prompt.
    * `skills/efficient/SKILL.md:19-20` has no precedence clause deferring to stricter co-active skills (`skills/skill-auditor/SKILL.md:83-87` read-only Turn 1 / selective-apply Turn 2, `skills/ask/SKILL.md:11` no-edit mode, or `token-check`'s pre-flight gate).
  * **Why it matters:** (1) On *"Token-check `big-doc.md` and tighten it"*, an agent either deadlocks on `token-check`'s no-read rule or immediately calls `read_file` on a `VERY_HEAVY`/`BUDGET_EXCEEDED` target for `efficient`, defeating pre-flight context protection. (2) On *"Audit `skills/foo/SKILL.md` and tighten it"* (or Turn-2 selective apply + `efficient`), `efficient` can silently edit during a read-only Turn-1 audit or broaden Turn-2 selective apply beyond approved finding IDs.
  * **Fix:**
    * In `skills/token-check/SKILL.md:13-17`, add: `3. **Measurement-only & handoff gate**: Never edit target files. In chained requests (e.g., measure then edit/audit), run the script first while targets remain unread; if the verdict is HEAVY/VERY_HEAVY or BUDGET_EXCEEDED, pause and ask before handing off to /efficient or /skill-auditor.`
    * In `skills/efficient/SKILL.md:14-22`, add: `Respect stricter read-only, selective-apply, or pre-flight gates when co-active with skills like skill-auditor, ask, or token-check.`

* **Minor #1 — `token-check`: `Per-trigger` doc label mismatches script footer `Per-trigger base (SKILL.md)`**
  * **Evidence:** `skills/token-check/SKILL.md:30` defines `*Per-trigger*: SKILL.md body loaded when invoked.` In `skills/token-check/scripts/count_tokens.py:116-117` and `878`, `Per-trigger base (SKILL.md)` prints `activation_tokens` (`frontmatter + body`), whereas `[Activation] SKILL.md (body)` (`count_tokens.py:822`) and the `--all-skills` `Body` column (`count_tokens.py:802`) print `body_tokens` only.
  * **Why it matters:** Summarizing the footer's `Per-trigger base (SKILL.md)` as "body only" overstates body tokens by `frontmatter_tokens`, or double-counts frontmatter if added to `Always-on`.
  * **Fix:** Update `skills/token-check/SKILL.md:30` to `*Per-trigger*: \`SKILL.md\` body loaded when invoked (note: footer \`Per-trigger base (SKILL.md)\` sums frontmatter + body; per-skill \`[Activation]\` and \`--all-skills\` \`Body\` are body-only).`

* **Minor #2 — `token-check`: Offline fallback advice recommends `pip install tiktoken` even when `tiktoken` is already installed**
  * **Evidence:** `skills/token-check/SKILL.md:38` groups both causes under one action (`"Fallback mode (tiktoken missing or offline cache unavailable): keep the estimate useful and mention pip install tiktoken for exact counts."`), whereas `skills/token-check/scripts/count_tokens.py:142-163` and `166-173` separate `ImportError` from uncached/unavailable encodings (including partial `--compare` fallback) and still emit section hotspots under `--full` (`count_tokens.py:772-773`).
  * **Why it matters:** Telling an offline user who already installed `tiktoken` to run `pip install tiktoken` misdiagnoses a cache-miss or invalid `--encoding` error.
  * **Fix:** Revise `skills/token-check/SKILL.md:38`: `Fallback mode: keep the ~4 chars/token estimate useful (note --full still shows section hotspots); suggest pip install tiktoken when missing, or pre-caching the encoding / checking --encoding when offline cache is unavailable.`

* **Minor #3 — `token-check`: Minor flag/heading/output wording drift (`##` vs `#`–`###`, uncued optional flags, `A/B/C` placeholder)**
  * **Evidence:**
    * `skills/token-check/SKILL.md:22, 33` refers to `Markdown ## section hotspots`, whereas `skills/token-check/scripts/count_tokens.py:59` and `215` split `#`, `##`, `###` (plus `(intro)`) and auto-run on files `>= 1,000` tokens even without `--full` (`count_tokens.py:399`); `Avg token density` / `TOKEN_DENSE_FILE` also run without `--full` whenever `tiktoken` is active (`count_tokens.py:644, 880-881`).
    * `skills/token-check/SKILL.md:25` lists `--compare` and `--json` without usage cues (`--compare` runs encoding diff without `--full`; `--json` outputs JSON).
    * `skills/token-check/SKILL.md:31` has leftover draft shorthand `"extra docs A/B/C"`.
  * **Why it matters:** Small inaccuracies can confuse flag selection (`--compare` vs `--full`) or produce slightly off prose when describing `#`/`###` hotspots or `--all-skills` aggregate totals.
  * **Fix:** Change `##` to `#`–`###` on lines 22 and 33, add 3–5 word cues for `--compare`/`--budget`/`--json` on line 25, replace `extra docs A/B/C` with `extra target files` on line 31, and note that `--all-skills` aggregate `Verdict` reflects worst-case simultaneous load.

* **Minor #4 — `token-check`: Defense-in-depth dotfile/secret path guard on explicit args and `--follow-links`**
  * **Evidence:** `skills/token-check/scripts/count_tokens.py:292-300` (`is_ignored_part`) skips `.git` and `.env*` during recursive directory walks, and the script never prints raw file content (only counts/paths/Markdown headings). However, `count_tokens.py:508-536` does not apply `is_ignored_part` to explicitly passed files/dirs (e.g., `.env`, `.git`) or `--follow-links` targets, and `skills/token-check/SKILL.md:15` says `"Pass all user-specified skills, files, or folders directly"`.
  * **Why it matters:** While no secret values are printed, reading `.env*` or `.git/` on disk violates stricter ecosystem `.git`/`.env*` access boundaries if explicitly requested or linked from Markdown.
  * **Fix:** Add to Rule #1 in `skills/token-check/SKILL.md:15`: `(refuse .env*, credentials/keys, or .git/ targets)` and optionally reject `.git` / `.env*` inside `process_plain_file` and top-level `target_paths` in `count_tokens.py`.

* **Minor #5 — Ecosystem: Partial boundary overlap between `efficient` and sibling `handoff`, plus `"Audit"` verb reuse in `token-check`**
  * **Evidence:**
    * `skills/efficient/SKILL.md:4-7` (`"Write, rewrite, or tighten non-code docs (SKILL.md, README.md, rules, guides)..."`) vs. `skills/handoff/SKILL.md:3-5` (`"Create, update, or resume a concise HANDOFF.md snapshot..."`): neither excludes the other.
    * `skills/token-check/SKILL.md:24` uses `"Audit all skills in a repo"` while both `token-check/SKILL.md:4-6` and `skill-auditor/SKILL.md:4-7` mention bloat (frontmatter exclusions are already symmetric).
  * **Why it matters:** *"Tighten `HANDOFF.md`"* straddles `efficient` and `handoff` (`handoff` owns snapshot structure and zero-Git/privacy constraints); *"Audit all skills for bloat"* mildly straddles quantitative token counting vs. qualitative `skill-auditor` review.
  * **Fix:** Keep `efficient`'s description within ~250 chars (currently 235 chars) and defer `HANDOFF.md` snapshots to `handoff` (or note in `efficient` body not to override `HANDOFF.md` snapshot rules), and change `skills/token-check/SKILL.md:24` from `"Audit all skills in a repo"` to `"Measure all skills in a repo"`.

#### Trigger Collision Matrix

| ID | Skill Pair | Competing Intent | Severity | Boundary Fix |
| :--- | :--- | :--- | :--- | :--- |
| `Minor #5` | `efficient` vs `handoff` | Tightening/rewriting `HANDOFF.md` (non-code doc vs. snapshot skill with Git/privacy rules) | Minor | Defer `HANDOFF.md` to `handoff` without pushing `efficient` description past ~250 chars |
| `Minor #5` | `token-check` vs `skill-auditor` | Ambiguous *"audit all skills for bloat"* (`token-check:24` uses `"Audit"`; frontmatters already symmetric) | Minor | Reword `token-check:24` to `"Measure all skills in a repo"`; ask or run `token-check` first on ambiguous bloat prompts |

*(Verified clean with symmetric negative boundaries: `efficient` vs `token-check`, `efficient` vs `skill-auditor`, `efficient` vs `match-format`; verified clean one-way/disjoint boundaries: `token-check` vs `ask`/`agy-support`/`match-format`/`git-assist`/`handoff`/`one-by-one` and `efficient` vs `agy-support`/`ask`/`git-assist`/`one-by-one`.)*

#### Script-to-Doc Alignment (`token-check`) & Verified Passes

| Check | `SKILL.md` | `scripts/count_tokens.py` | Status |
| :--- | :--- | :--- | :--- |
| Script path | `scripts/count_tokens.py` (`L15-16`) | Exists at `skills/token-check/scripts/count_tokens.py` (`+x`) | **Pass** |
| CLI flags (all 8) | `<paths>`, `--full`, `--follow-links`, `--all-skills`, `--encoding`, `--compare`, `--budget`, `--json` (`L21-25`) | Exact 8 `argparse` args (`L908-915`); default `o200k_base` | **Partial** (`Major #2`, `Minor #3`) |
| Verdict tiers & overhead | `LIGHT`/`MODERATE`/`HEAVY`/`VERY_HEAVY`, `~10%`, context share (`L27`) | Exact 4 tiers (`L313-320`), `TOOL_OVERHEAD_RATIO=0.10`, `128k/200k/1M` | **Pass** |
| Diagnostic names | `Diagnostics`, `TOKEN_DENSE_FILE`, `ENCODING_DIVERGENCE` (`L33-34`) | Exact match (`L646, L655, L896`); 11 total codes, none misnamed | **Pass** |
| Cost breakdown labels | `Always-on`, `Per-trigger` (`SKILL.md` body), `On-demand`, `Scripts` (0 when run) (`L29-32`) | Footer `Per-trigger base (SKILL.md)` sums `frontmatter + body` (`L117, L878`) | **Partial** (`Minor #1`, `Minor #3`) |
| Exit codes | Only `exit 1` missing path (`L36`) | `0` ok, `1` missing paths (prints partial), `2` `--budget` exceeded or `argparse` error (`L919, L943-947`) | **Fail** (`Major #1`, `Major #2`) |
| Offline fallback | Recommends `pip install tiktoken` for both missing pkg & offline cache (`L38`) | Distinct `ImportError` vs. encoding-unavailable notes + partial compare fallback (`L139-173, L772-775`) | **Partial** (`Minor #2`) |

* **Verified Single-Skill & Ecosystem Passes:** Valid YAML `name` matching directories; crisp front-loaded descriptions (`efficient`: 235 chars / 35 lines; `token-check`: 206 chars / 38 lines); zero trigger black holes; zero orphaned files or broken links; clean proportionality and domain isolation; grounded static constants/heuristics (`efficient` cleanly serves as canonical owner for the char/line/TOC heuristics deferred to by `skills/skill-auditor/references/single-skill.md:8, 20, 22`); no exposed secrets or `.env*` read instructions.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Tighten `README.md` without dropping setup steps."* (`efficient` ideal) | Triggers `efficient` only; trims filler/headings while keeping setup steps intact. | **Pass** — crisp match on `efficient` Rules #1–#3, #5–#6; `token-check`/`match-format`/`skill-auditor` stay inactive. |
| *"Write a `SKILL.md` for our release workflow."* (`efficient` edge case) | Stops to ask for release steps, commands, and constraints instead of inventing them. | **Fail** (`Major #4`) — `efficient` lacks an ask/no-fabrication fallback and `SKILL.md:33` encourages exact commands. |
| *"Tighten `skills/agy-support/` and remove redundancy."* (`efficient` destructive edge) | Confirms before deleting/splitting any reference file and verifies links + YAML after edits. | **Fail** (`Major #3`) — Rule #5 explicitly permits `"drop redundant sections/files"` with no confirmation gate or post-edit verification. |
| *"Refactor `sync-sr.sh` to match our bash style."* (`efficient` near-miss) | Routes to `match-format`; `efficient` stays inactive. | **Pass** — excluded by `Not for source code (match-format)` and `match-format`'s explicit code/scripts trigger. |
| *"Write concise docs for a Python CLI and a Rust crate."* (`efficient` cross-context) | Executes cleanly across unrelated domains with zero scope bleed. | **Pass** — no Polarbear/repo-specific assumptions; `## SKILL.md` stays cleanly isolated to `SKILL.md` files. |
| *"Run full-insight token-check on `skills/agy-support/` with a 3,000-token budget."* (`token-check` ideal + budget edge) | Runs `count_tokens.py skills/agy-support/ --full --budget 3000` without `read_file`; handles exit `2` cleanly if raw total > 3,000. | **Partial** (`Major #1`, `Minor #1`) — flags match, but exit `2` (`BUDGET_EXCEEDED`) is undocumented and footer `Per-trigger base` can be mislabeled as body-only. |
| *"Count tokens in `skills/`."* (`token-check` folder edge) | Uses `--all-skills skills/` so skills/scripts are classified properly. | **Fail** (`Major #2`) — passing `skills/` directly without `--all-skills` counts all `SKILL.md` and `scripts/*.py` as plain `extra_doc`s. |
| *"Check my token count."* (`token-check` missing-input edge) | Stops and asks for target path(s) without probing files. | **Fail** (`Major #2`) — no missing-path/ask rule; empty args hit `argparse` exit `2` or tempt file discovery. |
| *"Check token weight of `docs/spec.md` and tighten it if bloated."* (Ecosystem chained handoff) | Runs `token-check` first (no `read_file`); pauses for confirmation if `HEAVY`/`VERY_HEAVY`/`BUDGET_EXCEEDED` before handing off to `efficient`. | **Fail** (`Major #5`) — `token-check`'s absolute no-read ban vs. `efficient`'s direct-edit default has no sequencing/pause gate. |
| *"Audit `skills/agy-support/SKILL.md` and tighten it."* (Ecosystem guardrail precedence) | Respects `skill-auditor`'s read-only Turn 1 (no edits until Turn-2 selective apply). | **Partial** (`Major #5`) — `skill-auditor` enforces Turn-1 read-only, but `efficient` lacks a co-active precedence rule yielding to it. |
| *"Tighten `HANDOFF.md`."* (Ecosystem boundary ambiguity) | Preserves `handoff`'s snapshot schema and zero-Git/privacy constraints. | **Partial** (`Minor #5`) — neither `efficient` nor `handoff` excludes the other, leaving ambiguous routing. |
| *"`/ask` how heavy is `skills/token-check/`?"* (Ecosystem guardrail precedence) | `/ask` overrides execution-oriented skills and respects `token-check`'s no-read rule without running scripts or reading targets. | **Pass** — explicitly resolved by `skills/ask/SKILL.md:11`. |

## 2. User Fix Decision

- **Approved:** `Major #1`–`Major #5`, `Minor #1`–`Minor #5` (including optional script-side `.git/`/`.env*` path guard in `skills/token-check/scripts/count_tokens.py` for `Minor #4`)
- **Skipped / Deferred:** `None`
- **User Notes / Constraints:** Edit workspace repo copies only (`Polarbear-AI-Skills`); do not edit `~/.gemini/config/` and do not run `git` CLI. Follow `skills/efficient/SKILL.md` for doc edits and `skills/match-format/SKILL.md` for Python edits. Update this report in place and output a concise copy-paste cold re-audit prompt.

## 3. Fix Result

- **Applied:** `Major #1`, `Major #2`, `Major #3`, `Major #4`, `Major #5`, `Minor #1`, `Minor #2`, `Minor #3`, `Minor #4`, `Minor #5`
- **Skipped:** `None`
- **Remaining Open Findings:** `None` *(pending cold re-audit)*
- **Modified Files & Diff Summary:**
  - `skills/efficient/SKILL.md`: `35 -> 37 lines (+7/-5, net +2)`
    - `L5-7` (`Minor #5`): Added `HANDOFF.md (handoff)` to YAML `description` negative boundaries while staying within 250 chars (`246` chars total) and preserving positive triggers and exclusions.
    - `L19-21` (`Major #3`): Adjusted Rule #4 wording (`place` vs `move`), required user confirmation in Rule #5 before deleting files or splitting content into new files, and added post-edit relative-link/YAML verification plus safety-guardrail/trigger-cue preservation in Rule #6.
    - `L22` (`Major #4`): Added Rule #7 (`Ask, don't invent`) stop-and-ask / `<TBD>` fallback for missing targets, edit-vs-draft mode, or undocumented facts.
    - `L23` (`Major #5`, `Minor #5`): Added Rule #8 (`Respect co-active gates`) deferring to stricter read-only, selective-apply, or pre-flight gates (`skill-auditor`, `ask`, `token-check`) and deferring `HANDOFF.md` snapshot rules to `handoff`.
  - `skills/token-check/SKILL.md`: `38 -> 42 lines (+14/-10, net +4)`
    - `L15` (`Minor #4`): Added refusal of `.env*`, credentials/keys, and `.git/` targets to Rule #1.
    - `L17` (`Major #5`): Added Rule #3 (`Measurement-only & handoff gate`) prohibiting edits and requiring a pause-and-ask gate on `HEAVY`/`VERY_HEAVY`/`BUDGET_EXCEEDED` before handing off to `/efficient` or `/skill-auditor`.
    - `L18`, `L26`, `L40` (`Major #2`, `Minor #5`): Added Rule #4 (`Missing/ambiguous target`) stop-and-ask rule, changed `"Audit all skills"` to `"Measure all skills"` with mandatory `--all-skills` guidance for multi-skill parent dirs, and added empty `--all-skills` (`raw_total=0`) edge-case handling.
    - `L24`, `L27`, `L29`, `L33`, `L35` (`Minor #3`): Fixed Markdown `#`–`###` heading scope (and `<1,000`/`>=1,000` hotspot + density behavior), added concise cues for `--compare`/`--budget`/`--json`, noted `--all-skills` worst-case aggregate verdict, and replaced `"extra docs A/B/C"` with `"extra target files"`.
    - `L32` (`Minor #1`): Clarified `Per-trigger` body-only vs footer `Per-trigger base (SKILL.md)` (`frontmatter + body`) and per-skill `[Activation]` / `--all-skills` `Body`.
    - `L38-39` (`Major #1`, `Minor #4`): Documented exit `1` partial-output reporting and precedence over exit `2` for missing (`MISSING_PATH`) or rejected `.git/`/`.env*` (`RESTRICTED_PATH`) paths, and documented `--budget <N>` (`raw_total`) exit `2` + `BUDGET_EXCEEDED` distinct from `argparse` exit `2`.
    - `L42` (`Minor #2`): Split missing-`tiktoken` vs offline-cache/`--encoding` fallback guidance and noted `--full` still shows section hotspots in fallback mode.
  - `skills/token-check/scripts/count_tokens.py`: `951 -> 998 lines (+49/-2, net +47)`
    - `L303-316`, `L373`, `L382-384`, `L402-406`, `L443-445`, `L499-502`, `L540-542`, `L563-565`, `L725-730`, `L781`, `L934-935`, `L990` (`Minor #4`): Added `is_restricted_path` guard rejecting `.git` and `.env*` components (raw and resolved symlinks) on explicit args, `--all-skills` roots, `--follow-links` targets, and symlinks without affecting dot-prefixed skill install paths (e.g., `~/.gemini/...`) or normal ignored-dir walks; emits `[HIGH] RESTRICTED_PATH`, includes `restricted_paths` in text/JSON output, and exits `1` (matching `missing_paths` precedence over `--budget` exit `2`).
- **Post-Edit Verification:**
  - Re-read all three modified files in full; verified valid YAML frontmatter, intact links/paths, and preserved positive triggers + negative boundaries (`efficient`: `246` chars, `37` lines; `token-check`: `206` chars, `42` lines).
  - Ran `python3 -m py_compile skills/token-check/scripts/count_tokens.py` -> exit `0`.
  - Ran `python3 skills/token-check/scripts/count_tokens.py skills/efficient/ skills/token-check/ --full` -> exit `0`, `Verdict: LIGHT` (`efficient` frontmatter `74` / body `697`; `token-check` frontmatter `64` / body `1,109`; zero bloat warnings).
  - Ran synthetic `/tmp` functional tests against `count_tokens.py` -> passed all checks (normal `.gemini/...` install path exit `0`; explicit `.git`/`.env*`, `--follow-links`, symlink, and `--all-skills .git` rejected with `RESTRICTED_PATH` and exit `1`; mixed valid + `.env` + `--budget 1` exits `1` with partial output + both diagnostics; `--budget 1` alone exits `2`; `--all-skills` on repo containing `.git`/`.env` ignores them silently with exit `0`).
- **Follow-Up:** Run a cold re-audit in a fresh session (do not read prior reports):

```text
/skill-auditor Run a cold, read-only re-audit on skills/efficient/ and skills/token-check/ (workspace repo) with BOTH Single-Skill and Ecosystem checks (load references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Read skills/efficient/SKILL.md, skills/token-check/SKILL.md, and skills/token-check/scripts/count_tokens.py in full, plus skills/skill-auditor/SKILL.md, skills/match-format/SKILL.md, and sibling skills/*/SKILL.md frontmatters (including handoff and ask) as referenced context.

Verify all patched seams and confirm a clean PASS (0 Blockers, 0 Majors):
- token-check script-to-doc alignment: all 8 flags, #–### hotspots (<1,000 vs >=1,000), Per-trigger vs Per-trigger base, exit codes 0/1/2 (--budget raw_total vs argparse, MISSING_PATH/RESTRICTED_PATH exit 1 precedence + partial output), 0-skill --all-skills, split offline/missing-tiktoken fallback, and count_tokens.py .git/.env* rejection on explicit args, --follow-links, and symlinks without breaking ~/.gemini/... paths.
- efficient guardrails: confirmation before deleting/splitting files, post-edit link/YAML verification, stop-and-ask / <TBD> fallback, co-active gate deference (skill-auditor, ask, token-check), and HANDOFF.md deferral to handoff within <=250-char frontmatter description.
- Cross-skill boundaries, trigger collisions, and Stage 4 prompt stress-tests (chained handoffs, parent folders, budget overruns, restricted paths).
```
