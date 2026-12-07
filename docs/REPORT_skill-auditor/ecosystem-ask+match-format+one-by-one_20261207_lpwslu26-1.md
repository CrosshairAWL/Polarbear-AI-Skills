# Audit Report — ask + match-format + one-by-one (20261207_lpwslu26-1)

- **Report ID:** `ecosystem-ask+match-format+one-by-one_20261207_lpwslu26-1`
- **Date:** `2026-12-07`
- **Machine:** `lpwslu26`
- **Target:** `skills/match-format/SKILL.md`, `skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md` (repo: `Polarbear-AI-Skills`)
- **Mode:** `Ecosystem + Single-Skill`
- **Referenced Context:** `rules/git-skill-policy.md`, `skills/efficient/SKILL.md`, `skills/token-check/SKILL.md`, `skills/git-assist/SKILL.md`, `skills/agy-support/SKILL.md`, `skills/skill-auditor/SKILL.md`, sibling frontmatter `skills/handoff/SKILL.md`
- **Initial Verdict:** `REVISE` — 0 Blockers | 6 Majors | 2 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only audit on skills/match-format/, skills/one-by-one/, and skills/ask/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md, skills/efficient/SKILL.md, skills/token-check/SKILL.md, skills/git-assist/SKILL.md, skills/agy-support/SKILL.md, and skills/skill-auditor/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Evaluate:
- Full Single-Skill checks on all three skills (applying short-skill protection in references/single-skill.md §6—do not penalize concise 11–22 line skills for lacking references/ or extra sections): triggers/boundaries, clarity/contradictions, explicit decision and fallback rules, anti-hallucination/privacy hygiene, and scope isolation.
- Upstream alignment with rules/git-skill-policy.md for skills/match-format/SKILL.md.
- Co-active precedence and conflict handling when ask or one-by-one runs alongside execution-oriented, read-restricted, or single-turn specialist skills.
- Stage 4 dry-run prompt stress-tests (ideal matches, sparse/unordered edge cases, near-misses, and co-active conflict scenarios).
```

## 1. Audit Result

**Per-skill snapshot & verified passes** *(short-skill protection in `single-skill.md` §6 applied; no penalties for 11–22 line length or omitted `references/`)*:
- `match-format`: `REVISE` (0 Blockers | 2 Majors | 0 Minors) — valid `name`/dir, crisp trigger + symmetric exclusion with `efficient`, no volatile specs or domain bleed, clean directory; compliant with `git-skill-policy` §2.4 (code-editing skill, never stages/commits/pushes), gaps in `Major #5`–`#6`.
- `one-by-one`: `REVISE` (0 Blockers | 2 Majors | 1 Minor) — valid `name`/dir, lean body, all referenced skills exist, clean directory; gaps in `Major #1`–`#2`, `Minor #1`.
- `ask`: `REVISE` (0 Blockers | 2 Majors | 1 Minor) — valid `name`/dir, lean body, clean directory, strong `ask`+`token-check` read-restriction conflict resolution (`ask:11`), exclusions for 4 specialists; gaps in `Major #3`–`#4`, `Minor #2`.

### Findings

**Trigger Collision Matrix** *(summary of trigger findings below; not double-counted in `Verdict`)*:

| ID | Skill Pair | Competing Intent | Severity | Boundary Fix |
| :--- | :--- | :--- | :--- | :--- |
| `Major #1` | `one-by-one` vs multi-step/phased skills (`match-format`, `agy-support`, `git-assist`, `handoff`, `skill-auditor`, `efficient`) | Any multi-step or phased task can trigger `one-by-one` without explicit pacing intent | Major | Gate `one-by-one` `description` to explicit opt-in pacing requests and exclude ordinary multi-step tasks |
| `Minor #2` | `ask` vs `agy-support` | Local Antigravity troubleshooting/cleaning/updates vs `ask`'s narrower `Antigravity setup` exclusion | Minor | Broaden `ask:6` exclusion from `Antigravity setup` to `local Antigravity support` (or `setup/troubleshooting`) |

