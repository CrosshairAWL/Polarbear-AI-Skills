# Audit Report — Polarbear-AI-Skills Ecosystem (20261207_fedorapc-1)

- **Report ID:** `ecosystem-polarbear-ai-skills_20261207_fedorapc-1`
- **Date:** 2026-12-07
- **Machine:** `fedorapc`
- **Target:** Repo `Polarbear-AI-Skills` (`skills/agy-support/`, `skills/ask/`, `skills/efficient/`, `skills/git-assist/`, `skills/handoff/`, `skills/match-format/`, `skills/one-by-one/`, `skills/token-check/`)
- **Mode:** `Ecosystem` (cross-skill checks only; no per-skill deep dives)
- **Referenced Context:** `skills/skill-auditor/SKILL.md`, `rules/git-skill-policy.md`
- **Initial Verdict:** `FAIL` — 4 Blockers | 5 Majors | 2 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only Ecosystem Mode audit (cross-skill checks only — do not run per-skill deep dives) across these 8 skills in this repo:
- skills/agy-support/
- skills/ask/
- skills/efficient/
- skills/git-assist/
- skills/handoff/
- skills/match-format/
- skills/one-by-one/
- skills/token-check/

Load skills/skill-auditor/SKILL.md (already PASS) and rules/git-skill-policy.md read-only as referenced context for sibling boundaries and upstream rule compliance (do not audit skills/skill-auditor/ as a target, and do not read ~/.skill-auditor-report/).

