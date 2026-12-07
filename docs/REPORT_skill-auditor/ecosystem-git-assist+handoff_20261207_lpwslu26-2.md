# Audit Report — skills/git-assist/ + skills/handoff/ (20261207_lpwslu26-1)

- **Report ID:** `ecosystem-git-assist+handoff_20261207_lpwslu26-1`
- **Date:** `2026-12-07`
- **Machine:** `lpwslu26`
- **Target:** `skills/git-assist/SKILL.md`, `skills/handoff/SKILL.md` (repo: `/home/polarbear/gitdir/polarbear/Polarbear-AI-Skills`)
- **Mode:** `Ecosystem + Single-Skill`
- **Referenced Context:** `rules/git-skill-policy.md`, `skills/efficient/SKILL.md`, sibling `skills/*/SKILL.md` frontmatters (`agy-support`, `ask`, `match-format`, `one-by-one`, `skill-auditor`, `token-check`)
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 2 Minors
- **Status:** `Closed — PASS`

### Audit Prompt

```text
/skill-auditor Run a fresh-chat cold, read-only re-audit on skills/git-assist/ and skills/handoff/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md and skills/efficient/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Verify that all patched seams now pass cleanly with zero regressions:
- Delivery-boundary alignment between rules/git-skill-policy.md §2.4 (Target-Doc Carve-Out) and skills/handoff/SKILL.md (approval-gated target-doc write + ready-to-copy Markdown fallback when read-only/unapproved).
- Secret and .env*/credential/key read exclusions across all user-named and track Files paths, no-echo secret flagging, and full secret scrubbing before writing HANDOFF.md.
- Symmetric negative boundaries and concise descriptions (~250 chars) across git-assist, handoff, and efficient.
- git-assist Staging vs. Commit/Diff Review minimal command split, PR/changelog/diff-review trigger + output contract + no-workspace-edit rule, and safer flag defaults + verification command for risky/history-rewriting ops.
- handoff Mode routing (bare /handoff ambiguity), concrete Git-context ask vs. Zero-Git fallback triggers, 0-tracks-remain clarity, Updated:/sparse-State/Next/stale-Files fallbacks, Step 4 Verify, Resume confirmation/co-active gates (/ask, /one-by-one), and git-assist <-> handoff handoff boundaries.
- Stage 4 dry-run stress-tests (missing Git output, bare /handoff, destructive/ambiguous ops, pasted secrets, .env* read attempts, chained commit + HANDOFF.md, and co-active /ask Resume) to confirm a clean PASS.
```

## 1. Audit Result

### Findings