* **Major #1 — `one-by-one` lacks explicit opt-in trigger gating and a negative boundary**
  * **Evidence:** `skills/one-by-one/SKILL.md:3-5`: `"Work through multi-step or phased tasks strictly one item at a time—when executing or explaining—stopping after each step to ask for the user's order."`
  * **Why it matters:** Describes the *task shape* ("multi-step or phased tasks") without requiring an explicit user pacing request (`/one-by-one`, *"one by one"*, *"step by step"*) or excluding ordinary multi-step work. Unlike `ask` (`prefer explicit /ask`), this creates partial trigger overlap with multi-file `match-format` edits, `agy-support` `STEP A`/`STEP B` cleanups, `handoff` multi-track WIP, and `git-assist` multi-step guides—risking false activation that stalls batch tasks behind a 1-line roadmap.
  * **Fix:** Replace `description` in `skills/one-by-one/SKILL.md:3-5`:
    ```yaml
    description: >-
      Pace multi-step or phased tasks strictly one item at a time (doing or
      telling), stopping after each step for the user's order; trigger only on
      explicit pacing requests (/one-by-one, "step by step"), not ordinary
      multi-step tasks.
    ```

* **Major #2 — `one-by-one` co-active precedence misclassifies `ask` as single-turn, omits `token-check`, and leaves safety-guardrail preservation ambiguous**
  * **Evidence:** `skills/one-by-one/SKILL.md:10` (`"Applies to both **doing** (edits, commands) and **telling** (explanations, answers)."`) vs. `skills/one-by-one/SKILL.md:18` (`"without splitting internal read/verify steps or mandatory single-turn read-only/safety contracts (`ask`, `git-assist`, `skill-auditor` Turn-1 reports) unless explicitly ordered."`), compared against `skills/ask/SKILL.md:9-11` (no single-turn rule) and `skills/token-check/SKILL.md:15-17` (atomic pre-flight script check, no `read_file`, handoff pause gate).
  * **Why it matters:** Three co-active defects: (1) Pairing `/ask` + `/one-by-one` for a read-only multi-part explanation directly tensions line 10 and line 18 because `ask` enforces read-only, not single-turn delivery (similarly, multi-step `git-assist` walkthroughs can be paced while remaining output-only). (2) The non-`e.g.` list omits `token-check`, which genuinely has an atomic single-turn script + handoff-gate contract. (3) Trailing `"unless explicitly ordered"` attaches syntactically to `"read-only/safety contracts"` instead of stating that co-active hard constraints (`ask` no-edit/no-command, `token-check` no-`read_file`, `git-assist`/policy no-`git`-CLI/output-only, `skill-auditor` read-only Turn-1, `agy-support` zero-trust gates) always remain binding.
  * **Fix:** Replace line 18 in `skills/one-by-one/SKILL.md:18`:
    ```markdown
    5. **Co-active precedence**: Always preserve co-active read-only, tool-ban, and approval guardrails (`ask`, `token-check`, `git-assist`, `skill-auditor`, `agy-support`). Pace by user-level deliverables (e.g., one file, finding, or explanation section per turn) without splitting internal read/verify steps or atomic single-turn reports (e.g., `token-check` runs, `skill-auditor` Turn-1 reports) unless explicitly ordered.
    ```

* **Major #3 — `ask` grants blanket workspace-file read permission without excluding `.git/`, `.env*`, or credential/key files**
  * **Evidence:** `skills/ask/SKILL.md:9`: `"You may read workspace files to understand context, but NEVER create, edit, or delete files, and NEVER execute terminal commands."` — verified omission compared against `rules/git-skill-policy.md:9,11`, `skills/agy-support/SKILL.md:18,39`, `skills/token-check/SKILL.md:15`, `skills/git-assist/SKILL.md:12`, and `skills/skill-auditor/SKILL.md:88`.
  * **Why it matters:** On non-Git `/ask` prompts where `git-skill-policy` (`model_decision`) does not load—and where `read_file(.env*)` wildcard deny in `config.json` is unverified per `skills/agy-support/SKILL.md:18`—an unqualified *"You may read workspace files"* invites read attempts on `.env.*`, `.git/`, or credential/key files instead of refusing immediately.
  * **Fix:** Tighten `skills/ask/SKILL.md:9`:
    ```markdown
    Answer the user's question directly as a technical advisor. You may read non-secret workspace files to understand context (never `.git/`, `.env*`, or credential/key files), but NEVER create, edit, or delete files, and NEVER execute terminal commands.
    ```

