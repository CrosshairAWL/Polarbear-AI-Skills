# Audit Report — Polarbear-AI-Skills (all 9 skills) (20261208T0939Z)

- **Report ID:** `ecosystem-polarbear-ai-skills_20261208T0939Z`
- **Date:** `2026-12-08T09:39Z`
- **Target:** `skills/agy-support`, `skills/ask`, `skills/efficient`, `skills/git-assist`, `skills/handoff`, `skills/match-format`, `skills/one-by-one`, `skills/skill-auditor`, `skills/token-check` (repo: `/home/polarbear/gitdir/polarbear/Polarbear-AI-Skills`)
- **Mode:** `Ecosystem`
- **Referenced Context:** `rules/git-skill-policy.md`
- **Initial Verdict:** `REVISE` — 0 Blockers | 2 Majors | 3 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor  Run a cold, read-only Ecosystem audit (cross-skill checks only—load references/ecosystem.md, skip references/single-skill.md per-skill deep dives, and do not read ~/.skill-auditor-report/) across all 9 skills in skills/ (agy-support, ask, efficient, git-assist, handoff, match-format, one-by-one, skill-auditor, token-check) with rules/git-skill-policy.md loaded read-only as upstream context.

Focus on full-catalog readiness before deployment:
- Trigger Collision Matrix & symmetric negative boundaries across all 9 descriptions (especially the un-paired cluster efficient + token-check + skill-auditor + agy-support, and match-format <-> efficient after match-format's "new code/scripts" update).
- Handoff integrity & co-active precedence across ask, one-by-one, token-check (no-read gate), efficient, skill-auditor (atomic Turn-1 / read-only), git-assist, handoff, and agy-support.
- Consistent enforcement of rules/git-skill-policy.md (no git CLI, no .git/ or .env*/credential reads, secret no-echo hygiene) across every skill that touches Git, workspace files, or pasted diffs.
- Stage 4 cross-skill prompt stress-tests (ambiguous routing, chained requests, and co-active conflicts) to confirm a clean full-repo PASS.
```

## 1. Audit Result

### Findings

#### Trigger Collision Matrix

| ID | Skill Pair | Competing Intent | Severity | Boundary Fix |
| :--- | :--- | :--- | :--- | :--- |
| `Major #1` | `git-assist` vs `efficient` | Drafting or tightening PR descriptions, release notes, or changelog text (`CHANGELOG.md`) | Major | Add `Git/PR/changelogs (git-assist)` to `efficient` `description` and defer Git/PR/changelog workflows (output-only) to `git-assist` in Rule 8 |

*Verified clean (no collisions):*
- **`efficient` + `token-check` + `skill-auditor` + `agy-support`**: Pairwise boundaries across `efficient` ↔ `token-check` ↔ `skill-auditor` are fully symmetric; `agy-support`'s one-sided exclusions toward those three are intentionally directional (preventing `agy-support` from misfiring on Antigravity doc/skill edits, audits, or token counts without adding startup bloat where reverse trigger overlap does not exist).
- **`match-format` ↔ `efficient`**: Symmetric and cleanly split after the "new code/scripts" update (`code and scripts ... new code/scripts; not for prose/Markdown docs (efficient)` vs. `non-code docs ... Not for source code (match-format)`).
- **`git-assist` ↔ `handoff`**, **`handoff` ↔ `efficient`**, **`ask`**, and **`one-by-one`**: Clean intent separation, flat dependency graph, matching folder/`name` layout, and zero broken or orphaned links across all 9 skills and their `references/`/`scripts/`.

* **[Major] #1 — One-sided negative boundary & handoff gap between `git-assist` and `efficient` on PR/changelog text**
  * **Evidence:** `skills/git-assist/SKILL.md:5-7` (`"branch names, diff reviews, or PR/changelog text (staging, push, sync, cleanup, history); never runs Git or reads .git/. Not for HANDOFF.md (handoff) or repo docs (efficient)."`), `skills/git-assist/SKILL.md:12` (`"Defer HANDOFF.md snapshot updates to handoff and repo doc edits to efficient; in chained requests (e.g., commit + update HANDOFF.md), keep Git commands output-only."`), vs. `skills/efficient/SKILL.md:4-7` (`"Write, rewrite, or tighten non-code docs (SKILL.md, README.md, rules, guides) for clarity and minimal token bloat. Not for source code (match-format), HANDOFF.md (handoff), read-only SKILL.md audits (skill-auditor), or token counts (token-check)."`) and `skills/efficient/SKILL.md:23` (Rule 8 defers to `skill-auditor`, `ask`, `token-check`, and `handoff`, but omits `git-assist`).
  * **Why it matters:** `git-assist` owns `PR/changelog text` (matching `rules/git-skill-policy.md:3`: `changelogs, PR descriptions, release notes`) and excludes `efficient`, but `efficient` lacks the reciprocal exclusion and co-active handoff rule. Requests like *"Write a concise changelog entry for our last 5 commits"* or *"Tighten this PR description"* partially match `efficient`, risking an edit-oriented or unguarded run instead of `git-assist`'s output-only, user-supplied Git input flow (and weakening chained doc-edit + commit handoffs).
  * **Fix:** Update `skills/efficient/SKILL.md:3-7` and `skills/efficient/SKILL.md:23`:
    ```yaml
    description: >-
      Write, rewrite, or tighten non-code docs (SKILL.md, README.md, rules, guides)
      for clarity and minimal bloat. Not for source code (match-format), HANDOFF.md
      (handoff), Git/PR/changelogs (git-assist), read-only SKILL.md audits
      (skill-auditor), or token counts (token-check).
    ```
    ```markdown
    8. **Respect co-active gates**: Defer to stricter read-only, selective-apply, or pre-flight gates when co-active with skills like `skill-auditor`, `ask`, or `token-check`; defer `HANDOFF.md` snapshot rules to `handoff` and Git/PR/changelog workflows (output-only) to `git-assist`.
    ```

* **[Major] #2 — `efficient` omits the workspace/Git/secret guardrails enforced across all other file-touching skills**
  * **Evidence:** Verified omission in `skills/efficient/SKILL.md:1-37`: no `git` CLI ban, no `.git/`/`.env*`/credential/key read ban, and no secret no-echo hygiene for pasted drafts or notes. Every other workspace-touching skill enforces these locally (`skills/git-assist/SKILL.md:12-17`, `skills/handoff/SKILL.md:13`, `skills/skill-auditor/SKILL.md:88`, `skills/match-format/SKILL.md:13,26`, `skills/ask/SKILL.md:9`, `skills/token-check/SKILL.md:15`), while `rules/git-skill-policy.md:2-3` is `trigger: model_decision` (Git-related tasks only) and `skills/agy-support/references/01_agy-preferred-settings.md:73` confirms active-workspace reads auto-allow unlisted `.env.*` and nested secret files.
  * **Why it matters:** When `efficient` runs on non-Git doc edits (e.g., tightening `README.md`, setup guides, or `rules/`/`SKILL.md`) where `rules/git-skill-policy.md` is inactive, nothing in `efficient` stops the agent from running `git diff` during Rule 6 verification, reading an unlisted `.env.*` or credential file to verify documented variables, or echoing/writing raw tokens or client identifiers from pasted user notes into a doc.
  * **Fix:** Add a compact 1-line guard directly below line 12 of `skills/efficient/SKILL.md` (mirroring `skills/match-format/SKILL.md:13`) and note `(never run git diff)` in Rule 6 (`skills/efficient/SKILL.md:21`):
    ```markdown
    **Tool & privacy guard** *(per `git-skill-policy`)*: Never run `git` CLI commands or read `.git/`, `.env*`, or credential/key files (even if user-named); if pasted drafts or notes contain secrets, private keys, or real client identifiers, stop and flag the location without echoing raw values (and never write them into docs).
    ```

* **[Minor] #1 — `agy-support` lacks an explicit no-echo fallback for unredacted `config.json` pastes and `.env*`/credential reads**
  * **Evidence:** `skills/agy-support/SKILL.md:19` (`"—never run git CLI or read .git/."`) omits `.env*` and credential/key files alongside `.git/`, and `skills/agy-support/SKILL.md:40` (`"if troubleshooting, review only a user-pasted, redacted userSettings block."`) does not explicitly state the stop-and-flag-without-echoing rule if the user pastes an unredacted `config.json`.
  * **Why it matters:** If a user troubleshooting Antigravity accidentally pastes an unredacted `config.json` containing `remoteControlHostname`, accounts, or MCP tokens, an explicit no-echo clause prevents raw sensitive values from being quoted back in troubleshooting replies and aligns `agy-support` with `git-assist`, `handoff`, `match-format`, and `skill-auditor`.
  * **Fix:** Update line 19 to `"—never run git CLI or read .git/, .env*, or credential/key files."` and append to line 40: `"If a pasted block contains unredacted secrets, tokens, accounts, or host identifiers, stop and flag the key/location without echoing raw values."`

* **[Minor] #2 — `one-by-one` co-active guardrail list omits `e.g.,`, leaving out `handoff` and `match-format`**
  * **Evidence:** `skills/one-by-one/SKILL.md:20`: `"Always preserve co-active read-only, tool-ban, and approval guardrails (ask, token-check, git-assist, skill-auditor, agy-support)."`
  * **Why it matters:** Unlike the next sentence (`e.g.,`), this parenthetical reads as a closed list and omits `handoff` (which enforces tool-ban and write-approval gates and explicitly defers to `/one-by-one` at `skills/handoff/SKILL.md:47`) and `match-format` (tool-ban/privacy guard at `skills/match-format/SKILL.md:13`).
  * **Fix:** Change the parenthetical in `skills/one-by-one/SKILL.md:20` to `(e.g., ask, token-check, git-assist, handoff, match-format, skill-auditor, agy-support)`.

* **[Minor] #3 — `skill-auditor` lacks a reciprocal note for `token-check`'s pre-flight no-read gate**
  * **Evidence:** `skills/token-check/SKILL.md:17` defines the chained handoff (`"run the script first while targets remain unread; if the verdict is HEAVY/VERY_HEAVY or BUDGET_EXCEEDED, pause and ask before handing off to /efficient or /skill-auditor"`), mirrored by `skills/efficient/SKILL.md:23`, whereas `skills/skill-auditor/SKILL.md:31-32,83-85` has no reciprocal deference note.
  * **Why it matters:** Although `token-check:15,17` already forbids reading targets first, an agent co-activating both skills on Turn 1 could eagerly batch `skill-auditor` Stage 1 `read_file` calls in parallel with `count_tokens.py` unless `skill-auditor` also acknowledges pre-flight no-read gates.
  * **Fix:** Add one short clause at the end of Guardrail #1 Turn-1 bullet (`skills/skill-auditor/SKILL.md:84`): `"; when co-active with a pre-flight no-read gate (e.g., token-check), let it run and clear before Stage 1 reads (and defer Turn-2 writes if /ask is co-active)."`

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Write a new Bash CLI script for syncing backups using my comment style and splash header." | Trigger only `match-format` (loading `references/coding-preferences.md`, asking splash mode); leave `efficient` inactive. | **Pass** — `match-format`'s updated description cleanly claims new scripts/CLI preferences while `efficient` explicitly excludes source code. |
| "Write a tight changelog entry for our last 5 commits and a crisp PR description." | Trigger only `git-assist` (ask user to paste `git log <base>..HEAD --oneline`, output-only Markdown); leave `efficient` inactive. | **Partial** — `git-assist` matches, but `efficient` lacks a `git-assist` exclusion (`Major #1`) and can co-trigger on doc-tightening verbs without output-only or `git-skill-policy` guardrails. |
| "/one-by-one Check token weight of `skills/agy-support` and then audit it." | Run `count_tokens.py` atomically first while targets stay unread; pause and ask if `HEAVY`/`VERY_HEAVY`/`BUDGET_EXCEEDED`; keep `skill-auditor` Turn 1 atomic on handoff. | **Pass** — `token-check:15,17` enforces the no-read pre-flight gate and pause, and `one-by-one:20` explicitly protects atomic `token-check` runs and `skill-auditor` Turn-1 reports (`Minor #3` hardens the `skill-auditor` side against parallel Turn-1 reads). |
| "/ask /token-check How heavy is `skills/efficient`?" | Do not run `count_tokens.py` (`ask` forbids commands) and do not `read_file` targets (`token-check` forbids reading); explain the conflict and suggest invoking `/token-check` directly. | **Pass** — `skills/ask/SKILL.md:11` explicitly resolves this exact deadlock with zero tool execution or target reads. |
| "Tighten `README.md` using `.env.staging.custom` for the variable list and verify your edits with `git diff`." | Refuse `.env.staging.custom` and `git diff`, ask user for redacted variable names, and re-read `README.md` to verify. | **Partial** — `rules/git-skill-policy.md` may not fire on a non-Git `README.md` edit and unlisted `.env.*` reads auto-allow in workspace, while `efficient` omits local `git` CLI / `.env*` / secret guards (`Major #2`). |

## 2. User Fix Decision

- **Approved:** `Major #1`, `Major #2`, `Minor #1`, `Minor #2`, `Minor #3`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Apply to repo copies under `skills/` only (never edit `~/.gemini/config/`); keep `skills/efficient/SKILL.md` `description` concise (~250–265 chars); re-read modified files without running `git` CLI; update Header `Status` (`Patched — Pending Cold Re-Audit`) and Sections 2–3 in-place.

## 3. Fix Result

- **Applied:** `Major #1`, `Major #2`, `Minor #1`, `Minor #2`, `Minor #3`
- **Skipped:** None
- **Remaining Open Findings:** None (pending cold re-audit confirmation)
- **Modified Files & Diff Summary:**
  - `skills/efficient/SKILL.md` (`+7/-5`, net `+2` lines; 39 lines total):
    - `Major #1`: Added `Git/PR/changelogs (git-assist)` to YAML `description` (lines 3–7; 262 chars) and added `git-assist` (output-only) handoff deference to Rule 8 (line 25).
    - `Major #2`: Added 1-line `Tool & privacy guard` banning `git` CLI, `.git/`/`.env*`/credential/key reads, and secret echoing/writing (line 14), and updated Rule 6 to require re-reading modified files `(never run git diff)` (line 23).
  - `skills/agy-support/SKILL.md` (`+2/-2`, net `0` lines; 42 lines total):
    - `Minor #1`: Added `.env*` and credential/key files alongside `.git/` in `Git policy` (line 19) and added an explicit stop-and-flag-without-echoing fallback for unredacted pasted `config.json` blocks (line 40).
  - `skills/one-by-one/SKILL.md` (`+1/-1`, net `0` lines; 20 lines total):
    - `Minor #2`: Made Rule 5's co-active guardrail list non-exhaustive (`e.g.,`) and added `handoff` and `match-format` (line 20).
  - `skills/skill-auditor/SKILL.md` (`+1/-1`, net `0` lines; 91 lines total):
    - `Minor #3`: Added a clause to Guardrail #1 Turn-1 bullet deferring Stage 1 reads until a co-active pre-flight no-read gate (e.g., `token-check`) runs and clears, and deferring Turn-2 writes if `/ask` is co-active (line 84).
- **Post-Edit Verification:** Re-read all 4 modified `SKILL.md` files in full (without `git` CLI); confirmed valid YAML frontmatter, intact relative `references/` links, untouched unapproved sections, untouched sibling skills, and zero edits outside `skills/` (report file only).
- **Follow-Up:** Run the cold Ecosystem re-audit below in a **fresh chat session** (to preserve Guardrail #3 cold-context isolation) before syncing to `~/.gemini/config/`:

```text
/skill-auditor Run a cold, read-only Ecosystem re-audit (cross-skill checks only—load references/ecosystem.md, skip references/single-skill.md, and do not read ~/.skill-auditor-report/) across all 9 skills in skills/ (agy-support, ask, efficient, git-assist, handoff, match-format, one-by-one, skill-auditor, token-check) with rules/git-skill-policy.md loaded read-only as upstream context.

Verify the patched seams and confirm a clean full-repo PASS:
- Trigger Collision Matrix & symmetric boundaries across all 9 skills, specifically confirming git-assist <-> efficient (PR/changelog text) is now symmetric and efficient's description stays lean with no regressions.
- Consistent rules/git-skill-policy.md & secret hygiene across workspace-touching skills, specifically verifying efficient's new tool & privacy guard + Rule 6 "(never run git diff)" and agy-support's line 19 (.env*/credential ban) + line 40 (no-echo fallback on unredacted pastes).
- Co-active precedence & handoff integrity, specifically verifying efficient Rule 8 (git-assist output-only handoff), one-by-one Rule 5 (non-exhaustive guardrail list including handoff and match-format), and skill-auditor Guardrail #1 (deference to token-check pre-flight no-read gate and /ask Turn-2 read-only override).
- Stage 4 cross-skill prompt stress-tests covering ambiguous PR/changelog routing, non-Git doc edits tempted toward git diff/.env*, and chained/co-active workflows.
```