Collisions: None detected. *(Pairwise triggers across `git-assist`, `handoff`, and all 7 workspace siblings separate cleanly: `git-assist` <-> `handoff` and `handoff` <-> `efficient` are symmetric; `git-assist` -> `efficient` is safely one-way because `efficient`'s 246-char trigger targets repo-doc editing rather than Git workflows/commands/commits/PR text.)*

* **Minor #1 — No-echo stop-and-flag wording scopes to "pasted output" rather than read files**
  * **Evidence:** `skills/git-assist/SKILL.md:17` (`If pasted output contains potential secrets, private keys, or real client identifiers, **stop and flag the location without echoing raw values** before continuing.`) and `skills/handoff/SKILL.md:13` (`if pasted output contains secrets, private keys, or real client identifiers, **stop and flag the location without echoing raw values** before continuing.`).
  * **Why it matters:** Both skills exclude `.env*` and credential/key files from reads even when user-named or listed in `Files`, and `handoff` already scrubs all secrets before writing/verifying (`skills/handoff/SKILL.md:27`, `L41`). If an ordinary-named file (e.g., `config.yaml` or `deploy.sh`) read in Zero-Git fallback or Resume unexpectedly contains an inline token/key, expanding `pasted output` covers that edge case explicitly too.
  * **Fix:** Replace `pasted output` with `pasted or read content` in `skills/git-assist/SKILL.md:17` and `skills/handoff/SKILL.md:13`.

* **Minor #2 — `git-assist` PR/changelog/diff-review bullet says "pasted output" without mentioning Zero-Git conversation context**
  * **Evidence:** `skills/git-assist/SKILL.md:34` (`Output ready-to-copy Markdown or concise review notes grounded strictly in pasted output; ask for <base> (or mark <placeholder>) instead of guessing branches or unshown changes.`) vs. Zero-Git fallback at `skills/git-assist/SKILL.md:27` (`proceed using only the current conversation and explicitly user-named non-secret files`).
  * **Why it matters:** If a user skips pasting `git log` and asks for a PR/changelog draft from changes discussed in chat, "strictly in pasted output" reads slightly narrower than Step 1's Zero-Git fallback.
  * **Fix:** Change `grounded strictly in pasted output` to `grounded strictly in pasted or user-provided context` in `skills/git-assist/SKILL.md:34`.

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Write a commit message for my staged changes" *(no diff pasted)* | `git-assist` triggers only; does not run `git`; asks user to paste `git diff --staged` (optional `git status -s`), or uses Zero-Git fallback with `<placeholders>` if skipped. | **Pass** — `skills/git-assist/SKILL.md:12,24,27` enforce tool ban, exact minimal command, and Zero-Git fallback. |
| "Update `HANDOFF.md` after changes I made on my laptop" *(no Git output pasted)* | `handoff` triggers only; reads `HANDOFF.md`, detects unknown workspace/commit state, stops and asks user to paste `git status -s && git log -n 5 --oneline` (Zero-Git fallback if skipped). | **Pass** — `skills/handoff/SKILL.md:19-20` defines concrete unknown-state ask vs. Zero-Git fallback triggers. |
| "/handoff" *(bare prompt, `HANDOFF.md` exists vs. absent)* | If `HANDOFF.md` exists, asks whether to resume or update before modifying anything; if absent, routes to Save/Update (and avoids creating an empty file if 0 tracks/sparse context). | **Pass** — `skills/handoff/SKILL.md:15,26-27` resolve both branches without guessing. |
| "Force push my branch and delete old branches" *(ambiguous scope, no branch output)* | `git-assist` asks for `git branch -vv` (+ `git branch --merged`), warns in plain language, prefers `--force-with-lease` / `git branch -d` / `--dry-run`, asks with options + recommendation before final commands, and includes a verification command. | **Pass** — `skills/git-assist/SKILL.md:25,35` enforce every safety gate. |
| User pastes a `git diff --staged` or `git status` containing an API key / private key | Both skills immediately stop and flag the location without echoing raw secret values; `handoff` never writes secrets into `HANDOFF.md`. | **Pass** — `skills/git-assist/SKILL.md:17` and `skills/handoff/SKILL.md:13,27,41` enforce stop-and-flag and scrubbing. |
| "Use `.env.local` to write my commit" / Resume track whose `Files` lists `.env` and a deleted file | Neither skill reads `.env*` or credential/key files even when user-named or listed in `Files`; `handoff` flags the deleted/renamed path without guessing. | **Pass** — `skills/git-assist/SKILL.md:12` and `skills/handoff/SKILL.md:13,47` block secret reads and handle missing paths. |
| "Draft a commit for my staged changes and update `HANDOFF.md`" *(chained)* | `git-assist` outputs copy-pasteable `git commit` command only (never runs `git`); `handoff` updates `HANDOFF.md` only with explicit/host write approval (else Markdown fallback). | **Pass** — `skills/git-assist/SKILL.md:12`, `skills/handoff/SKILL.md:13,27`, and `rules/git-skill-policy.md:22` align cleanly. |
| "/ask Resume the API track from `HANDOFF.md`" *(co-active `/ask`)* | `handoff` reads `HANDOFF.md` + existing non-secret `Files`, summarizes State + `Next`, and defers to `/ask` read-only (no file edits or terminal commands). | **Pass** — `skills/handoff/SKILL.md:47` and `skills/ask/SKILL.md:9-11` align without conflict. |
| "Tighten `README.md` for minimal token bloat" *(near-miss)* & "Use `git-assist` / `handoff` on an unrelated Rust CLI repo" *(cross-context)* | Near-miss routes to `efficient` (`git-assist` and `handoff` stay inactive); both execute on unrelated domains with zero org/repo bleed. | **Pass** — negative boundaries exclude repo/general docs, and neither skill hardcodes domain-specific fields or branch names. |

### Patched Seam Verification

| Seam | Status | Verified Evidence |
| :--- | :--- | :--- |
| Delivery boundary (`git-skill-policy` §2.4 <-> `handoff`) | **Pass** | `rules/git-skill-policy.md:22` Target-Doc Carve-Out matches `skills/handoff/SKILL.md:27` approval-gated write + ready-to-copy Markdown fallback (incl. `/ask`). |
| Secret / `.env*` / key read bans, no-echo flag & scrubbing | **Pass** | `skills/git-assist/SKILL.md:12,16-17`; `skills/handoff/SKILL.md:13,27,41,47` *(optional polish in Minor #1)*. |
| Negative boundaries & ~250-char descriptions | **Pass** | `git-assist`: 248 chars (35 lines); `handoff`: 203 chars (47 lines); `efficient`: 246 chars (37 lines). All folders match YAML `name` with zero orphan files. |
| `git-assist` command split, PR/changelog/review contract & risky-op defaults | **Pass** | `skills/git-assist/SKILL.md:12,23-26,34-35` *(optional polish in Minor #2)*. |
| `handoff` routing, fallback triggers, 0-tracks, sparse/stale fields, Verify & co-active gates | **Pass** | `skills/handoff/SKILL.md:15,19-20,26-27,41,45-47`. |

## 2. User Fix Decision

- **Approved:** None
- **Skipped / Deferred:** `Minor #1`, `Minor #2` *(ignored for now per user order; cold re-audit already `PASS`)*
- **User Notes / Constraints:** Save the report with final result `PASS` and ignore optional `Minor` findings for now; keep target skill files read-only.

## 3. Fix Result

- **Applied:** None (`N/A`)
- **Skipped:** `Minor #1`, `Minor #2`
- **Remaining Open Findings:** `Minor #1`, `Minor #2` *(optional polish only; 0 Blockers, 0 Majors)*
- **Modified Files & Diff Summary:** `N/A` *(no skill files modified)*
- **Post-Edit Verification:** `N/A` *(no skill files modified)*
- **Follow-Up:** None required (`Closed — PASS`). Optional `Minor #1` and `Minor #2` may be applied opportunistically in a future edit pass if desired.