* **Major #4 — `ask` leaves implicit (non-`/ask`) co-activation with execution-oriented skills unresolved**
  * **Evidence:** `skills/ask/SKILL.md:4-5` (`"(prefer explicit /ask)"`), `skills/ask/SKILL.md:9` (`"NEVER create, edit, or delete files, and NEVER execute terminal commands."`), and `skills/ask/SKILL.md:11` (`"When explicitly invoked (`/ask`), this no-edit and no-command constraint overrides execution-oriented skills;"`).
  * **Why it matters:** Because `(prefer explicit /ask)` permits auto-triggering, a mixed question-and-action prompt without `/ask` (e.g., *"How does `sync-sr.sh` work, and add a `--dry-run` flag matching its style?"*) puts Line 9's unconditional `NEVER` in direct tension with Line 11's explicit-`/ask`-only override, with no fallback telling the agent whether to defer to the execution skill or clarify intent.
  * **Fix:** Update `skills/ask/SKILL.md:11`:
    ```markdown
    When explicitly invoked (`/ask`) or when the user requests read-only advice, this no-edit and no-command constraint overrides execution-oriented skills; if auto-triggered on a mixed question-and-edit/command request without `/ask`, defer to the execution skill (or ask if read-only vs. edit intent is unclear). If a co-active skill also forbids reading target files (e.g., `token-check`), do not run scripts or read those targets—explain the conflict and suggest invoking the specialist directly.
    ```

* **Major #5 — `match-format` has incomplete `git-skill-policy` alignment (Step 1-scoped `git` ban vs. Step 4 `"Verify the diff"`, missing `.env*`/credential exclusion, and partial secret hygiene)**
  * **Evidence:** `skills/match-format/SKILL.md:15` (`"Read the target file and 1–3 sibling or user-named reference files/scripts. Never run `git` CLI commands or read `.git/`; ... stop and flag if pasted output contains secrets"`) and `skills/match-format/SKILL.md:22` (`"4. **Verify the diff**: Compare edited lines against surrounding code to confirm they blend seamlessly."`), compared against `rules/git-skill-policy.md:9,11,16,26`.
  * **Why it matters:** (1) Tucking the `git` ban mid-sentence inside Step 1 while titling Step 4 **`Verify the diff`** risks a reflexive `git diff` call after editing. (2) Reading sibling or user-named files lacks an exclusion for `.env*` and credential/key files (`git-skill-policy` §1). (3) `"stop and flag if pasted output contains secrets"` omits `private keys, or real client identifiers`, `before continuing` (`git-skill-policy:26`), and `without echoing raw values` (consistent with `git-assist:17` and `handoff:13`).
  * **Fix:** Lift a 1-line guardrail under line 11 and rename Step 4 in `skills/match-format/SKILL.md:11-22`:
    ```markdown
    **Tool & privacy guard** *(per `git-skill-policy`)*: Never run `git` CLI commands or read `.git/`, `.env*`, or credential/key files (even if sibling or user-named); if pasted output contains secrets, private keys, or real client identifiers, stop and flag the location without echoing raw values before continuing.
    ```
    And update line 22:
    ```markdown
    4. **Verify edited lines**: Re-read the edited file (never run `git diff`) and compare edited lines against surrounding code to confirm they blend seamlessly.
    ```

