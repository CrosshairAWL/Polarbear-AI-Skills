# Skill Auditor User Guide

Human guide and terminology reference for [`skill-auditor`](../skills/skill-auditor/SKILL.md). This repo-only document is skipped by [`sync-sr.sh`](../sync-sr.sh) / [`sync-sr.ps1`](../sync-sr.ps1) and consumes **0 tokens** when `skill-auditor` runs.

## Where It Fits

| Skill | Role | Reads Target into Chat? | Edits Files? |
| :--- | :--- | :--- | :--- |
| [`token-check`](../skills/token-check/SKILL.md) | **Measure** token counts & weight flags (`tiktoken`) | No (script reads files) | Never |
| [`skill-auditor`](../skills/skill-auditor/SKILL.md) | **Diagnose** triggers, contradictions, bloat & collisions (or recommend audit prompts) | Yes (read-only by default) | Only on explicit Turn-2 order (or opt-in log to `~/.skill-auditor-report/`) |
| [`efficient`](../skills/efficient/SKILL.md) | **Write / Tighten** non-code docs & `SKILL.md` prose | Yes | When asked to write/edit |

## File Structure

```text
skills/skill-auditor/
├── SKILL.md                      # Synced: runtime contract, 4-stage pipeline, template, guardrails
└── references/
    ├── single-skill.md           # Synced: checklist for Single-Skill Mode (1 target)
    └── ecosystem.md              # Synced: checklist for Ecosystem Mode (2+ targets)

docs/skill-auditor.md             # Repo-only: this guide & glossary (not synced; 0 agent tokens)

~/.skill-auditor-report/          # User-home (outside repo): optional saved audit logs (<prefix>_<YYYYMMDD>[_<machine>]-<N>.md) & optional .machine ID
```

