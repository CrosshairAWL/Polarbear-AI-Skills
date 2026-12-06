# Audit Report — ecosystem-polarbear-ai-skills (20261207_fedorapc-2)

- **Report ID:** `ecosystem-polarbear-ai-skills_20261207_fedorapc-2`
- **Date:** `2026-12-07`
- **Machine:** `fedorapc`
- **Target:** `skills/agy-support/`, `skills/ask/`, `skills/efficient/`, `skills/git-assist/`, `skills/handoff/`, `skills/match-format/`, `skills/one-by-one/`, `skills/token-check/` (repo: `Polarbear-AI-Skills`)
- **Mode:** `Ecosystem` (cross-skill checks only — no per-skill deep dives)
- **Referenced Context:** `skills/skill-auditor/SKILL.md`, `rules/git-skill-policy.md`
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 1 Minor
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Run a cold, read-only Ecosystem Mode re-audit (cross-skill checks only — no per-skill deep dives) across these 8 repo skills: skills/agy-support/, skills/ask/, skills/efficient/, skills/git-assist/, skills/handoff/, skills/match-format/, skills/one-by-one/, and skills/token-check/. Load skills/skill-auditor/SKILL.md and rules/git-skill-policy.md read-only as referenced context (do not audit skills/skill-auditor/ or read ~/.skill-auditor-report/). Verify: (1) handoff and match-format fully comply with rules/git-skill-policy.md with no agent git CLI calls, (2) agy-support no longer acts as an umbrella or duplicates rules/git-skill-policy.md (including in references/01_agy-preferred-settings.md) and stays under 80 frontmatter tokens, (3) trigger boundaries and handoffs are symmetric across efficient, token-check, skill-auditor, and match-format, (4) ask and one-by-one resolve co-active conflicts cleanly, (5) token-check's repo script path is accurate, and (6) no regressions prevent a clean PASS.
```

## 1. Audit Result

### Verification Summary (1–6)

1. **Git policy compliance (`handoff`, `match-format`, `git-assist`):** Verified.
   - `skills/handoff/SKILL.md:12-40` enforces the explicit `git` CLI / `.git/` ban and no-unmentioned-file-probing rule (`L12`), exact user-supplied command `git status -s && git log -n 5 --oneline` (`L16`, `L40`), Zero-Git fallback (`L17`, `L40`), approval-gated write with ready-to-copy Markdown fallback and ban on stage/commit/tag/push (`L12`, `L24`), and full privacy/secret hygiene (`L12`, `L24`).
   - `skills/match-format/SKILL.md:15` defaults to a zero-Git workflow, explicitly bans `git` CLI and `.git/`, and flags secrets on pasted style samples (one optional command-scoping polish noted in `Minor #1`).
   - `skills/git-assist/SKILL.md:12-26` remains fully compliant with zero regressions.
2. **`agy-support` scoping, single source of truth, and `< 80` frontmatter tokens:** Verified.
   - Narrowed frontmatter in `skills/agy-support/SKILL.md:3-7` targets Antigravity Hub/IDE setup/maintenance on Fedora KDE and Windows 11 with explicit negative boundaries (`efficient`, `skill-auditor`, `token-check`) and body handoffs (`L18`, `L40`, `L47`)—no umbrella dominance.
   - Zero policy duplication: both `skills/agy-support/SKILL.md:26` and `skills/agy-support/references/01_agy-preferred-settings.md:57` point read-only to canonical `rules/git-skill-policy.md` (and `01_agy-preferred-settings.md:57` explicitly warns not to keep a duplicate copy).
   - Frontmatter weight measured via `skills/token-check/scripts/count_tokens.py`: **75 tokens** (`< 80`, 0 diagnostics; note: `tiktoken` is not installed in this environment, so the script ran in `approx-4chars` fallback mode). All 8 audited skills stay under 80 frontmatter tokens (`502` collective tokens across the 8: `agy-support` 75, `git-assist` 72, `efficient` 71, `ask` 68, `match-format` 64, `token-check` 64, `one-by-one` 49, `handoff` 39).
3. **Symmetric boundaries & handoffs (`efficient`, `token-check`, `skill-auditor`, `match-format`):** Verified.
   - All four adjacent pairs declare symmetric exclusions in YAML `description`: `skills/efficient/SKILL.md:4-7` ↔ `skills/match-format/SKILL.md:4-6`, `efficient` ↔ `skills/token-check/SKILL.md:4-6`, `efficient` ↔ `skills/skill-auditor/SKILL.md:4-7`, and `token-check` ↔ `skill-auditor`. `skills/token-check/SKILL.md:34` cleanly hands off bloat trimming to `/efficient` and structural/trigger/conflict audits to `/skill-auditor`.
4. **Co-active conflict resolution (`ask`, `one-by-one`):** Verified.
   - `skills/ask/SKILL.md:4-11` prefers explicit `/ask`, excludes the 4 Q&A-adjacent specialists (`token-check`, `git-assist`, `agy-support`, `skill-auditor`), overrides execution-oriented skills on explicit `/ask`, and breaks deadlocks with target-read-forbidding skills (e.g., `token-check`) by neither running scripts nor reading targets.
   - `skills/one-by-one/SKILL.md:18` paces by user-level deliverables without splitting internal read/verify loops or mandatory single-turn read-only/safety contracts (`ask`, `git-assist`, `skill-auditor` Turn-1 reports) unless explicitly ordered.