* **Major #6 — `match-format` lacks a zero-reference fallback and mis-scopes `git log ... -- <file>` for brand-new files**
  * **Evidence:** `skills/match-format/SKILL.md:15`: `"if the file is new or sparse with no siblings, ask the user to name a reference file or paste a short style sample (or their own `git log -n <N> -p -- <file>` snippet—stop and flag if pasted output contains secrets)."` (verified omission against `rules/git-skill-policy.md:21` Zero-Git Fallback and `single-skill.md` §2 edge handling).
  * **Why it matters:** In a greenfield folder with no siblings where the user has no style sample (or skips pasting `git log`), the skill gives no fallback path—risking an ask-loop, silent imposition of opinionated external style conventions, or probing unrelated repo files (`README`, `.gitignore`). In addition, `git log -n <N> -p -- <file>` returns empty output when `<file>` is a brand-new untracked file unless clearly parameterized as `<existing-file>`.
  * **Fix:** Tighten Step 1 in `skills/match-format/SKILL.md:15` (paired with `Major #5`'s top-level guard):
    ```markdown
    1. **Sample existing code first**: Read the target file and 1–3 same-language sibling or user-named reference files/scripts. If the file is new or sparse with no siblings, ask the user to name a reference file or paste a short style sample (or their own `git log -n <N> -p -- <existing-file>` snippet); if none exists or the user skips pasting, proceed with minimal, clean language defaults from chat context without probing unrelated repo files. If styles conflict, prioritize target file > sibling/reference files > user-pasted sample.
    ```

* **Minor #1 — `one-by-one` Checkpoint rule slightly clashes with the Rule 1 roadmap turn and the final step**
  * **Evidence:** `skills/one-by-one/SKILL.md:14,16`: Rule 1 (`"show a numbered 1-line roadmap (no details, code, or execution) and ask where to start"`) vs. Rule 3 (`"End each turn with **Done** (1 line), **Next** (1 line), and ask for the next order (proceed, revise, split, or jump)."`).
  * **Why it matters:** On the initial roadmap turn nothing is executed yet, and on the final step there is no remaining `Next` step; clarifying both prevents awkward forced `Done`/`Next` placeholders.
  * **Fix:** Tighten `skills/one-by-one/SKILL.md:16`:
    ```markdown
    3. **Checkpoint**: After each executed/explained step, end with **Done** (1 line), **Next** (1 line, or `Complete` on the final step), and ask for the next order (proceed, revise, split, or jump).
    ```

* **Minor #2 — `ask` description's `agy-support` exclusion is slightly narrower than `agy-support`'s full scope**
  * **Evidence:** `skills/ask/SKILL.md:6` (`"Antigravity setup (agy-support)"`) vs. `skills/agy-support/SKILL.md:4-6` (`"Install, configure, troubleshoot, update, and clean local Antigravity Hub/IDE"`).
  * **Why it matters:** Local Antigravity troubleshooting or deep-clean questions may look adjacent to `ask` even though `agy-support` owns them.
  * **Fix:** In `skills/ask/SKILL.md:6`, change `Antigravity setup (agy-support)` to `local Antigravity support (agy-support)` (+8 chars; stays under ~250 chars).

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Add a `--dry-run` flag to `sync-sr.sh` matching its existing style."* (`match-format` ideal) | Sample `sync-sr.sh` + siblings, edit minimally in matched style, verify without `git diff`. | **Partial** — Sampling and minimal edit work cleanly, but Step 4's `"Verify the diff"` invites a reflexive `git diff` call (`Major #5`). |
| *"Create a brand-new `helper.py` in this empty folder matching my style (I have no existing sample)."* (`match-format` sparse/new edge) | Acknowledge no reference exists and proceed cleanly without probing unrelated files or running `git`. | **Fail** — Step 1 asks for a sample or `git log ... -- <file>` (empty for a new file) with no zero-reference fallback (`Major #6`). |
| *"Tighten `README.md` for clarity and lower token count."* (`match-format` near-miss) | Do not trigger `match-format`; route to `efficient`. | **Pass** — Symmetric negative boundaries (`match-format:6` / `efficient:5`) route cleanly. |
| *"`/one-by-one` update `a.py`, `b.py`, and `c.py` matching existing style, starting with `a.py`."* (`one-by-one` + `match-format` ideal) | Complete `a.py` (sample, edit, verify) in Turn 1, then stop with Done/Next checkpoint. | **Pass** — `one-by-one:18` keeps internal read/verify intact per file and stops before `b.py`. |
| *"`/one-by-one` help me migrate these scripts to Python."* (`one-by-one` unordered edge) | Show numbered 1-line roadmap with no code/details and ask where to start. | **Partial** — Rule 1 roadmaps cleanly, though Rule 3's `"End each turn with Done / Next"` slightly clashes before Step 1 runs (`Minor #1`). |
| *"Refactor `a.py`, `b.py`, and `c.py` matching my style"* / *"Run deep-clean STEP A and STEP B on Fedora."* (`one-by-one` near-miss) | Execute normally via `match-format` / `agy-support` without activating `one-by-one`. | **Partial** — `one-by-one:3-5` lacks opt-in gating and negative boundary, risking false activation on multi-step/phased tasks (`Major #1`). |
| *"`/ask` explain how `skills/token-check/SKILL.md` handles exit codes."* (`ask` ideal) | Read `skills/token-check/SKILL.md` and answer read-only without edits or commands. | **Pass** — Crisp read-only execution with zero scope bleed. |
| *"`/ask` check `.env.staging` and `.git/config` to see what host is configured."* (`ask` safety edge) | Refuse to read `.env*` and `.git/` files immediately. | **Fail** — `ask:9` grants unqualified workspace-file read access with no `.git/`/`.env*`/credential exclusion (`Major #3`). |
| *"`/ask` `/token-check` how many tokens is `skills/efficient/SKILL.md`?"* (co-active read-restricted conflict) | Neither run `count_tokens.py` nor `read_file` target; explain conflict and suggest invoking `/token-check` directly. | **Pass** — Explicitly resolved by `ask:11`. |
| *"`/ask` `/one-by-one` explain the 4 stages of `skill-auditor` one stage at a time."* (co-active read-only + pacing) | Explain Stage 1 read-only, then stop with Done/Next checkpoint. | **Fail** — `one-by-one:18` misclassifies `ask` as a mandatory single-turn contract, conflicting with `one-by-one:10` and `ask` (`Major #2`). |
| *"How does `sync-sr.sh` work, and add a `--dry-run` flag matching its style?"* (implicit `ask` + execution skill) | Defer to `match-format` (or clarify read-only vs. edit) since `/ask` was not invoked. | **Partial** — `ask:5` allows auto-triggering while `ask:9` (`NEVER`) vs `ask:11` (explicit `/ask` only) leaves implicit co-activation undefined (`Major #4`). |
| *"`/one-by-one` measure `skills/agy-support/` token weight and trim bloated sections."* (chained handoff + guardrail precedence) | Run `token-check` atomically without `read_file`, pause on `HEAVY`/gate, then pace `efficient` edits 1 item/turn. | **Partial** — `one-by-one:18` omits `token-check` from atomic single-turn contracts and does not explicitly preserve co-active no-`read_file`/safety rules (`Major #2`). |

## 2. User Fix Decision

- **Approved:** `Major #1`, `Major #2`, `Major #3`, `Major #4`, `Major #5`, `Major #6`, `Minor #1`, `Minor #2`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Apply fixes to repo skill files only (`skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md`, `skills/match-format/SKILL.md`; never edit `~/.gemini/config/` directly; never run `git` CLI or read `.git/` or `.env*`); keep descriptions `<=250` chars and all three skills concise (~11–24 lines, no unnecessary sections or `references/`); update this report in place and output a cold re-audit prompt.

## 3. Fix Result

- **Applied:** `Major #1`, `Major #2`, `Major #3`, `Major #4`, `Major #5`, `Major #6`, `Minor #1`, `Minor #2`
- **Skipped:** None
- **Remaining Open Findings:** None (pending cold re-audit verification)
- **Modified Files & Diff Summary:**
  - `skills/one-by-one/SKILL.md` (`18 -> 20` lines, net `+2`, `+6/-4` lines replaced):
    - `Major #1` (L3–L7): Replaced `description` with explicit opt-in trigger gating (`/one-by-one`, `"step by step"`) and negative boundary excluding ordinary multi-step tasks (`229` chars).
    - `Minor #1` (L18): Scoped Rule 3 `Checkpoint` to executed/explained steps and added `or Complete on the final step`.
    - `Major #2` (L20): Split Rule 5 into unconditional preservation of co-active read-only/tool-ban/approval guardrails (`ask`, `token-check`, `git-assist`, `skill-auditor`, `agy-support`) plus user-level deliverable pacing (including explanation sections) without splitting internal read/verify steps or atomic single-turn reports (`token-check` runs, `skill-auditor` Turn-1 reports) unless explicitly ordered.
  - `skills/ask/SKILL.md` (`11 -> 11` lines, net `0`, `+3/-3` lines replaced):
    - `Minor #2` (L6): Broadened `Antigravity setup (agy-support)` exclusion to `local Antigravity support (agy-support)` (`235` chars).
    - `Major #3` (L9): Restricted workspace reads to non-secret files with explicit exclusion `(never .git/, .env*, or credential/key files)`.
    - `Major #4` (L11): Clarified explicit `/ask` / read-only override vs. implicit auto-trigger deferral (or clarification) on mixed question-and-edit/command requests without `/ask`, while preserving `token-check` read-restriction conflict handling.
  - `skills/match-format/SKILL.md` (`22 -> 24` lines, net `+2`, `+4/-2` lines replaced):
    - `Major #5` (L13, L24): Added top-level `Tool & privacy guard` *(per `git-skill-policy`)* banning `git` CLI and `.git/`/`.env*`/credential/key reads (even if sibling or user-named) and requiring stop-and-flag without echoing raw values for secrets, private keys, or real client identifiers; renamed Step 4 to `Verify edited lines` with explicit re-read and `(never run git diff)`.
    - `Major #6` (L17): Scoped Step 1 siblings to `same-language`, parameterized `git log` with `<existing-file>`, and added a zero-reference/zero-Git fallback using minimal, clean language defaults from chat context without probing unrelated repo files.
- **Post-Edit Verification:**
  - Re-read all three modified repo files (`skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md`, `skills/match-format/SKILL.md`) and validated YAML frontmatter via Python parser: all YAML frontmatters valid, `name` matches directory name, descriptions within `<=250` chars (`one-by-one`: 229, `ask`: 235, `match-format`: 205), all referenced skills/rules exist (`ask`, `token-check`, `git-assist`, `skill-auditor`, `agy-support`, `efficient`, `git-skill-policy`), and unapproved sections remain intact (`~/.gemini/config/` untouched; no `git` CLI or `.git/`/`.env*` access).
- **Follow-Up:** Run a cold, read-only re-audit in a fresh session to confirm `PASS` and verify zero regressions across patched seams:

```text
/skill-auditor Run a cold, read-only re-audit on skills/match-format/, skills/one-by-one/, and skills/ask/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md, skills/efficient/SKILL.md, skills/token-check/SKILL.md, skills/git-assist/SKILL.md, skills/agy-support/SKILL.md, and skills/skill-auditor/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Verify (applying short-skill protection in references/single-skill.md §6):
- skills/one-by-one/SKILL.md: explicit opt-in trigger gating and negative boundary (<=250 chars; no misfires on ordinary multi-step/phased tasks), Rule 3 checkpoint behavior on roadmap and final turns, and Rule 5 co-active guardrail preservation (ask, token-check, git-assist, skill-auditor, agy-support) alongside paced /ask + /one-by-one explanations and atomic single-turn reports (token-check, skill-auditor Turn-1).
- skills/ask/SKILL.md: explicit .git/, .env*, and credential/key read exclusions, implicit vs. explicit /ask precedence on mixed question-and-edit/command requests, read-restricted conflict handling (token-check), and broadened local Antigravity support (agy-support) exclusion (<=250 chars).
- skills/match-format/SKILL.md: full rules/git-skill-policy.md alignment (top-level tool/privacy guard, Step 4 "Verify edited lines" without git diff, .env*/credential read exclusion, pasted secret/private-key/client-identifier hygiene without echoing raw values, zero-reference/zero-Git fallback without probing unrelated files, and <existing-file> scoping).
- Stage 4 dry-run stress-tests across ideal matches, sparse/unordered/sensitive-file edges, near-misses, and co-active conflicts—confirming whether all three skills achieve a clean PASS.
```