- **Synced runtime files** (`skills/skill-auditor/`): Loaded by the agent via progressive disclosure (`SKILL.md` first, plus whichever checklist matches the audit mode).
- **Repo-only docs** (`docs/`): For human reference; never synced and never loaded unless you explicitly point the agent there.
- **External report logs** (`~/.skill-auditor-report/`): Cross-OS user-home folder (`$HOME/.skill-auditor-report/` on Linux/macOS, `%USERPROFILE%\.skill-auditor-report\` on Windows) created automatically on explicit save approval if missing and permitted; optionally stores a one-line `.machine` ID (asked once on first save) to prevent cross-machine filename collisions, keeps audited repos clean, and is never auto-read during cold audits.

## How It Works (The 4 Stages)

1. **Stage 1 — Intake, Mode & Dependencies**: Picks the mode (`Single-Skill`, `Ecosystem`, or `Targeted`), reads only the required target files, loads referenced rules/parent skills read-only, and scans sibling `SKILL.md` frontmatters when Stage 2 collision checks are in scope *(lazy-loading `references/` in Ecosystem Mode)*.
2. **Stage 2 — Trigger & Boundary Audit**: Checks YAML `name` and `description` for misfire traps, missing negative exclusions, and collisions with sibling skills.
3. **Stage 3 — Instruction & Architecture Review**: Checks the full body and links against `single-skill.md` or `ecosystem.md` (contradictions, bloat, volatile/unverified assumptions, scope bleed, upstream rules).
4. **Stage 4 — Prompt Stress-Test (Dry Run)**: Simulates 3–4 prompts (ideal match, edge case, near-miss, cross-context) against the skill's exact wording *(skipped for structural-only Targeted checks)*.

## Terminology Glossary

| Term | Meaning |
| :--- | :--- |
| **Turn 1 (Audit)** | Default read-only pass. Outputs findings (`<skill/file>:<line>`, impact, copy-paste fix), stress-test results, a brief `Recommended next move` triage, and a one-line offer to save the report log — without editing any files. |
| **Turn 2 (Selective Apply)** | Optional follow-up where you explicitly approve finding IDs to patch (e.g., *"Apply Major #1, skip Minor #1"*). Edits **only** approved items, re-reads to verify YAML/links, and summarizes what changed. |
| **Optional Report Log** | Opt-in Markdown log written outside `skills/` (default: `~/.skill-auditor-report/<prefix>_<YYYYMMDD>[_<machine>]-<N>.md` — `<target-slug>` for 1 target, `ecosystem-<sorted-slugs>` joined by `+` for 2–3 targets, `ecosystem-<repo-or-dir-slug>` for 4+) only on explicit approval. Checks whether `~/.skill-auditor-report/` exists and creates it if missing and permitted (otherwise asks the user to create it or outputs copy-paste Markdown). On first save per machine, asks once for an optional short lowercase machine ID (or `none`) and saves it to `~/.skill-auditor-report/.machine` for automatic reuse in future filenames and the `Machine` header. Includes a fenced `### Audit Prompt` block (pasted drafts omitted, secrets redacted), `Audit Result`, `User Fix Decision`, `Fix Result` (with a copy-paste cold re-audit prompt in `Follow-Up` after edits), and `Status` (`Open`, `Patched — Pending Cold Re-Audit`, `Closed — PASS`, `Closed — Deferred`); never marked `Closed — PASS` after Turn-2 edits until a cold re-audit confirms `PASS`. |
| **Prompt Recommendation** | Explicit, read-only request to draft an audit prompt without running Stages 2–4. Looks up the newest matching report in `~/.skill-auditor-report/` (via 1 listing + 1 file read) to build a targeted follow-up prompt, or inspects the target skill's structure to generate a first-time baseline prompt if none exists. Never asks for a machine ID, never creates `~/.skill-auditor-report/` or `.machine`, and never auto-reads prior reports during cold audits. |
| **Single-Skill Mode** | Auditing 1 skill (or pasted draft), optionally against a reference skill or rule file (`references/single-skill.md`). |
| **Ecosystem Mode** | Auditing 2+ skills together for trigger collisions, duplicated specs, and guardrail conflicts (`references/ecosystem.md`; loads `single-skill.md` only if per-skill audits are also requested). |
| **Targeted Mode** | Scoped check on 1 or more skills for a single focus (e.g., triggers only or structural bloat only); verdict is prefixed with `Scoped`. |
| **Trigger Black Hole** | Over-broad `description` phrasing that causes a skill to fire on casual chat or unrelated prompts. |
| **Negative Boundary** | Explicit exclusion in `description` (e.g., *"Not for..."*) pointing adjacent requests to the right sibling skill. |
| **Cold-Context Audit** | Re-running an audit in a **fresh chat session** after drafting or heavily editing a skill in the same chat, avoiding confirmation bias. |
| **Severities** | **Blocker** = breaks in practice (black holes, contradictions, hallucination traps, leaks); **Major** = degrades reliability/quality (missing edge cases, bloat, partial overlap); **Minor** = wording/polish. |
| **Verdicts** | **PASS** = 0 Blockers, 0 Majors; **REVISE** = 0 Blockers, 1+ Majors; **FAIL** = 1+ Blockers. |

## Typical Workflow

1. **Run Turn 1** in a chat (ideally fresh if you just wrote the skill): invoke `/skill-auditor` on a target path, pasted draft, or set of skills *(or ask `/skill-auditor` to recommend a baseline/follow-up audit prompt first, then paste it into a fresh chat)*.
2. **Review & optionally save log**: inspect findings and `Recommended next move`, decide which finding IDs to accept or skip, and optionally approve saving the report log to `~/.skill-auditor-report/` *(keeps target skill files strictly read-only)*.
3. **Run Turn 2 (optional)**: reply with exact IDs to apply to the repo source under `skills/` (e.g., *"Apply Major #1–#2, skip Minor #1"*); the summary (and saved report `Follow-Up`, if approved) includes a copy-paste cold re-audit prompt and sets `Status: Patched — Pending Cold Re-Audit`.
4. **Cold re-audit & sync**: after significant edits, paste the follow-up prompt into a fresh `/skill-auditor` chat to confirm `PASS` (closing the report log as `Closed — PASS`), then run `./sync-sr.sh <skill-name>` (Linux/macOS) or `.\sync-sr.ps1 <skill-name>` (Windows) to push to `~/.gemini/config/`.

### Example Prompts

- **Recommend an audit prompt**: `"/skill-auditor Recommend an audit prompt for skills/handoff/."`
- **Single saved skill**: `"/skill-auditor Run a cold, read-only audit on skills/handoff/."`
- **Skill against a rule or core skill**: `"/skill-auditor Audit skills/git-assist/ against rules/git-skill-policy.md."`
- **Pre-save pasted draft**: `"/skill-auditor Audit this draft skill before I save it: [paste draft]"`
- **Ecosystem conflict audit (cross-skill or combined)**: `"/skill-auditor Run an Ecosystem audit (including per-skill checks) on skills/efficient/ and skills/token-check/ for trigger collisions and duplicated rules."`
- **Targeted check**: `"/skill-auditor Stress-test the triggers on skills/handoff/ only."` / `"/skill-auditor Audit skills/agy-support/ for structural bloat only."`
- **Debug a real misfire**: `"/skill-auditor Audit skills/my-skill/ — it fired on an unrelated prompt. Fix the trigger boundary."`
- **Turn-2 selective apply + report log**: `"Apply Blocker #1 and Major #1 to skills/handoff/SKILL.md, skip Minor #1, and save the complete report log."`

## Design Rationale

- **Self-contained `SKILL.md` runtime**: Keeping pipeline flow, verdict rules, output template, and guardrails in one file avoids extra mandatory reads and prevents contract drift.
- **Mode-split checklists**: Separating `single-skill.md` and `ecosystem.md` keeps routine 1-skill audits lean while giving multi-skill audits their own rubric.
- **Dynamic dependency discovery**: Loading referenced rules/parent skills read-only at intake keeps core audit rules repo-agnostic without copying volatile policies inline (local siblings and upstream rules like `efficient` or `rules/git-skill-policy.md` are only referenced as negative boundaries or conditional deferrals).
- **Two-turn diagnosis vs. edit**: Separating read-only Turn 1 (and isolated opt-in report logging to user-home `~/.skill-auditor-report/`) from ID-gated Turn 2 prevents unsolicited rewrites and repo pollution; fresh-session cold re-audits never auto-read prior reports (prior-report lookup happens only on explicit Prompt Recommendation requests).
- **Zero-Git & secret hygiene**: Enforces no `git` CLI / `.git/` / `.env*` access (relying on user-pasted diffs without probing unrelated repo files) and mandates immediate secret redaction in both chat findings and saved reports.
- **Evidence-only & short-skill protection**: Citing exact lines/quotes prevents stylistic inflation and avoids forcing tiny single-purpose skills into unnecessary `references/` folders.