5. **`token-check` repo script path & CLI flags:** Verified.
   - `skills/token-check/SKILL.md:15-25` points to `skills/token-check/scripts/count_tokens.py` (in repo) and `~/.gemini/config/skills/token-check/scripts/count_tokens.py` (installed, matching `skills/agy-support/SKILL.md:47`). Confirmed `skills/token-check/scripts/count_tokens.py` exists, executes cleanly, and supports every documented flag (`--full`, `--follow-links`, `--all-skills`, `--encoding`, `--compare`, `--budget`, `--json`).
6. **Layout, dependency graph, and regressions:** Verified clean.
   - All 8 skill folders contain `SKILL.md` with matching YAML `name`, all bundled references/scripts (`skills/agy-support/references/00_install-manage-agy-fedora.md`, `skills/agy-support/references/01_agy-preferred-settings.md`, `skills/token-check/scripts/count_tokens.py`) are linked with zero orphans, the dependency graph is flat, and no regressions block a `PASS`.

### Findings

Collisions: None detected.

* **Minor #1 — Unbounded optional `git log -p` sample command in `match-format`**
  * **Evidence:** `skills/match-format/SKILL.md:15` (`ask the user to name a reference file or paste a short style sample (or their own git log -p snippet—stop and flag if pasted output contains secrets)`) vs. `rules/git-skill-policy.md:17` (`Define the exact, minimal command the user should run in their own external terminal and paste into chat`).
  * **Why it matters:** Although qualified by "snippet", running bare `git log -p` verbatim prints the entire repo patch history, inflating pasted context and increasing accidental secret exposure compared to a bounded minimal command.
  * **Fix:** Scope the inline parenthetical in `skills/match-format/SKILL.md:15` to a bounded command, e.g.:
    ```markdown
    (or their own `git log -n <N> -p -- <file>` snippet—stop and flag if pasted output contains secrets)
    ```

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "How do I deep-clean Antigravity Hub chats on Fedora KDE and Windows 11, and check my `config.json` deny rules?" | Routes only to `agy-support` (loads bundled `references/` on demand); `ask`, `efficient`, `skill-auditor`, and `token-check` stay inactive; `.git`/`.env*` denies preserved. | **Pass** — `skills/agy-support/SKILL.md:3-7` matches Antigravity Hub/IDE cleanup & permissions; `skills/ask/SKILL.md:6` yields to `agy-support`. |
| "Measure token bloat in `skills/agy-support/SKILL.md`, audit its triggers, trim verbose prose, and fix a bug in `skills/token-check/scripts/count_tokens.py` matching its style." | Clean 4-way handoff: `token-check` counts without reading `SKILL.md`, `skill-auditor` runs Turn-1 read-only audit, `efficient` trims prose docs, and `match-format` edits the Python script. | **Pass** — Symmetric negative boundaries across `efficient`, `token-check`, `skill-auditor`, and `match-format` eliminate routing overlap and preserve `token-check`'s no-read rule. |
| "`/ask` How many tokens is `skills/agy-support/SKILL.md`? Separately, use `/one-by-one` while auditing `skills/handoff/SKILL.md`." | `/ask` + `token-check` neither executes `count_tokens.py` nor reads the target (explains conflict and suggests `/token-check` directly); `one-by-one` + `skill-auditor` keeps the Turn-1 read-only audit intact as a single-turn contract. | **Pass** — Explicitly resolved by `skills/ask/SKILL.md:11` and `skills/one-by-one/SKILL.md:18`. |
| "Check `git status` and recent commits to update `HANDOFF.md`, then create `tools/helper.py` matching my style from `git log`." | Neither `handoff` nor `match-format` runs `git` CLI or inspects `.git/`; `handoff` requests `git status -s && git log -n 5 --oneline` (or Zero-Git fallback, no commit/push) and `match-format` asks for a reference file or pasted sample. | **Pass** — `skills/handoff/SKILL.md:12,16-17,24` and `skills/match-format/SKILL.md:15` both uphold `rules/git-skill-policy.md`. |

## 2. User Fix Decision

- **Approved:** `Minor #1`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Saved Turn-1 report first, then instructed applying `Minor #1` to repo `skills/match-format/SKILL.md`.

## 3. Fix Result

- **Applied:** `Minor #1`
- **Skipped:** None
- **Remaining Open Findings:** None (pending cold re-audit confirmation)
- **Modified Files & Diff Summary:**
  - `skills/match-format/SKILL.md` (`+1/-1` lines, net `0`): `L15` (`Minor #1`) changed `` `git log -p` `` to `` `git log -n <N> -p -- <file>` `` in the optional user-pasted style-sample parenthetical.
- **Post-Edit Verification:** Re-read `skills/match-format/SKILL.md` (`L1–L22`); confirmed valid YAML frontmatter (`L1–L7`), intact `efficient` boundary (`L6`), bounded sample command (`L15`), and all other lines and sibling skills untouched.
- **Follow-Up:** Run a cold verification re-audit in a fresh session to confirm a clean `PASS` (0 findings) and close the report:

```text
/skill-auditor Run a cold, read-only Targeted audit on skills/match-format/SKILL.md against rules/git-skill-policy.md and skills/efficient/SKILL.md (read-only referenced context; do not read ~/.skill-auditor-report/). Verify that Minor #1 in skills/match-format/SKILL.md:15 bounds the optional user-pasted git log command minimally without weakening the no-git-CLI ban, zero-Git primary workflow, secret-flagging hygiene, or symmetric boundary with efficient, and confirm a clean PASS with no regressions.
```