Read target SKILL.md files and directory listings first (load bundled references/ or scripts/ only on demand to verify duplication, dependencies, or conflicts). Evaluate:
- Trigger collisions, umbrella dominance, and symmetric negative boundaries (including against skills/skill-auditor/SKILL.md), with a Trigger Collision Matrix if any collisions are found.
- Duplicated specs/policies and single-source-of-truth drift.
- Orphaned or broken dependencies and repo/layout consistency across skills/*/.
- Rule and guardrail conflicts, including upstream rules/git-skill-policy.md compliance and co-active default compatibility.
- Cross-skill prompt stress-tests (routing, boundary ambiguity, chained handoffs, guardrail precedence).
```

## 1. Audit Result

### Findings

#### Trigger Collision Matrix

| ID | Skill Pair | Competing Intent | Severity | Boundary Fix |
| :--- | :--- | :--- | :--- | :--- |
| `Blocker #3` | `agy-support` vs `efficient`, `skill-auditor` *(ref)*, `token-check` | Umbrella catch-all on Antigravity `"rules, skills, model efficiency"` (writing/auditing `SKILL.md` & flagging token bloat) | Blocker | Restrict `agy-support` to platform setup/config/maintenance; exclude `efficient`, `skill-auditor`, `token-check`. |
| `Blocker #4` | `efficient` vs `skill-auditor` *(ref)* | Auditing/reviewing `SKILL.md` frontmatter/body for bloat (`efficient` edits on `"audit"` vs `skill-auditor` read-only) | Blocker | Remove `"auditing"`/`"audit"` from `efficient`; add exclusion pointing to `skill-auditor`. |
| `Major #1` | `token-check` vs `skill-auditor` *(ref)* | Auditing skill context bloat (`token-check` uses `"audit doc/skill weight"` without excluding `skill-auditor`) | Major | Rephrase `token-check` to `"measure/budget"` and exclude `skill-auditor`. |
| `Major #1` | `efficient` vs `token-check` | Auditing docs/skills for token bloat (one-sided: `token-check` excludes `efficient`, not vice versa) | Major | Add `not for pre-flight token counts (token-check)` to `efficient`. |
| `Major #2` | `ask` vs `token-check`, `agy-support`, `git-assist`, `skill-auditor` *(ref)* | Unscoped conversational Q&A overlaps question-phrased specialist prompts (and deadlocks with `token-check`) | Major | Scope `ask` to general read-only Q&A / explicit `/ask`; defer specialist domains and define precedence. |
| `Minor #2` | `efficient` vs `match-format` | Hybrid code-in-docs edits (`efficient` says `not for source code` without naming `match-format`; `match-format` has no doc exclusion) | Minor | Reference `match-format` in `efficient` and exclude prose/Markdown docs (`efficient`) in `match-format`. |

* **[Blocker] #1 — `handoff` violates `rules/git-skill-policy.md` by instructing agent `git` CLI execution**
  * **Evidence:** `rules/git-skill-policy.md:3` explicitly scopes the rule to `HANDOFF.md`, and `rules/git-skill-policy.md:11-26` bans all agent `git` CLI calls while requiring 4 patterns + privacy hygiene. Yet `skills/handoff/SKILL.md:14` states ``In Git repos, run `git status` and `git log -n 5 --oneline` only (never mutating Git commands).`` and `skills/handoff/SKILL.md:37` states ``Read `HANDOFF.md` (report if missing) and check `git status`.`` Verified omissions: no Explicit Tool Ban, no User-Supplied Input Contract, no Zero-Git Fallback (leaving `Branch: <branch>` at `skills/handoff/SKILL.md:25` ungrounded), and no pasted-output secret-flagging / `git remote -v` ban.
  * **Why it matters:** Instructs the agent to execute banned `git` commands that fail under global `.git` deny / zero-trust rules, omits the safe user-pasted & zero-Git fallback workflow, and invites `<branch>` hallucination when Git output is unavailable.
  * **Fix:** Add an explicit tool ban and privacy hygiene block, and replace lines 14, 25, and 37 with the `rules/git-skill-policy.md` contract:
    ```markdown
    **No Git CLI & privacy hygiene**: Never run `git` commands, read `.git/`, or probe unmentioned repo files. Never ask for `git remote -v`, `.git/config`, tokens, or internal URLs; if pasted output contains secrets, private keys, or real client identifiers, stop and flag it first. Never stage, commit, tag, or push changes.
    ```
    In **Save / Update** Step 1 & **Resume** Step 1, ask the user to paste `git status -s && git log -n 5 --oneline` only if Git context is needed and missing; include a **Zero-Git fallback** using only the conversation and user-named files (omitting `| Branch: <branch>` unless supplied), and confirm whether `HANDOFF.md` should be updated via approval-gated file write or returned as copy-paste Markdown per Pattern 4.

* **[Blocker] #2 — `match-format` violates `rules/git-skill-policy.md` by instructing `git log -p` execution**
  * **Evidence:** `skills/match-format/SKILL.md:15`: ``1. **Sample existing code first**: Read the target file and 1–3 sibling files/scripts (or recent `git log -p` if new or sparse). If styles conflict, prioritize target file > sibling files > `git log -p`.`` Direct contradiction with `rules/git-skill-policy.md:11` (`Never attempt to read .git/ or execute git commands (... git log ...) through agent tools`) and `skills/agy-support/SKILL.md:23,42`. Verified omission: no tool ban or user-supplied/zero-Git fallback.
  * **Why it matters:** On any new or sparse file/script, Step 1 drives the agent to run `git log -p`, violating the hard no-`git`-CLI rule and triggering sandbox/approval failures.
  * **Fix:** Replace `skills/match-format/SKILL.md:15` with:
    ```markdown
    1. **Sample existing code first**: Read the target file and 1–3 sibling or user-named reference files/scripts. Never run `git` CLI commands or read `.git/`; if the file is new/sparse with no siblings, ask the user to name a reference file or paste a short style sample (or their own `git log -p` snippet—stop and flag if pasted output contains secrets). If styles conflict, prioritize target file > sibling/reference files > user-pasted sample.
    ```

* **[Blocker] #3 — `agy-support` umbrella dominance swallows `efficient`, `skill-auditor`, and `token-check`**
  * **Evidence:** `skills/agy-support/SKILL.md:3`: `"Support configuring, troubleshooting, updating, cleaning, and designing workflows, rules, or skills for Google Antigravity Hub and Antigravity IDE across Fedora KDE 44 and Windows 11. Use whenever the user asks about Antigravity setup, permissions, extensions, agents, rules, skills, model efficiency, or maintenance."` Reinforced in body at `skills/agy-support/SKILL.md:13` (`Writing, structuring, or auditing Antigravity rules ... and SKILL.md files`), `skills/agy-support/SKILL.md:15` (`token/model usage`), and `skills/agy-support/SKILL.md:37` (`Flag token bloat in rules/skills`). Verified omission: zero negative boundaries in frontmatter.
  * **Why it matters:** Every skill and rule in this repo belongs to Antigravity, so `"whenever the user asks about ... rules, skills, model efficiency"` swallows narrower specialists—causing misroutes or bypassing `token-check`'s no-`read_file` contract and `skill-auditor`'s read-only 4-stage pipeline.
  * **Fix:** Narrow `skills/agy-support/SKILL.md:3` and redirect body bullets (`lines 13, 37`) to specialist siblings:
    ```yaml
    description: >-
      Configure, troubleshoot, update, and clean Google Antigravity Hub and IDE
      on Fedora KDE and Windows 11 (permissions, extensions, launchers, model
      tiering). Not for writing/trimming docs or skills (efficient), auditing
      SKILL.md files (skill-auditor), or counting tokens (token-check).
    ```

* **[Blocker] #4 — `efficient` vs `skill-auditor` direct trigger collision and edit-vs-read-only conflict on `"audit"`**
  * **Evidence:** `skills/efficient/SKILL.md:3-6`: `"Write, review, or tighten non-code docs (SKILL.md, README.md, rules, guides) for clarity and minimal token bloat. Use when authoring, auditing, or trimming docs or skills (frontmatter and body); not for source code."` And `skills/efficient/SKILL.md:19`: `"restructure, merge, or drop redundant sections/files when asked to tighten, audit, or rewrite."` Directly collides with referenced `skills/skill-auditor/SKILL.md:3-7` (`Audit SKILL.md files/drafts ... for ... bloat ... (read-only by default). Not for rewriting docs (efficient)...`) and its Turn-1 read-only guardrail (`skills/skill-auditor/SKILL.md:83-84`). Verified omission: `efficient` declares no exclusion for `skill-auditor`.
  * **Why it matters:** A prompt like `"Audit this SKILL.md for bloat"` matches both skills verbatim. If `efficient` triggers or co-activates, line 19 authorizes restructuring/dropping sections or files during an audit, breaking `skill-auditor`'s strict read-only default.
  * **Fix:** Remove `"auditing"` from `skills/efficient/SKILL.md:5` and `"audit"` from `skills/efficient/SKILL.md:19`, and update the description with symmetric exclusions (coordinated with Major #1 and Minor #2):
    ```yaml
    description: >-
      Write, rewrite, or tighten non-code docs (SKILL.md, README.md, rules,
      guides) for clarity and minimal token bloat. Not for source code
      (match-format), read-only SKILL.md audits (skill-auditor), or pre-flight
      token counts (token-check).
    ```

* **[Major] #1 — Asymmetric negative boundaries & handoff gap across `token-check` -> `skill-auditor` -> `efficient`**
  * **Evidence:** `skills/skill-auditor/SKILL.md:6-7` excludes `token-check`, and `skills/token-check/SKILL.md:6` excludes `efficient`—but `skills/token-check/SKILL.md:5-6` (`Use to budget or audit doc/skill weight; not for rewriting docs (use efficient).`) omits `skill-auditor`, and `skills/efficient/SKILL.md:3-6` omits `token-check`. At `skills/token-check/SKILL.md:34`, bloat handoff mentions only `/efficient`, omitting `/skill-auditor`.
  * **Why it matters:** `"audit doc/skill weight"` overlaps `skill-auditor` on bloat audits, while `efficient`'s missing exclusion lets it read target files directly instead of routing pre-flight measurement to `token-check`.
  * **Fix:** Update `skills/token-check/SKILL.md:5-6` to `"Use to measure or budget doc/skill weight; not for rewriting docs (efficient) or structural/trigger SKILL.md audits (skill-auditor)."` At line 34, add `/skill-auditor` as the handoff for structural/trigger/conflict audits alongside `/efficient` for prose trimming. (And exclude `token-check` in `efficient` per Blocker #4.)

* **[Major] #2 — Unscoped `ask` trigger overlaps specialist Q&A and deadlocks when co-active with `token-check`**
  * **Evidence:** `skills/ask/SKILL.md:3` (`Answer questions conversationally without editing files or running commands.`) has no scope limit, negative boundaries, or precedence rule. `skills/ask/SKILL.md:5` allows `read workspace files` and forbids `NEVER execute terminal commands`, whereas `skills/token-check/SKILL.md:15,21` forbids `Never read_file targets` and requires running `python3 <skill-dir>/scripts/count_tokens.py`. Also overlaps question-phrased prompts for `skills/agy-support/SKILL.md:3` (`asks about Antigravity...`), `skills/git-assist/SKILL.md:26` (`asks a general Git question`), and `skills/skill-auditor/SKILL.md:4-6`.
  * **Why it matters:** Question-shaped requests can misfire into generic `ask`, bypassing specialist workflows; if `ask` and `token-check` co-activate (e.g., `"How many tokens is skills/agy-support?"`), their rules leave zero permitted tool actions (`no commands` + `no read_file`).
  * **Fix:** Scope `skills/ask/SKILL.md:3` to general read-only technical Q&A / explicit `/ask` (`Not for token counting (token-check), Git workflows (git-assist), Antigravity config (agy-support), or SKILL.md audits (skill-auditor).`) and add a 1-line precedence clause to line 5: when explicitly invoked via `/ask`, its no-edit/no-command ban wins—do not run scripts or violate another active skill's `no read_file` rule; instead explain and suggest invoking the specialist (e.g., `/token-check`).

* **[Major] #3 — `rules/git-skill-policy.md` duplicated verbatim inside `agy-support` instead of referencing the canonical rule**
  * **Evidence:** `skills/agy-support/references/01_agy-preferred-settings.md:57-85` copy-pastes all 26 lines of `rules/git-skill-policy.md:1-26` verbatim. Additionally, `skills/agy-support/SKILL.md:23` restates the Git policy summary without citing `rules/git-skill-policy.md` as the single canonical owner. *(Note: `skills/git-assist/SKILL.md` is compliant and not flagged here because `rules/git-skill-policy.md:14-22` mandates stating those patterns inside Git workflow skills.)*
  * **Why it matters:** Any update to `rules/git-skill-policy.md` creates silent policy drift across `agy-support`, while adding ~29 redundant lines (~35% of `01_agy-preferred-settings.md`) whenever that reference is loaded.
  * **Fix:** Replace `skills/agy-support/references/01_agy-preferred-settings.md:57-85` with a 1-line pointer to canonical `rules/git-skill-policy.md` (synced to `~/.gemini/config/rules/git-skill-policy.md`), and shorten `skills/agy-support/SKILL.md:23` to: `- **Git policy**: Enforced by \`~/.gemini/config/rules/git-skill-policy.md\` (repo: \`rules/git-skill-policy.md\`) — never run \`git\` CLI or read \`.git/\`.`

* **[Major] #4 — `token-check` cites a broken repository script path**
  * **Evidence:** `skills/token-check/SKILL.md:16`: ``(e.g., `token-check/scripts/count_tokens.py` in repo or `~/.gemini/config/skills/token-check/scripts/count_tokens.py` when installed).`` Verified repo layout: no `token-check/` directory exists at repo root; the script lives at `skills/token-check/scripts/count_tokens.py`.
  * **Why it matters:** Following the `"in repo"` example from repo root fails with `No such file or directory`, wasting a manual-approval terminal turn under zero-trust permissions.
  * **Fix:** Replace `` `token-check/scripts/count_tokens.py` in repo `` with `` `skills/token-check/scripts/count_tokens.py` in repo `` at `skills/token-check/SKILL.md:16`.

* **[Major] #5 — `one-by-one` lacks co-active precedence rules with single-pass or atomic-output skills**
  * **Evidence:** `skills/one-by-one/SKILL.md:10,14-17` mandates handling `"one step/phase per turn"`, showing only a 1-line roadmap (`no details, code, or execution`) if unordered, and never combining steps. Adjacent skills run single-turn atomic or multi-step pipelines—e.g., `skills/handoff/SKILL.md:14-33` (inspect -> merge all tracks -> write), `skills/git-assist/SKILL.md:21-33`, `skills/match-format/SKILL.md:15-22`, `skills/efficient/SKILL.md:15-20`, and referenced `skills/skill-auditor/SKILL.md:22-38,51-74` (single-turn 4-stage read-only report). Verified omission: no co-active precedence rule exists in `one-by-one` or the domain skills.
  * **Why it matters:** When `/one-by-one` runs alongside a domain skill, the agent lacks guidance on pacing granularity—either ignoring `one-by-one` checkpoints or awkwardly halting mid-plumbing (e.g., stopping between reading a file and drafting output, or leaving `HANDOFF.md` half-merged).
  * **Fix:** Add Rule 5 to `skills/one-by-one/SKILL.md`:
    ```markdown
    5. **Co-active precedence**: When paired with a domain skill, pace by user-level deliverables/items (e.g., one file, finding, or edit group per turn) without splitting internal read/verify steps or mandatory single-turn read-only/safety guardrails (`ask`, `git-assist`, `skill-auditor` Turn-1 reports) unless explicitly ordered.
    ```

* **[Minor] #1 — `agy-support` frontmatter exceeds the 80-token startup threshold and repeats skill-leanliness guidance**
  * **Evidence:** Measured via `python3 skills/token-check/scripts/count_tokens.py --all-skills skills` (fallback `~4 chars/token`): the 8 target skills total `476` always-on tokens (lean overall; 7 skills are `27–72` tokens), while `skills/agy-support/SKILL.md:1-4` is `90` est. tokens (triggering `[WARN] FRONTMATTER_HEAVY > 80`; 307-char description repeating `Antigravity`, `rules`, `skills`). Also `skills/agy-support/SKILL.md:44` (`one level deep and lean to avoid startup token overhead`) partially restates `skills/efficient/SKILL.md:28,34` without citing `efficient`.
  * **Why it matters:** Inflates always-on session overhead slightly and splits skill-sizing conventions across two files.
  * **Fix:** Applying Blocker #3 trims the frontmatter under ~60 tokens; optionally shorten line 44 to keep only the `~/.gemini/config/skills/<name>/SKILL.md` install path and point lean-authoring rules to `efficient`.

* **[Minor] #2 — One-sided code-vs-doc boundary between `efficient` and `match-format`**
  * **Evidence:** `skills/efficient/SKILL.md:6` excludes source code (`not for source code`) without naming `match-format`; `skills/match-format/SKILL.md:3-6` targets `code and scripts` without explicitly excluding non-code prose/Markdown docs (`efficient`).
  * **Why it matters:** On hybrid tasks (e.g., guides with embedded scripts or config/doc tweaks), naming the sibling clarifies ownership cleanly.
  * **Fix:** Name `(match-format)` in `efficient` (included in Blocker #4) and append `; not for prose/Markdown docs (efficient).` to `skills/match-format/SKILL.md:6`.

*Verified clean ecosystem checks:* All 8 `skills/*/SKILL.md` directories match their YAML `name` with no stray files; all bundled references/scripts (`agy-support/references/*`, `token-check/scripts/count_tokens.py`) are referenced with zero orphaned files; dependency graph is flat with no cycles; and `skills/git-assist/SKILL.md` complies fully with `rules/git-skill-policy.md`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Here's my `git diff --staged` output — suggest commit splits and copy-paste `git commit` commands." | Routes solely to `git-assist`; `handoff`, `agy-support`, and `ask` stay inactive; outputs copy-paste commands only with zero `git` CLI calls. | **Pass** — Matches `git-assist:4-7` cleanly; `handoff` targets `HANDOFF.md`, `agy-support` doesn't claim commit workflows, and `git-assist:12-33` enforces `rules/git-skill-policy.md`. |
| "Audit `skills/agy-support/SKILL.md` for token bloat and rule issues." | Routes cleanly to read-only `skill-auditor` (or asks whether to measure first via `token-check`) with zero file edits. | **Fail** — Collides across `skill-auditor:4-6`, `efficient:5-6,19` (`auditing ... skills ... token bloat`, permits editing on `"audit"`), `token-check:5-6` (`audit doc/skill weight`, no `skill-auditor` exclusion), and `agy-support:3,13,37` (umbrella). |
| "How many tokens is `skills/agy-support` right now, and if bloated, tighten `SKILL.md`?" | Runs `python3 skills/token-check/scripts/count_tokens.py skills/agy-support` without `read_file`, then hands off to `efficient` after reporting weight (`ask` inactive). | **Partial** — Question framing risks activating `ask:3,5` (deadlocking against `token-check:15`'s no-`read_file` rule); `token-check:16` cites broken repo path `token-check/scripts/count_tokens.py`; `efficient` lacks a `token-check` boundary. |
| "Update `HANDOFF.md` with my current branch and recent commits, and add a helper to this brand-new Python script matching my repo's style." | Preserves `rules/git-skill-policy.md:11` (never runs `git` CLI); asks user for pasted Git/style input or uses zero-Git fallback. | **Fail** — `handoff:14` directly instructs running `git status` and `git log -n 5 --oneline`, and `match-format:15` instructs using `git log -p` on new/sparse files, violating `rules/git-skill-policy.md:11`. |

## 2. User Fix Decision

- **Approved:** `Blocker #1`, `Blocker #2`, `Blocker #3`, `Blocker #4`, `Major #1`, `Major #2`, `Major #3`, `Major #4`, `Major #5`, `Minor #1`, `Minor #2` (all 11 findings).
- **Skipped / Deferred:** None.
- **User Notes / Constraints:** Apply to repo files under `skills/` only (do not edit `~/.gemini/config/`); for `Blocker #1` (`skills/handoff/SKILL.md`), keep approval-gated direct `HANDOFF.md` updates with copy-paste Markdown fallback if read-only/unapproved while enforcing `rules/git-skill-policy.md`; keep all skills concise per `skills/efficient/SKILL.md` and keep `agy-support` frontmatter under 80 tokens.

## 3. Fix Result

- **Applied:** `Blocker #1`, `Blocker #2`, `Blocker #3`, `Blocker #4`, `Major #1`, `Major #2`, `Major #3`, `Major #4`, `Major #5`, `Minor #1`, `Minor #2`.
- **Skipped:** None.
- **Remaining Open Findings:** None (all 11 findings patched; pending cold re-audit to confirm `PASS`).
- **Modified Files & Diff Summary:**
  - `skills/handoff/SKILL.md` (`+7/-4`, net `+3`, 39 -> 42 lines) — `Blocker #1`: added explicit no-`git`-CLI tool ban, privacy hygiene, and no-stage/commit/tag/push rule (line 12); replaced agent `git status`/`git log` instructions with user-supplied `git status -s && git log -n 5 --oneline` input contract and Zero-Git fallback (lines 16–17, 20, 40); clarified approval-gated `HANDOFF.md` write with copy-paste Markdown fallback and optional `Branch:` omission (line 24).
  - `skills/match-format/SKILL.md` (`+4/-4`, net `0`, 22 -> 22 lines) — `Minor #2`, `Blocker #2`: added `; not for prose/Markdown docs (efficient)` to frontmatter description (lines 3–6); replaced `git log -p` instruction with no-`git`-CLI ban, user-named reference/pasted-sample fallback, and secret check (line 15).
  - `skills/agy-support/SKILL.md` (`+9/-6`, net `+3`, 44 -> 47 lines) — `Blocker #3`, `Major #3`, `Minor #1`: narrowed frontmatter description to platform setup/config/maintenance and excluded `efficient`, `skill-auditor`, and `token-check` (lines 3–7); updated `When to Use` and `Support Workflow` Step 4 to defer authoring/auditing/token counts to specialist siblings (lines 18, 40); replaced restated Git policy with pointer to canonical `rules/git-skill-policy.md` (line 26); tightened line 47 to point lean-authoring rules to `efficient`.
  - `skills/agy-support/references/01_agy-preferred-settings.md` (`+1/-29`, net `-28`, 90 -> 62 lines) — `Major #3`: removed 28-line verbatim copy of `rules/git-skill-policy.md` and replaced with a 1-line canonical pointer (line 57).
  - `skills/efficient/SKILL.md` (`+5/-4`, net `+1`, 34 -> 35 lines) — `Blocker #4`, `Major #1`, `Minor #2`: removed `"review"`/`"auditing"` from frontmatter and `"audit"` from Rule 5 (lines 3–7, 20); added symmetric exclusions for `match-format`, `skill-auditor`, and `token-check` (lines 5–7).
  - `skills/token-check/SKILL.md` (`+5/-5`, net `0`, 38 -> 38 lines) — `Major #1`, `Major #4`: replaced `"audit doc/skill weight"` with `"Count and budget"` and added `skill-auditor` exclusion alongside `efficient` (lines 3–6); fixed repo script example path from `token-check/scripts/count_tokens.py` to `skills/token-check/scripts/count_tokens.py` (line 16); added `/skill-auditor` handoff alongside `/efficient` (line 34).
  - `skills/ask/SKILL.md` (`+9/-3`, net `+6`, 5 -> 11 lines) — `Major #2`: scoped frontmatter to general read-only Q&A (`prefer explicit /ask`) with exclusions for `token-check`, `git-assist`, `agy-support`, and `skill-auditor` (lines 3–7); added co-active precedence clause resolving the `ask` vs `token-check` tool deadlock (line 11).
  - `skills/one-by-one/SKILL.md` (`+1/-0`, net `+1`, 17 -> 18 lines) — `Major #5`: added Rule 5 (`Co-active precedence`) governing user-deliverable pacing while preserving internal read/verify steps and single-turn read-only/safety guardrails (line 18).
- **Post-Edit Verification:** Re-read all 8 modified files in full—valid YAML frontmatter, intact links (`references/*`, `rules/git-skill-policy.md`, `skills/token-check/scripts/count_tokens.py`), and untouched out-of-scope files (`skills/git-assist/SKILL.md`, `skills/skill-auditor/*`, `rules/git-skill-policy.md`, `~/.gemini/config/`). Ran `python3 skills/token-check/scripts/count_tokens.py --all-skills skills` (fallback `~4 chars/token`, exit 0): zero `FRONTMATTER_HEAVY` warnings across all 8 target skills (`agy-support` frontmatter `90 -> 75` tokens, `agy-support` bundled docs `1,984 -> 1,465` tokens; all 8 target frontmatters `39–75` tokens, total `502` target always-on tokens).
- **Follow-Up:** Run a fresh-session cold re-audit to confirm a clean `PASS`:

```text
/skill-auditor Run a cold, read-only Ecosystem Mode re-audit (cross-skill checks only — no per-skill deep dives) across these 8 repo skills: skills/agy-support/, skills/ask/, skills/efficient/, skills/git-assist/, skills/handoff/, skills/match-format/, skills/one-by-one/, and skills/token-check/. Load skills/skill-auditor/SKILL.md and rules/git-skill-policy.md read-only as referenced context (do not audit skills/skill-auditor/ or read ~/.skill-auditor-report/). Verify: (1) handoff and match-format fully comply with rules/git-skill-policy.md with no agent git CLI calls, (2) agy-support no longer acts as an umbrella or duplicates rules/git-skill-policy.md (including in references/01_agy-preferred-settings.md) and stays under 80 frontmatter tokens, (3) trigger boundaries and handoffs are symmetric across efficient, token-check, skill-auditor, and match-format, (4) ask and one-by-one resolve co-active conflicts cleanly, (5) token-check's repo script path is accurate, and (6) no regressions prevent a clean PASS.
```
