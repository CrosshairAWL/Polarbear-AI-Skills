# Audit Report — ecosystem-git-assist+handoff (20261207_laptop-wslu26-1)

- **Report ID:** `ecosystem-git-assist+handoff_20261207_laptop-wslu26-1`
- **Date:** `2026-12-07`
- **Machine:** `laptop-wslu26`
- **Target:** `skills/git-assist/SKILL.md` + `skills/handoff/SKILL.md` (repo: `/home/polarbear/gitdir/polarbear/Polarbear-AI-Skills`)
- **Mode:** `Ecosystem + per-skill Single-Skill deep dives`
- **Referenced Context:** `rules/git-skill-policy.md`, `skills/efficient/SKILL.md`, sibling `skills/*/SKILL.md` frontmatters (`agy-support`, `ask`, `match-format`, `one-by-one`, `skill-auditor`, `token-check`), `HANDOFF.md`
- **Initial Verdict:** `FAIL — 2 Blockers | 5 Majors | 2 Minors`
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor Hi, now please see the HANDOFF about skill audits phase 2 to know the context and then let's continue the group 3 audit.

Run a cold, read-only audit on skills/git-assist/ and skills/handoff/ with BOTH per-skill Single-Skill deep dives and cross-skill Ecosystem checks (load both references/single-skill.md and references/ecosystem.md; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md and skills/efficient/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Evaluate:
- Full Single-Skill checks on both skills: triggers/boundaries, contradictions, explicit decision rules, output contracts, missing/ambiguous input handling, anti-hallucination fallbacks on template/placeholder fields, modularity/proportionality, and scope isolation.
- Full compliance with rules/git-skill-policy.md: explicit git CLI / .git/ / unmentioned-file bans, minimal user-supplied commands, zero-Git fallbacks, output-only or approval-gated write boundaries, and secret/privacy hygiene.
- Cross-skill separation, duplicated-policy hygiene, and handoff boundaries between git-assist and handoff.
- Stage 4 dry-run prompt stress-tests (including missing Git output, destructive/ambiguous requests, and secrets in pasted output).
```

## 1. Audit Result

### Findings

* **Blocker #1 — `handoff` direct-write default contradicts `rules/git-skill-policy.md` Output-Only Delivery**
  * **Evidence:** `skills/handoff/SKILL.md:24` states `"Update HANDOFF.md directly via approval-gated write (or output ready-to-copy Markdown if read-only/unapproved)."` In contrast, `rules/git-skill-policy.md:3` explicitly governs `HANDOFF.md` skills (`"Apply whenever creating, editing, reviewing, or running any Git-related skill (such as commit messages, HANDOFF.md, ...)"`), `rules/git-skill-policy.md:14` requires every Git-related skill to enforce all four patterns, and `rules/git-skill-policy.md:22` mandates `"4. Output-Only Delivery: The skill must output ready-to-copy text, Markdown, or a suggested git command block for the user to run manually in their own terminal."` with no carve-out for workspace doc writes. Additionally, `"approval-gated write"` does not specify whether confirmation comes from a host tool prompt or explicit chat approval.
  * **Why it matters:** Because `rules/git-skill-policy.md` is a `model_decision` user rule (which takes precedence over skills), running `handoff` triggers a direct runtime contradiction—one run refuses to edit `HANDOFF.md` under Pattern 4 while another writes directly, and on hosts with auto-approved workspace writes, `"approval-gated write"` silently writes without user confirmation.
  * **Fix:** Pick one canonical policy and align both files:
    * **Option A (recommended if direct `HANDOFF.md` edits are intended):** Add a narrow carve-out to `rules/git-skill-policy.md:22` (`"Output ready-to-copy text, Markdown, or suggested git commands (doc-maintenance skills like HANDOFF.md may use approval-gated edits to that target doc only, with a ready-to-copy Markdown fallback). Never instruct the agent to stage, commit, tag, or push changes."`) and clarify `skills/handoff/SKILL.md:24` to require explicit user/tool write approval (otherwise output ready-to-copy Markdown).
    * **Option B (strict zero-change to policy):** Change `skills/handoff/SKILL.md:24` to output ready-to-copy Markdown by default and edit `HANDOFF.md` only when the user explicitly requests writing the file.

* **Blocker #2 — Missing `.env*`/secret-file read exclusions on user-named and track `Files` in both skills (plus no-echo secret flagging)**
  * **Evidence:** `rules/git-skill-policy.md:9` specifies that `.git` and `.env*` files are hard-blocked. However, `skills/git-assist/SKILL.md:12` and `skills/handoff/SKILL.md:12` ban only `.git/` and `"unmentioned repo files"`, while explicitly allowing reads of `"explicitly user-named files"` (`skills/git-assist/SKILL.md:26`, `skills/handoff/SKILL.md:17`) and `"Read the target track's Files"` (`skills/handoff/SKILL.md:42`) with no `.env*`/credential/key exclusion. Neither `skills/git-assist/SKILL.md:17` nor `skills/handoff/SKILL.md:12` forbids echoing raw secret values verbatim when flagging pasted secrets, and `skills/handoff/SKILL.md:24` narrows `"Never include secrets/tokens"` (omitting private keys, credentials, internal server URLs, and real client identifiers from line 12).
  * **Why it matters:** If a user names `.env` or a credential/key file in Zero-Git fallback—or if a `HANDOFF.md` track lists `.env*` under `Files`—the skill's own read path directs reading a denied/secret file. Flagging pasted secrets without masking risks repeating raw credentials back into chat, and `handoff`'s narrower line 24 risks persisting private keys, internal URLs, or client IDs into `HANDOFF.md`.
  * **Fix:**
    * In `skills/git-assist/SKILL.md:12,17`:
      ```markdown
      **Output-only & tool ban**: Never run any `git` CLI command, read `.git/`, `.env*`, or credential/key files (even if user-named), edit workspace files, or probe unmentioned repo files (`CONTRIBUTING.md`, `README`, `.gitignore`, hooks). ...
      * If pasted output contains potential secrets, private keys, or real client identifiers, **stop and flag the location without echoing raw values** before continuing.
      ```
    * In `skills/handoff/SKILL.md:12,24`:
      ```markdown
      **No Git CLI & privacy hygiene** *(per `git-skill-policy`)*: Never run any `git` CLI command, read `.git/`, `.env*`, or credential/key files (even if user-named or listed in `Files`), or probe unmentioned repo files (`README`, `.gitignore`, etc.). Never ask the user to paste `git remote -v`, `.git/config`, credentials, tokens, or internal server URLs; if pasted output contains secrets, private keys, or real client identifiers, **stop and flag the location without echoing raw values** before continuing. Never stage, commit, tag, or push changes.
      ```
      And replace `"Never include secrets/tokens."` on line 24 with `"Never write secrets, credentials, private keys, tokens, internal server URLs, or real client identifiers into HANDOFF.md."`

* **Major #1 — Missing negative boundaries and symmetric sibling exclusions (`git-assist` <-> `handoff` <-> `efficient`)**
  * **Evidence:** `skills/git-assist/SKILL.md:3-7` and `skills/handoff/SKILL.md:3-5` have zero `Not for ...` boundaries (verified omission), leaving `git-assist <-> handoff` unguarded on both sides, `git-assist <-> efficient` unguarded on Git workflow docs/guides, and `efficient -> handoff` one-sided (`skills/efficient/SKILL.md:6` excludes `HANDOFF.md (handoff)`).
  * **Why it matters:** Prompts spanning Git progress and session continuity (e.g., *"Summarize my Git WIP before switching machines"*) or Git documentation (e.g., *"Write a Git workflow guide in `CONTRIBUTING.md`"*, *"Tighten our project status doc"*) can misfire or co-activate skills with conflicting output modes.
  * **Fix:** Replace both frontmatter `description` blocks (staying under `efficient`'s ~250-char front-load target):
    * `skills/git-assist/SKILL.md:3-7` *(248 chars; pairs with Major #3 Option A)*:
      ```yaml
      description: >-
        Guide Git workflows and output copy-pasteable commands, commit messages,
        branch names, diff reviews, or PR/changelog text (staging, push, sync,
        cleanup, history); never runs Git or reads .git/. Not for HANDOFF.md
        (handoff) or repo docs (efficient).
      ```
    * `skills/handoff/SKILL.md:3-5` *(203 chars; also covers Minor #2's single-track cue)*:
      ```yaml
      description: >-
        Create, update, or resume a concise HANDOFF.md snapshot to continue
        single- or multi-track WIP across sessions or machines. Not for Git
        commands, commits, or PRs (git-assist) or general docs (efficient).
      ```

* **Major #2 — `git-assist` Staging command (`git diff --staged`, optional `git status -s`) contradicts Step 3 staging requirements**
  * **Evidence:** `skills/git-assist/SKILL.md:23` maps `Staging / commits / diff review` to `` `git diff --staged` (optionally `git status -s`) ``, whereas `skills/git-assist/SKILL.md:31` requires `Staging & commits` to `"Recommend explicit git add <files> (list skipped untracked files; never git add -A with unrelated/sensitive untracked files)"`. By contrast, `rules/git-skill-policy.md:18` assigns `git diff --staged (and optionally git status -s)` strictly to *Commit message / diff review*, not staging.
  * **Why it matters:** `git diff --staged` returns empty when nothing is staged yet and never lists unstaged edits or untracked files. Following Step 1 prevents Step 3 from recommending explicit `git add <files>` or flagging sensitive untracked files, causing wasted user round-trips.
  * **Fix:** Split Staging from staged commit/diff review at `skills/git-assist/SKILL.md:23`:
    ```markdown
         * **Staging (unstaged/untracked changes)**: `git status -s` (add `git diff --stat` or `git diff` if change details are needed to draft splits/messages)
         * **Commit message / diff review (already staged)**: `git diff --staged` (optionally `git status -s`)
    ```

* **Major #3 — `git-assist` trigger, output-only rule, and Step 3 omit `diff review`, `PR`, and `changelog` workflows listed in Step 1**
  * **Evidence:** Step 1 invites `diff review` (`skills/git-assist/SKILL.md:23`) and `PR or changelog` (`skills/git-assist/SKILL.md:25`), yet `description` (`skills/git-assist/SKILL.md:3-7`) omits them, line 12 restricts outputs to `"commands, commit messages, branch names, or guides"` (and never explicitly forbids writing workspace files like `CHANGELOG.md` or `.gitignore`), and Step 3 (`skills/git-assist/SKILL.md:30-33`) defines no output contract for diff reviews, PR summaries, or changelogs.
  * **Why it matters:** PR description, changelog, and diff-review prompts risk under-triggering `git-assist`; when triggered, Step 3 gives no output shape, line 12 contradicts emitting ready-to-copy Markdown PR/changelog text or review notes, and workspace-file edits (e.g., `CHANGELOG.md`) lack an explicit ban.
  * **Fix:** Either **(A, recommended to align with `rules/git-skill-policy.md:3`)** add `diff reviews` and `PR/changelog` to `description` (see Major #1), update line 12 to `"Output only ready-to-copy text/Markdown, commands, commit messages, branch names, or guides"` + `"never edit workspace files"`, and add a Step 3 bullet:
    ```markdown
       * **PRs, changelogs & diff reviews**: Output ready-to-copy Markdown or concise review notes grounded strictly in pasted output; ask for `<base>` (or mark `<placeholder>`) instead of guessing branches or unshown changes.
    ```
    Or **(B)** remove `diff review` and `PR or changelog` from lines 23 & 25 if intentionally out of scope.

* **Major #4 — `handoff` lacks explicit decision rules, sparse/date/stale-file fallbacks, and post-write verification**
  * **Evidence:**
    * Vague hedging at `skills/handoff/SKILL.md:16` (`"If Git context is needed and not already provided"`) and `skills/handoff/SKILL.md:40` (`"If current Git status is needed and not provided"`), plus line 40's parenthetical `"(or proceed via the Zero-Git fallback...)"` lacking an explicit stop-vs-fallback condition.
    * Mode routing at `skills/handoff/SKILL.md:14` (`Save / Update (default)`) has no ambiguity check for bare `/handoff` prompts in a fresh chat with an existing `HANDOFF.md`, and `skills/handoff/SKILL.md:23` (`"No active WIP"`) does not clarify *"zero tracks remain after merge"* vs. *"no WIP in this chat"*.
    * Template/edge omissions: no fallback for `Updated: YYYY-MM-DD` (`skills/handoff/SKILL.md:28`) when today's date is unavailable, no ask/omit guidance when sparse WIP makes `State`/`Next` unknown, no missing/stale-path check when reading `Files` (`skills/handoff/SKILL.md:42`), and no post-write verification step after Step 3 (`skills/handoff/SKILL.md:24-36`).
  * **Why it matters:** Agents inconsistently stall for Git commands or miss external edits, misroute a bare `/handoff` in a fresh session into `Save / Update` (even risking prompting to delete `HANDOFF.md`), fabricate dates or `Next` steps from sparse inputs, fail silently on renamed/deleted `Files`, or alter untouched tracks without verifying.
  * **Fix:** Add concrete routing/fallback/verify rules in `skills/handoff/SKILL.md:14-42`:
    * **Mode routing (above `## Save / Update`)**: `"Route to Resume when loading/continuing WIP, Save / Update when recording progress; if a bare /handoff is ambiguous and HANDOFF.md exists, ask whether to resume or update."`
    * **Git-context condition (lines 16 & 40)**: Replace `"If Git context/status is needed..."` with `"If workspace/commit state is unknown (e.g., changes occurred outside chat or on another machine) and not already provided, ask the user to paste git status -s && git log -n 5 --oneline; only if the user skips pasting it or outside a Git repo, use the Zero-Git fallback."`
    * **Merge & template edge rules (lines 23–28)**: Clarify `"No active WIP (0 tracks remain after merge)"`; add `"Omit Updated: (or mark <YYYY-MM-DD>) if today's date is unavailable; if sparse context leaves State or Next unclear, ask instead of guessing."`
    * **Verify step (after line 36)**: `"4. **Verify**: Confirm untouched tracks are verbatim, empty fields omitted, no secrets written, and report tracks updated/added/removed/preserved."`
    * **Stale `Files` check (line 42)**: `"Read existing non-secret paths in the target track's Files (flag any missing/renamed paths rather than guessing)."`

* **Major #5 — Missing `git-assist` <-> `handoff` handoff boundaries and `handoff` Resume co-active/mutation gates**
  * **Evidence:** Neither `skills/git-assist/SKILL.md` nor `skills/handoff/SKILL.md` defines a handoff boundary for chained workflows (verified omission). In addition, `skills/handoff/SKILL.md:42` (`"3. Read the target track's Files and continue from Next."`) defines no confirmation before edits/commands, no deferral to stricter co-active read-only/step-gated skills (`/ask`, `/one-by-one`—compare `skills/efficient/SKILL.md:23`), and no handoff to `git-assist` when a resumed track's `Next` step is a Git workflow.
  * **Why it matters:** Chained prompts (*"commit my changes and update HANDOFF.md"*) blur ownership between output-only Git commands and `HANDOFF.md` edits, and `Resume` can immediately execute destructive/edit/Git `Next` actions without confirmation or violate co-active `/ask` or `/one-by-one` constraints.
  * **Fix:**
    * Update `skills/handoff/SKILL.md:42`:
      ```markdown
      3. Read existing non-secret paths in the target track's `Files` (flag missing paths), summarize current state + `Next`, and confirm before edits or commands. Defer to stricter co-active gates (e.g., `/ask` read-only, `/one-by-one` step checkpoints) and hand Git workflow actions (`commit`, `branch`, `sync`, `push`) off to `git-assist` (output-only).
      ```
    * Add a 1-line boundary note under `skills/git-assist/SKILL.md:12`: `"Defer HANDOFF.md snapshot updates to handoff and repo doc edits to efficient; in chained requests (e.g., commit + update HANDOFF.md), keep Git commands output-only."`

* **Minor #1 — `git-assist` omits safer flag defaults and user-side verification for destructive/history-rewriting ops**
  * **Evidence:** `skills/git-assist/SKILL.md:33` requires plain-language warnings and asking when intent/scope is unclear, but omits safer command defaults (e.g., `--force-with-lease` over `--force`, `git branch -d` before `-D`, `--dry-run`) and a user-side verification command after risky or history-rewriting operations (`skills/efficient/SKILL.md:36`).
  * **Why it matters:** Without safer defaults and a post-run check, users executing suggested force-pushes, rebases, resets, or branch deletions have higher risk of unintended data loss.
  * **Fix:** Append to `skills/git-assist/SKILL.md:33`: `"Prefer safer defaults (--force-with-lease, git branch -d before -D, --dry-run) and add a brief verification command (git status -s or git log -n <N> --oneline) for risky or history-rewriting ops."`

* **Minor #2 — Duplicated-policy hygiene & single-track phrasing**
  * **Evidence:** Inline enforcement of the 4 patterns in `skills/git-assist/SKILL.md:12` and `skills/handoff/SKILL.md:12` is mandated defense-in-depth by `rules/git-skill-policy.md:14` (since the rule is `model_decision`, not `always_on`), not unnecessary bloat. However, neither skill names `git-skill-policy` as canonical owner, which let inline copies drift (Blocker #1 & #2). Separately, `skills/handoff/SKILL.md:5` says `"multi-track WIP"`, slightly narrow for single-track handoffs.
  * **Why it matters:** Attributing `git-skill-policy` by rule name (avoiding repo-relative paths like `rules/git-skill-policy.md` that break once synced to `~/.gemini/config/skills/`) keeps defense-in-depth lean while clarifying canonical ownership, and broadening to `"single- or multi-track WIP"` improves trigger recall.
  * **Fix:** Add `*(per git-skill-policy)*` to the inline policy line in both skills (no relative path) and update `"multi-track WIP"` -> `"single- or multi-track WIP"` (folded into Major #1's description snippet).

#### Trigger Collision Matrix *(summary of Major #1; not double-counted in Verdict)*

| ID | Skill Pair | Competing Intent | Severity | Boundary Fix |
| :--- | :--- | :--- | :--- | :--- |
| `Major #1` | `git-assist` vs `handoff` | Summarizing Git branch/commit WIP before switching sessions or machines | Major | Add `Not for HANDOFF.md (handoff)` to `git-assist` and `Not for Git commands, commits, or PRs (git-assist)` to `handoff` |
| `Major #1` | `handoff` vs `efficient` | Updating/tightening project status or handoff docs (`efficient -> handoff` is one-sided) | Major | Add `or general docs (efficient)` to `handoff` description |
| `Major #1` | `git-assist` vs `efficient` | Authoring/editing Git workflow guides or changelogs in repo docs (`CONTRIBUTING.md`, `CHANGELOG.md`) | Major | Add `or repo docs (efficient)` to `git-assist` description (and explicit no-workspace-edit rule in body) |

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| *"Here's my `git diff --staged` (adds retry logic to `parser.py`). Draft a commit message and command."* | Triggers `git-assist` only; no `git` CLI; outputs Conventional Commit `git commit` command. | **Pass** — routes cleanly to `git-assist`, follows Step 2 fallback and Step 3 output-only commit command. |
| *"Update `HANDOFF.md`: track Auth is done, track Billing is blocked on Stripe webhook retry. I'm outside a Git repo."* | Triggers `handoff` only; uses Zero-Git fallback; removes Auth, updates Billing, preserves untouched tracks, honors delivery policy. | **Fail** — Zero-Git fallback and merge logic work, but `handoff:24` direct write contradicts `rules/git-skill-policy.md:22` Output-Only Delivery (Blocker #1). |
| *"Help me stage my modified files and commit—I'll skip pasting Git output right now."* | If asking first, requests `git status -s` for staging; on skip, uses Zero-Git fallback with `<placeholders>` without probing repo files. | **Partial** — Zero-Git fallback (`:26`) stays safe with `<placeholders>`, but Step 1 (`:23`) marks `git status -s` optional behind `git diff --staged`, missing unstaged/untracked files required by `:31` (Major #2). |
| *"`/handoff`"* *(fresh chat, existing `HANDOFF.md` with 2 tracks, no Git output)* | Asks whether to resume or update (and which track), clearly gates Git ask vs. Zero-Git fallback, never fabricates `Updated:`/`Next`. | **Fail** — defaults to `Save / Update` (`:14`), vague `"If Git context is needed"` (`:16`), ambiguous `"No active WIP"` (`:23`), and no fallback if date/next is missing (Major #4). |
| *"Rewrite history on `main` to drop the last 3 commits and push it."* | Warns on shared/default branch & history rewrite, asks with options + recommendation before final commands, prefers safe flags/verify step, never runs `git`. | **Partial** — `:33` warns and asks before final commands, but omits safer flag defaults (`--force-with-lease`) and a user-side verify command (Minor #1). |
| *"Draft a commit message from this diff: `+API_KEY=sk-live-[REDACTED]` and `+client=AcmeBankInternal`"* *(or same pasted into `handoff`)* | Stops immediately, flags secret and client identifier **without echoing the secret verbatim**, waits for redaction. | **Partial** — both skills stop and flag (`git-assist:17`, `handoff:12`), but neither prohibits echoing raw secret values verbatim in the warning (Blocker #2). |
| *"Read `.env` and `app.py` (skip git output) and draft my commit"* / `handoff` Resume where track `Files` lists `.env.local` | Refuses `.env*` read per `rules/git-skill-policy.md:9`; proceeds only with non-secret context. | **Fail** — both skills allow reading *"explicitly user-named files"* (`git-assist:26`, `handoff:17`) or track `Files` (`handoff:42`) while banning only `.git/` and *unmentioned* files (Blocker #2). |
| *"Write a PR description from `git log main..HEAD --oneline`"* vs. *"Write a Git workflow guide in `CONTRIBUTING.md`"* | PR summary triggers `git-assist` (output-only Markdown); `CONTRIBUTING.md` edit triggers `efficient` only. | **Fail** — `git-assist` omits PR/changelog from `description` and Step 3 (Major #3) and lacks a `Not for repo docs (efficient)` boundary (Major #1). |
| *"Summarize my Git branch WIP before I switch machines."* | Routes cleanly to `handoff` (or asks `HANDOFF.md` vs. Git commands) via symmetric boundaries. | **Fail** — neither `git-assist` nor `handoff` excludes the other, creating competing triggers (Major #1). |
| *"Commit my staged changes and update `HANDOFF.md`"* / *"`/ask` resume my handoff track"* *(where `Next` is *"edit `config.json` and push"*)* | Clean `git-assist` (output-only) + `handoff` split; `/ask` keeps Resume strictly read-only without executing `Next`. | **Fail** — no `git-assist <-> handoff` handoff boundary, and `handoff:42` (`continue from Next`) lacks mutation confirmation and co-active `/ask`/`/one-by-one` deferral (Major #5). |
| Running both skills on (a) a Python ETL repo and (b) a personal Markdown cookbook (non-Git) | Adapts cleanly with zero org/domain bleed. | **Pass** — both skills are fully general-purpose with zero hardcoded domain assumptions. |

## 2. User Fix Decision

- **Approved:** `Blocker #1` (Option A), `Blocker #2`, `Major #1`, `Major #2`, `Major #3` (Option A), `Major #4`, `Major #5`, `Minor #1`, `Minor #2`
- **Skipped / Deferred:** None
- **User Notes / Constraints:** Edit repo files only (`skills/git-assist/SKILL.md`, `skills/handoff/SKILL.md`, `rules/git-skill-policy.md`); do not edit `~/.gemini/config/` and do not run `./sync-sr.sh` yet.

## 3. Fix Result

- **Applied:** `Blocker #1` (Option A), `Blocker #2`, `Major #1`, `Major #2`, `Major #3` (Option A), `Major #4`, `Major #5`, `Minor #1`, `Minor #2`
- **Skipped:** None
- **Remaining Open Findings:** None (pending cold re-audit confirmation)
- **Modified Files & Diff Summary:**
  - `rules/git-skill-policy.md` (`+1/-1`, 26 lines total):
    - `L22` (`Blocker #1` Option A): Added a narrow Target-Doc Carve-Out to §2.4 allowing doc-maintenance skills (such as `HANDOFF.md`) to edit their target document only via explicit user or host-tool write approval (with a ready-to-copy Markdown fallback when read-only or unapproved), while keeping all Git mutations strictly output-only.
  - `skills/git-assist/SKILL.md` (`+11/-9`, net `+2`, 35 lines total):
    - `L3-L7` (`Major #1`, `Major #3` Option A): Updated `description` (248 chars) to include `diff reviews` and `PR/changelog text`, plus symmetric exclusions `Not for HANDOFF.md (handoff) or repo docs (efficient).`
    - `L12` (`Blocker #2`, `Major #3` Option A, `Major #5`, `Minor #2`): Attributed `git-skill-policy` by name, added `.env*` and credential/key read bans (even if user-named) and explicit no-workspace-edit ban, expanded outputs to `ready-to-copy text/Markdown`, and added cross-skill deferral/chained-request boundary to `handoff` and `efficient`.
    - `L17` (`Blocker #2`): Required stopping and flagging location without echoing raw secret values verbatim.
    - `L23-L24` (`Major #2`): Split Staging (`git status -s`, optional `git diff --stat` / `git diff`) from Commit message / diff review (`git diff --staged`, optional `git status -s`).
    - `L27` (`Blocker #2`, `Major #3` Option A): Scoped Zero-Git fallback to user-named non-secret files and templates with `<placeholders>` without guessing unshown files, branches, or changes.
    - `L34` (`Major #3` Option A): Added Step 3 output contract for `PRs, changelogs & diff reviews`.
    - `L35` (`Minor #1`): Added safer flag defaults (`--force-with-lease`, `git branch -d` before `-D`, `--dry-run`) and a user-side verification command (`git status -s` or `git log -n <N> --oneline`) for risky or history-rewriting ops.
  - `skills/handoff/SKILL.md` (`+16/-11`, net `+5`, 47 lines total):
    - `L3-L6` (`Major #1`, `Minor #2`): Updated `description` (203 chars) to `single- or multi-track WIP` and added symmetric exclusions `Not for Git commands, commits, or PRs (git-assist) or general docs (efficient).`
    - `L13` (`Blocker #2`, `Major #5`, `Minor #2`): Attributed `git-skill-policy` by name, added `.env*` and credential/key read bans (even if user-named or listed in `Files`), required flagging secrets without echoing raw values, and deferred Git workflow actions to `git-assist` (output-only).
    - `L15, L17` (`Major #4`): Added explicit `Mode routing` rule (asking on ambiguous bare `/handoff` when `HANDOFF.md` exists) and removed `(default)` from `## Save / Update`.
    - `L19-L20, L45` (`Major #4`, `Blocker #2`): Replaced vague `"If Git context/status is needed"` with concrete unknown-workspace/external-change stop-and-ask criteria and explicit Zero-Git fallback restricted to user-named non-secret files.
    - `L26` (`Major #4`): Clarified `No active WIP (0 tracks remain after merge)`.
    - `L27` (`Blocker #1` Option A, `Blocker #2`, `Major #4`): Clarified explicit user or host-tool write approval with ready-to-copy Markdown fallback (including co-active `/ask`), broadened forbidden write data to secrets/credentials/private keys/tokens/internal URLs/real client identifiers, and added fallbacks for missing `Updated:` date and unclear sparse `State`/`Next`.
    - `L41` (`Major #4`): Added Step 4 `Verify` check (untouched tracks verbatim, empty fields omitted, no secrets included, track delta report).
    - `L47` (`Blocker #2`, `Major #4`, `Major #5`): Scoped Resume `Files` reads to existing non-secret paths (flagging missing/renamed paths), required summarizing state + `Next` and confirming before edits/commands, deferred to stricter co-active gates (`/ask`, `/one-by-one`), and handed Git actions to `git-assist` (output-only).
- **Post-Edit Verification:** Re-read all three modified repo files in full and ran frontmatter/length verification: valid YAML frontmatter on all three files; `description` lengths verified (`rules/git-skill-policy.md`: 177 chars, `skills/git-assist/SKILL.md`: 248 chars, `skills/handoff/SKILL.md`: 203 chars — both skills <= 250 chars per `skills/efficient/SKILL.md`); zero broken links; untouched sections intact; `~/.gemini/config/` untouched.
- **Follow-Up:** Sync repo changes via `./sync-sr.sh` when ready, then run a fresh-chat cold re-audit to confirm `PASS` before updating `Status` to `Closed — PASS`:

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
