# Skill Auditor User Guide

Human guide and terminology reference for [`skill-auditor`](../skills/skill-auditor/SKILL.md). This repo-only document is skipped by [`sync-sr.sh`](../sync-sr.sh) / [`sync-sr.ps1`](../sync-sr.ps1) and consumes **0 tokens** when `skill-auditor` runs.

## Where It Fits

| Skill | Role | Reads Target into Chat? | Edits Files? |
| :--- | :--- | :--- | :--- |
| [`token-check`](../skills/token-check/SKILL.md) | **Measure** token counts & weight flags (`tiktoken`) | No (script reads files) | Never |
| [`skill-auditor`](../skills/skill-auditor/SKILL.md) | **Diagnose** triggers, contradictions, bloat & collisions | Yes (read-only by default) | Only on explicit Turn-2 order |
| [`efficient`](../skills/efficient/SKILL.md) | **Write / Tighten** non-code docs & `SKILL.md` prose | Yes | When asked to write/edit |

## File Structure

```text
skills/skill-auditor/
├── SKILL.md                      # Synced: runtime contract, 4-stage pipeline, template, guardrails
└── references/
    ├── single-skill.md           # Synced: checklist for Single-Skill Mode (1 target)
    └── ecosystem.md              # Synced: checklist for Ecosystem Mode (2+ targets)

docs/skill-auditor.md             # Repo-only: this guide & glossary (not synced; 0 agent tokens)
```

- **Synced runtime files** (`skills/skill-auditor/`): Loaded by the agent via progressive disclosure (`SKILL.md` first, plus whichever checklist matches the audit mode).
- **Repo-only docs** (`docs/`): For human reference; never loaded unless you explicitly point the agent here.

## How It Works (The 4 Stages)

1. **Stage 1 — Intake, Mode & Dependencies**: Picks the mode (`Single-Skill`, `Ecosystem`, or `Targeted`), reads the target(s), loads any referenced rules/parent skills read-only, and scans sibling `SKILL.md` frontmatters for collision checks *(lazy-loading `references/` in Ecosystem Mode)*.
2. **Stage 2 — Trigger & Boundary Audit**: Checks YAML `name` and `description` for misfire traps, missing negative exclusions, and collisions with sibling skills.
3. **Stage 3 — Instruction & Architecture Review**: Checks the full body and links against `single-skill.md` or `ecosystem.md` (contradictions, bloat, volatile/unverified assumptions, scope bleed, upstream rules).
4. **Stage 4 — Prompt Stress-Test (Dry Run)**: Simulates 3–5 prompts (ideal match, edge case, near-miss, cross-context) against the skill's exact wording *(skipped for structural-only Targeted checks)*.

## Terminology Glossary

| Term | Meaning |
| :--- | :--- |
| **Turn 1 (Audit)** | Default read-only pass. Outputs findings (`<skill/file>:<line>`, impact, copy-paste fix) and stress-test results without editing any files. |
| **Turn 2 (Selective Apply)** | Optional follow-up where you explicitly approve finding IDs to patch (e.g., *"Apply Major #1, skip Minor #1"*). Edits **only** approved items, re-reads to verify YAML/links, and summarizes what changed. |
| **Single-Skill Mode** | Auditing 1 skill (or pasted draft), optionally against a reference skill or rule file (`references/single-skill.md`). |
| **Ecosystem Mode** | Auditing 2+ skills together for trigger collisions, duplicated specs, and guardrail conflicts (`references/ecosystem.md`; loads `single-skill.md` only if per-skill audits are also requested). |
| **Targeted Mode** | Scoped check on 1 or more skills for a single focus (e.g., triggers only or structural bloat only); verdict is prefixed with `Scoped`. |
| **Trigger Black Hole** | Over-broad `description` phrasing that causes a skill to fire on casual chat or unrelated prompts. |
| **Negative Boundary** | Explicit exclusion in `description` (e.g., *"Not for..."*) pointing adjacent requests to the right sibling skill. |
| **Cold-Context Audit** | Re-running an audit in a **fresh chat session** after drafting or heavily editing a skill in the same chat, avoiding confirmation bias. |
| **Severities** | **Blocker** = breaks in practice (black holes, contradictions, hallucination traps, leaks); **Major** = degrades reliability/quality (missing edge cases, bloat, partial overlap); **Minor** = wording/polish. |
| **Verdicts** | **PASS** = 0 Blockers, 0 Majors; **REVISE** = 0 Blockers, 1+ Majors; **FAIL** = 1+ Blockers. |

## Typical Workflow

1. **Run Turn 1** in a chat (ideally fresh if you just wrote the skill): invoke `/skill-auditor` on a target path, pasted draft, or set of skills.
2. **Review the report**: decide which finding IDs to accept, skip, or tweak.
3. **Run Turn 2 (optional)**: reply with exact IDs to apply to the repo source under `skills/` (e.g., *"Apply Major #1–#2, skip Minor #1"*).
4. **Sync to local config**: review the repo changes, then run `./sync-sr.sh <skill-name>` (Linux/macOS) or `.\sync-sr.ps1 <skill-name>` (Windows) to push to `~/.gemini/config/`.

### Example Prompts

- **Single saved skill**: `"Audit @my-skill using @skill-auditor."`
- **Skill against a rule or core skill**: `"Audit @my-skill against @core-context for alignment and duplication."`
- **Pre-save pasted draft**: `"Audit this draft skill before I save it: [paste draft]"`
- **Ecosystem conflict audit**: `"Run an ecosystem audit comparing skill-a, skill-b, and skill-c for trigger collisions and duplicated rules."`
- **Targeted check**: `"Stress-test the triggers on handoff — give me 5 prompts where it might misfire."` / `"Audit my-notes-skill for bloat only."`
- **Debug a real misfire**: `"Audit my-skill — it fired when I asked an unrelated question. Fix the trigger boundary."`
- **Turn-2 selective apply**: `"Apply Blocker #1–#3 to handoff, skip Minor #1."`

## Design Rationale

- **Self-contained `SKILL.md` runtime**: Keeping pipeline flow, verdict rules, output template, and guardrails in one file avoids extra mandatory reads and prevents contract drift.
- **Mode-split checklists**: Separating `single-skill.md` and `ecosystem.md` keeps routine 1-skill audits lean while giving multi-skill audits their own rubric.
- **Dynamic dependency discovery**: Loading referenced rules/parent skills read-only at intake keeps core audit rules repo-agnostic without copying volatile policies inline (only `SKILL.md` negative boundaries name local siblings).
- **Two-turn diagnosis vs. edit**: Separating read-only Turn 1 from ID-gated Turn 2 prevents unsolicited rewrites; fresh-session re-audits mitigate author confirmation bias.
- **Evidence-only & short-skill protection**: Citing exact lines/quotes prevents stylistic inflation and avoids forcing tiny single-purpose skills into unnecessary `references/` folders.
