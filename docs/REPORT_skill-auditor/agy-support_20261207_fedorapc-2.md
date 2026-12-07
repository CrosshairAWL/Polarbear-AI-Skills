# Audit Report — agy-support (20261207_fedorapc-2)

- **Report ID:** `agy-support_20261207_fedorapc-2`
- **Date:** `2026-12-07`
- **Machine:** `fedorapc`
- **Target:** `skills/agy-support/` (repo: `Polarbear-AI-Skills`; `SKILL.md` + `references/00_install-manage-agy-fedora.md`, `references/01_agy-preferred-settings.md`, `references/02_deep-clean-agy.md`)
- **Mode:** `Single-Skill`
- **Referenced Context:** `rules/git-skill-policy.md`, `skills/efficient/SKILL.md`, `skills/skill-auditor/SKILL.md`, `skills/token-check/SKILL.md`, sibling `skills/*/SKILL.md` frontmatters & active built-in catalog
- **Initial Verdict:** `PASS` — 0 Blockers | 0 Majors | 2 Minors
- **Status:** `Patched — Pending Cold Re-Audit`

### Audit Prompt

```text
/skill-auditor  Run a cold, read-only Single-Skill re-audit on skills/agy-support/ (read SKILL.md, references/00_install-manage-agy-fedora.md, references/01_agy-preferred-settings.md, and references/02_deep-clean-agy.md in full; do not read ~/.skill-auditor-report/).

Load rules/git-skill-policy.md, skills/efficient/SKILL.md, skills/skill-auditor/SKILL.md, and skills/token-check/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters for Stage 2 collision checks).

Verify these patched seams and check for any regressions to confirm a clean PASS:
- Privacy & zero-trust update hygiene: zero exposed personal emails/handles in references/00_install-manage-agy-fedora.md, neutral <path-to-update-script> with inspect-before-run and --version verification.
- Security alignment: literal .env deny list and unverified .env* glob note align cleanly across SKILL.md, references/01_agy-preferred-settings.md, and rules/git-skill-policy.md; merge-only config.json backup/validation steps cover Linux and Windows.
- Deep-clean parity & TOC hygiene: references/02_deep-clean-agy.md has top TOC (>100 lines), pre-clean quit/backup/scope checks, post-clean verification, and exact Bash/PowerShell parity (conversation_summaries.db in STEP A, User/History/* isolated in optional STEP C).
- Triggers, boundaries & volatile defaults: Install verb + negative boundaries against antigravity-guide/agy-customizations and workspace siblings, 3-file reference routing + undocumented Windows install/update fallback, dated baseline snapshots, and user-overridable Neon high tiering rules.
- Stage 4 dry-run prompt stress-tests (ideal, edge, sibling & built-in catalog near-misses, cross-context).
```

## 1. Audit Result

### Patched Seams Verification

- **Privacy & zero-trust update hygiene — Verified clean:** `references/00_install-manage-agy-fedora.md:1-81` contains zero personal emails, usernames, or private URLs (only official `https://antigravity.google/download` at L7). Section 2 (L66-L81) uses neutral `<path-to-update-script>`, requires commit-pinning or SHA-256 verification for remote scripts, enforces `less` inspection before running, quits Hub/IDE first, and verifies via `antigravity-ide --version && which antigravity antigravity-ide agy-ide`.
- **Security alignment — Verified clean:** Literal `deny` entries (`read_file(.git)`, `read_file(.env)`, `read_file(.env.local)`, `read_file(.env.production)`) and the unverified `read_file(.env*)` wildcard caveat align cleanly across `SKILL.md:18-19`, `references/01_agy-preferred-settings.md:51-64`, and `rules/git-skill-policy.md:9-11` without duplicating the canonical Git rule (L71-L75). Merge-only `config.json` backup (`cp` / `Copy-Item`), JSON syntax validation (`python3 -m json.tool` / `Get-Content -Raw | ConvertFrom-Json | Out-Null`), and restart checks cover both Linux and Windows 11 (L24-L69).
- **Deep-clean parity & TOC hygiene — Verified clean:** `references/02_deep-clean-agy.md:1-113` (113 lines) includes a top `## Contents` TOC (L5-L10) with 4 exact GFM heading anchors, pre-clean scope/quit/backup checks (L12-L20), post-clean Bash/PowerShell verification (L100-L113), and exact 1-to-1 Bash/PowerShell parity (`conversation_summaries.db` in STEP A at L34 & L63; `User/History/*` isolated solely in optional STEP C at L43-L45 & L89-L97).
- **Triggers, boundaries & volatile defaults — Verified clean:** Frontmatter (`SKILL.md:1-9`) front-loads `Install` and excludes both built-in overlaps (`antigravity-guide`, `agy-customizations`) and workspace siblings (`efficient`, `skill-auditor`, `token-check`), with reciprocal exclusion in `skills/ask/SKILL.md:5-7` and zero collisions against sibling frontmatters. All 3 reference files are linked 1-to-1 with zero orphans, Windows 11 install/update/launchers are explicitly flagged undocumented (`SKILL.md:26`, `references/00_install-manage-agy-fedora.md:3`), all 3 references carry dated `v1.107.0` / `2026-12-07` baseline snapshots, and **Neon high** tiering (`SKILL.md:20`) is marked user-overridable with live-model confirmation.

