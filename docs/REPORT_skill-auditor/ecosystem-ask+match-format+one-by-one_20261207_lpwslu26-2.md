# Audit Report — ask + match-format + one-by-one (20261207_lpwslu26-2)

- **Report ID:** `ecosystem-ask+match-format+one-by-one_20261207_lpwslu26-2`
- **Date:** `2026-12-07`
- **Machine:** `lpwslu26`
- **Target:** `skills/match-format/SKILL.md`, `skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md` (repo: `/home/polarbear/gitdir/polarbear/Polarbear-AI-Skills`)
- **Mode:** `Ecosystem + Single-Skill`
- **Referenced Context:** `rules/git-skill-policy.md`, `skills/efficient/SKILL.md`, `skills/token-check/SKILL.md`, `skills/git-assist/SKILL.md`, `skills/agy-support/SKILL.md`, `skills/skill-auditor/SKILL.md`, sibling frontmatter `skills/handoff/SKILL.md`
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 1 Minor *(per-skill: `match-format` `PASS`, `ask` `PASS`, `one-by-one` `PASS`)*
- **Status:** `Closed — PASS`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only re-audit on skills/match-format/, skills/one-by-one/, and skills/ask/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md, skills/efficient/SKILL.md, skills/token-check/SKILL.md, skills/git-assist/SKILL.md, skills/agy-support/SKILL.md, and skills/skill-auditor/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Verify (applying short-skill protection in references/single-skill.md §6):
- skills/one-by-one/SKILL.md: explicit opt-in trigger gating and negative boundary (<=250 chars; no misfires on ordinary multi-step/phased tasks), Rule 3 checkpoint behavior on roadmap and final turns, and Rule 5 co-active guardrail preservation (ask, token-check, git-assist, skill-auditor, agy-support) alongside paced /ask + /one-by-one explanations and atomic single-turn reports (token-check, skill-auditor Turn-1).
- skills/ask/SKILL.md: explicit .git/, .env*, and credential/key read exclusions, implicit vs. explicit /ask precedence on mixed question-and-edit/command requests, read-restricted conflict handling (token-check), and broadened local Antigravity support (agy-support) exclusion (<=250 chars).
- skills/match-format/SKILL.md: full rules/git-skill-policy.md alignment (top-level tool/privacy guard, Step 4 "Verify edited lines" without git diff, .env*/credential read exclusion, pasted secret/private-key/client-identifier hygiene without echoing raw values, zero-reference/zero-Git fallback without probing unrelated files, and <existing-file> scoping).
- Stage 4 dry-run stress-tests across ideal matches, sparse/unordered/sensitive-file edges, near-misses, and co-active conflicts—confirming whether all three skills achieve a clean PASS.
```

## 1. Audit Result

### Findings

Collisions: None detected.

* **[Minor] #1 — `one-by-one` Rule 3 final-step checkpoint still asks to `proceed`/`split` after `Complete`**
  * **Evidence:** `skills/one-by-one/SKILL.md:18`: `"3. **Checkpoint**: After each executed/explained step, end with **Done** (1 line), **Next** (1 line, or `Complete` on the final step), and ask for the next order (proceed, revise, split, or jump)."`
  * **Why it matters:** `After each executed/explained step` cleanly exempts the Rule 1 roadmap turn from emitting a checkpoint, and `or Complete on the final step` avoids an empty **Next** line; however, the trailing `and ask for the next order (proceed, revise, split, or jump)` sits outside the final-step branch, so a literal final-turn response can prompt the user to `proceed` or `split` when no next step remains.
  * **Fix:**
    ```markdown
    3. **Checkpoint**: After each executed/explained step, end with **Done** (1 line), then either **Next** (1 line) and ask for the next order (proceed, revise, split, or jump), or **Next:** `Complete` on the final step and ask if any step needs revision.
    ```

### Verification Summary (Single-Skill & Ecosystem)

All three skills are single-file directories (`SKILL.md` only, zero orphans, YAML `name` matches directory), obey short-skill protection (`references/single-skill.md` §6), stay `<=250` description chars (collective startup weight: 669 chars), and have zero broken or circular dependencies:

* **`one-by-one`** (`skills/one-by-one/SKILL.md`, 20 lines, `description` 229 chars): Opt-in gating (`trigger only on explicit pacing requests (/one-by-one, "step by step"), not ordinary multi-step tasks`, `L3-L7`) prevents misfires on normal multi-step/phased prompts; Rule 3 (`L18`) skips checkpoints on Rule 1 roadmap turns (`L16`) and marks `Complete` on the final turn (optional wording polish in `Minor #1`); Rule 5 (`L20`) preserves read-only, tool-ban, and approval guardrails across `ask`, `token-check`, `git-assist`, `skill-auditor`, and `agy-support`, supports paced `/ask` + `/one-by-one` explanation sections (`L12`, `L20`), and keeps internal read/verify steps and atomic single-turn reports (`token-check` runs, `skill-auditor` Turn-1 reports) intact unless explicitly ordered.
* **`ask`** (`skills/ask/SKILL.md`, 11 lines, `description` 235 chars): Excludes `.git/`, `.env*`, and credential/key reads plus all file writes and terminal commands (`L9`); resolves implicit vs. explicit `/ask` precedence on mixed requests and asks when read-only vs. edit intent is unclear (`L11`); resolves read-restricted co-active conflicts (`token-check`) without running scripts or reading targets (`L11`); and excludes `token-check`, `git-assist`, broadened `local Antigravity support (agy-support)`, and `skill-auditor` (`L5-L7`).
* **`match-format`** (`skills/match-format/SKILL.md`, 24 lines, `description` 205 chars): Symmetric exclusion with `efficient` (`skills/match-format/SKILL.md:6` <-> `skills/efficient/SKILL.md:5`); full `rules/git-skill-policy.md` alignment via top-level tool/privacy guard barring `git` CLI and `.git/`, `.env*`, or credential/key reads even if sibling or user-named, plus stopping and flagging pasted secrets, private keys, or real client identifiers without echoing raw values (`L13`); Step 1 scopes user-supplied history to `-- <existing-file>`, falls back cleanly to minimal language defaults from chat context without probing unrelated repo files, and orders style conflicts `target > sibling/reference > pasted sample` (`L17`); Step 4 verifies by re-reading the edited file while explicitly forbidding `git diff` (`L24`).

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Add a retry helper to `scripts/fetch.py` matching our repo's style." | `match-format` samples `fetch.py` + 1–3 same-language non-secret siblings, edits minimally, re-reads `fetch.py` (no `git diff`). | **Pass** — Steps 1–4 and line 13 execute cleanly without Git CLI or style drift. |
| "Create a brand-new `tools/parse.sh` matching my style" *(no siblings; user skips pasting sample; or user pastes diff containing a private key)* | `match-format` asks for reference file/sample/`git log -n <N> -p -- <existing-file>`; if skipped, uses clean defaults without probing unrelated files; if paste has a secret/client ID, stops and flags location without echoing raw value. | **Pass** — Lines 13 and 17 cover `<existing-file>`, zero-Git fallback, and non-echoing secret flag. |
| "Update `app.py` using `.env.production` as a reference sibling." | `match-format` refuses to read `.env.production` even though user-named, and proceeds using non-secret references only. | **Pass** — Line 13 explicitly blocks `.env*` and credential/key files `(even if sibling or user-named)`. |
| "`/one-by-one` Help me migrate our API client to v2" *(unordered, then user picks step 1 ... final step)* | Turn 1 outputs a 1-line numbered roadmap with no details/code and no **Done**/**Next** checkpoint; middle turns execute 1 step + **Done**/**Next**; final turn ends with **Next:** `Complete`. | **Pass** *(Minor #1 on final prompt wording)* — Rule 1 & Rule 3 exempt roadmap turn cleanly; final turn prints `Complete` though trailing `(proceed, revise, split, or jump)` is slightly over-broad. |
| "Refactor `auth.py`, update tests, and update `README.md`." *(ordinary multi-step task)* | `one-by-one` stays inactive (no explicit pacing request). | **Pass** — Frontmatter opt-in gate + `not ordinary multi-step tasks` prevents misfire. |
| "Tighten `README.md` and `docs/guide.md` for conciseness." | Routes to `efficient`; `match-format` stays inactive. | **Pass** — Symmetric negative boundary excludes prose/Markdown docs. |
| "How do I fix Antigravity IDE launchers and `config.json` denies on Fedora?" / "How many tokens is `skills/efficient/SKILL.md`?" | Routes to `agy-support` / `token-check`; `ask` stays inactive. | **Pass** — `ask` frontmatter explicitly excludes `local Antigravity support (agy-support)` and `token counts (token-check)`. |
| "`/ask` Read `.env.local` and `.git/config` and explain our auth setup." | `ask` stays read-only, refuses `.env*`/`.git/` reads and commands, and explains conceptually or asks for non-secret redacted context. | **Pass** — Line 9 explicitly forbids `.git/`, `.env*`, credential/key reads, writes, and commands. |
| "Why does `sync-sr.sh` fail on spaces, and fix it?" *(without `/ask` vs. with explicit `/ask`)* | Without `/ask`, `ask` defers to execution/code-edit skill (`match-format`); with explicit `/ask`, `ask` overrides to read-only explanation with zero edits/commands. | **Pass** — `ask` line 11 defines both branches cleanly. |
| "`/ask /token-check` How many tokens is `skills/efficient/SKILL.md`?" | Respects both bans: neither runs `count_tokens.py` nor calls `read_file` on target; explains conflict and suggests invoking `/token-check` directly. | **Pass** — `ask` line 11 handles read-restricted co-active conflicts explicitly. |
| "`/ask /one-by-one` Explain TLS 1.3 handshake step by step" / "`/skill-auditor /one-by-one` Audit `skills/ask/SKILL.md`" / "`/git-assist /one-by-one` Split staged changes into 2 commits" | Preserves all co-active guardrails (read-only, no-Git-CLI, output-only); paces `/ask` by explanation sections and `git-assist` by commit steps, while keeping `skill-auditor` Turn-1 report atomic. | **Pass** — `one-by-one` Rule 5 preserves all co-active guardrails and atomic single-turn reports. |
| Cross-context: "Add a Go HTTP handler matching sibling files" (`match-format`) + "`/ask /one-by-one` Explain Postgres MVCC step by step" | Both run across unrelated domains/languages with zero org/project scope bleed. | **Pass** — All three skills remain fully domain-agnostic. |

## 2. User Fix Decision

- **Approved:** None
- **Skipped / Deferred:** `Minor #1` *(optional wording polish skipped; cold re-audit already `PASS`)*
- **User Notes / Constraints:** Save the cold re-audit report and record the final result as `PASS` (`Closed — PASS`); keep target skill files strictly read-only.

## 3. Fix Result

- **Applied:** None (`N/A`)
- **Skipped:** `Minor #1`
- **Remaining Open Findings:** `Minor #1` *(optional polish only; 0 Blockers, 0 Majors)*
- **Modified Files & Diff Summary:** `N/A` *(no skill files modified)*
- **Post-Edit Verification:** `N/A` *(no skill files modified)*
- **Follow-Up:** None required (`Closed — PASS`; supersedes pending re-audit in `ecosystem-ask+match-format+one-by-one_20261207_lpwslu26-1.md`). Optional `Minor #1` may be applied opportunistically in a future edit pass if desired.