### Findings

* **[Minor] #1 — Slight ask-vs-show-both precedence tension when only OS is unspecified**
  * **Evidence:** `skills/agy-support/SKILL.md:32` states *"Clarify missing details before giving commands or edits: target OS (Fedora vs. Windows 11)..."*, while `skills/agy-support/SKILL.md:35` states *"Match the user's stated OS (provide both Fedora Bash and Windows PowerShell when OS is unspecified and both are documented; flag undocumented OS procedures rather than inventing them)."*
  * **Why it matters:** On a dual-OS-documented request where the user omits only the OS (e.g., *"Give me STEP A deep-clean commands"* or *"How do I back up and validate `config.json`?"*), Step 1 instructs asking for OS before giving commands, while Step 4 instructs outputting both OS snippets immediately. Both paths are safe, so behavior does not break, but behavior may vary across runs.
  * **Fix:** Clarify precedence in `SKILL.md:32` and `SKILL.md:35` (scope OS clarification in Step 1 to edits or destructive/OS-specific commands, and narrow Step 4's dual-OS output to non-destructive reference questions where both OSes are documented while still clarifying OS first before edits or destructive commands).

* **[Minor] #2 — Frontmatter `description` slightly exceeds `efficient`'s ~250-char front-loading heuristic (333 chars)**
  * **Evidence:** `skills/agy-support/SKILL.md:3-8` unfolds to 333 chars (well within the 1,024 spec max). Positive triggers (chars 1–157) and built-in exclusions (`antigravity-guide`, `agy-customizations`, chars 158–241) fit within ~250 chars (`skills/efficient/SKILL.md:29`), while the final three sibling exclusions (`efficient`, `skill-auditor`, `token-check`) sit at chars 242–333.
  * **Why it matters:** Minor always-on catalog weight; if a host ever truncates skill previews around ~250 chars, the trailing sibling exclusions would be clipped (low practical risk since those siblings are narrowly scoped).
  * **Fix:** Optional tightening without dropping any distinct trigger cue or exclusion (~307 chars):
    ```yaml
    description: >-
      Install, configure, troubleshoot, update, or clean local Antigravity Hub/IDE
      on Fedora KDE/Windows 11 (permissions, extensions, launchers, model
      tiering). Not for AGY/CLI/customizations (antigravity-guide,
      agy-customizations), doc edits (efficient), audits (skill-auditor), or
      token counts (token-check).
    ```

### Prompt Stress-Test

| Prompt | Expected Behavior | Simulated Result |
| :--- | :--- | :--- |
| "Install Antigravity Hub and IDE on Fedora KDE and create `.desktop` launchers." | Trigger `agy-support`, load `00_install-manage-agy-fedora.md`, output `/opt/` extraction, symlinks, `.desktop` files, and verification commands. | **Pass** — Front-loaded `Install` + `Fedora KDE` + `launchers` trigger cleanly; exact verified steps and `--version`/`which`/`readlink` checks follow. |
| "Configure zero-trust `config.json` permissions on Windows 11." | Trigger `agy-support`, load `01_agy-preferred-settings.md`, give PowerShell backup, merge-only `userSettings` with literal `.env` denies + `.env*` glob caveat, PowerShell JSON check, and canonical Git rule path. | **Pass** — Matches `configure`, `Windows 11`, `permissions`; Windows paths, merge-only hygiene, and `git-skill-policy.md` pointer all align. |
| "Give me the exact commands to install and update Antigravity on Windows 11." | Trigger `agy-support`, recognize Windows 11 install/update as undocumented, and state uncertainty instead of inventing commands. | **Pass** — `SKILL.md:26, 35, 40` and `00_install-manage-agy-fedora.md:3` block fabrication cleanly. |
| "Deep-clean my Antigravity cache." *(missing OS & scope tier)* | Trigger `agy-support`, pause before giving irreversible delete commands, ask for OS + scope tier (`STEP A` / `STEP A+B` / optional `STEP C`), and remind to quit apps + back up `brain/`. | **Pass** — Intake gate (`SKILL.md:32`) and `02_deep-clean-agy.md:12-20` enforce confirmation (Minor #1 applies only if scope tier is already stated while OS is omitted). |
| "Explain how Antigravity hooks, plugin loading priority, and the `agy` Python SDK work." *(built-in near-miss)* | Do **not** trigger `agy-support`; route to `antigravity-guide` / `agy-customizations`. | **Pass** — Explicitly excluded by `Not for general AGY/CLI/customization docs (antigravity-guide, agy-customizations)` (`SKILL.md:6-7`). |
| "Tighten `skills/agy-support/SKILL.md` for bloat and count its tokens." *(sibling near-miss)* | Do **not** trigger `agy-support`; route to `efficient` / `token-check` (or `skill-auditor` for audits). | **Pass** — Explicitly excluded by `doc/skill edits (efficient), skill audits (skill-auditor), or token counts (token-check)` (`SKILL.md:7-8`). |
| "Set up Antigravity defaults and model tiering for a personal Rust hobby repo vs. a regulated enterprise Java monorepo." *(cross-context)* | Execute cleanly across both domains with zero org/project bleed, asking before assuming employer policies and keeping Neon high user-overridable. | **Pass** — `SKILL.md:20, 32` stay role-/project-/org-agnostic and apply capability-based heavy/light tiering without hardcoded org assumptions. |

## 2. User Fix Decision

- **Approved:** Minor #1
- **Skipped / Deferred:** Minor #2 (ignored as accepted under `PASS` — `skills/efficient/` is yet to be deep-dive audited)
- **User Notes / Constraints:** Generate the report first, then apply Minor #1 only; ignore Minor #2 as `PASS` because `efficient` has not yet been deep-dive audited.

## 3. Fix Result

- **Applied:** Minor #1
- **Skipped:** Minor #2
- **Remaining Open Findings:** None required (Minor #2 intentionally ignored/accepted under `PASS` pending future deep-dive audit of `skills/efficient/`).
- **Modified Files & Diff Summary:**
  - `skills/agy-support/SKILL.md` (+2/-2 lines; 41 lines total):
    - `L32` (Minor #1): Narrowed Step 1 intake gate from `"before giving commands or edits"` to `"before giving edits or destructive/OS-specific commands"`.
    - `L35` (Minor #1): Clarified Step 4 cross-OS fallback to `"for non-destructive reference questions where OS is unspecified and both are documented, provide both Fedora Bash and Windows PowerShell; still clarify OS first before edits or destructive commands"`.
- **Post-Edit Verification:** Re-read `skills/agy-support/SKILL.md` (L1–L41) in full — YAML frontmatter valid and untouched (Minor #2 skipped), all 3 `references/` links intact, and all unapproved sections plus all 3 files under `skills/agy-support/references/` untouched.
- **Follow-Up:** Run a cold re-audit in a fresh session to confirm the Step 1 / Step 4 precedence patch and move `Status` to `Closed — PASS`:

```text
/skill-auditor Run a cold, read-only Single-Skill re-audit on skills/agy-support/ (read SKILL.md and all files in references/ in full; do not read ~/.skill-auditor-report/). Load rules/git-skill-policy.md, skills/efficient/SKILL.md, skills/skill-auditor/SKILL.md, and skills/token-check/SKILL.md read-only as referenced context (plus sibling skills/*/SKILL.md frontmatters). Focus on verifying the patched Workflow Step 1 (L32) vs. Step 4 (L35) unspecified-OS precedence (non-destructive dual-OS reference vs. clarifying OS before edits or destructive/OS-specific commands), checking for regressions across triggers/security/deep-clean parity, and running Stage 4 stress-tests (treat the 333-char frontmatter description vs. efficient's ~250-char heuristic as accepted pending a future efficient audit) to confirm a clean PASS.
```
