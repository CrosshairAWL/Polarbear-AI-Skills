# Handoff
Updated: 2026-12-07

## Skill Audits — Phase 2 Deep Dives
- **State**: `skill-auditor` (`PASS`), Phase 1 full-repo Ecosystem audit, and Phase 2 **Group 1** (`agy-support`) + **Group 2** (`efficient` + `token-check`) are complete; **Group 3** (`git-assist` + `handoff`) and **Group 4** (`match-format` + `one-by-one` + `ask`) remain.
- **Decisions**:
  - Run the remaining Phase 2 deep dives in fresh cold chats via `/skill-auditor` (loading both `references/single-skill.md` and `references/ecosystem.md` for multi-skill groups):
    - **Group 3 (Pair):** `git-assist` + `handoff` (Git-workflow skills verified against `rules/git-skill-policy.md`).
    - **Group 4 (Trio):** `match-format` + `one-by-one` + `ask` (lean standalone skills; apply short-skill protection, check `rules/git-skill-policy.md` for `match-format`, and check co-active precedence for `ask` and `one-by-one`).
  - Apply approved Turn-2 fixes per group, sync via `./sync-sr.sh`, and confirm patched skills with a cold re-audit before marking `Closed — PASS`.
- **Next**:
  1. Start **Group 3** in a fresh chat: run a cold, read-only audit on `skills/git-assist/` and `skills/handoff/` (per-skill deep dives + cross-skill checks against `rules/git-skill-policy.md`), apply approved Turn-2 fixes, sync, and cold re-audit to `PASS`.
  2. Run **Group 4** (`skills/match-format/`, `skills/one-by-one/`, `skills/ask/`) in a fresh cold chat (per-skill deep dives + co-active precedence checks), apply approved Turn-2 fixes, sync, and cold re-audit to `PASS`.
  3. After Groups 3 and 4 hit cold `PASS` and are synced, run a quick final cold Ecosystem regression check if any cross-skill triggers or boundaries changed.
- **Files**: `skills/git-assist/SKILL.md`, `skills/handoff/SKILL.md`, `skills/match-format/SKILL.md`, `skills/one-by-one/SKILL.md`, `skills/ask/SKILL.md`, `rules/git-skill-policy.md`

## Token Check (`token-check`) — Future Enhancements
- **State**: Core `token-check` skill is implemented and committed (`dc48fdf`, `eb4da33`) with tiered counting, link following, `--all-skills`, `--budget`, and `--full` (Markdown hotspots, BPE density, and encoding comparison); optional future enhancements parked below.
- **Decisions**:
  - Execute `scripts/count_tokens.py` via shell rather than reading target docs so neither target files nor the script source consume chat context.
  - Keep `tiktoken` optional with an automatic `~4 chars/token` offline fallback; unlock BPE `chars/token` density (`TOKEN_DENSE_FILE`) and `o200k_base` vs. `cl100k_base` comparison (`ENCODING_DIVERGENCE`) automatically when `tiktoken` is active.
  - Maintain a clear boundary with `efficient` (`token-check` measures and diagnoses bloat; `efficient` rewrites/trims docs).
- **Next**:
  1. Run `./sync-sr.sh token-check` to sync the `--full` update to `~/.gemini/config/skills/token-check/` (and optionally set up a dedicated venv + `TIKTOKEN_CACHE_DIR` for offline exact BPE counts).
  2. Add a before/after diff mode (`--compare-git` or `--baseline`) to quantify exact tokens saved after trimming docs with `/efficient`.
  3. Consider auto-detecting a dedicated skills venv (e.g., `~/.local/share/ai-skills-venv`) and rough PDF/image token estimates if needed in daily use.
- **Files**: `skills/token-check/SKILL.md`, `skills/token-check/scripts/count_tokens.py`, `README.md`, `sync-sr.sh`

## Antigravity Support (`agy-support`) — Permission Relaxation
- **State**: Planning to relax strict `read_file(*)` `ask` prompts so active-project reads and `~/.gemini/config/skills` (plus optionally `rules`) are auto-allowed while keeping all writes, commands, URLs, MCP calls, terminal sandbox, and denies locked down; pending user's live `config.json` test before updating skill docs.
- **Decisions**:
  - Keep Hub/IDE UI settings, `permissionPreset: "AGENT_PERMISSION_PRESET_DEFAULT"`, `nonWorkspaceFileAccessPolicy: "AGENT_SETTING_POLICY_ASK"`, `enableTerminalSandbox: true`, and `ask` rules for `write_file(*)`, `command(*)`, `read_url(*)`, `execute_url(*)`, and `mcp(*)` unchanged.
  - Remove `"read_file(*)"` from `"ask"` (precedence is `Deny > Ask > Allow`, so leaving it in `ask` blocks both workspace auto-reads and `"allow"` entries).
  - Keep `"allow"` OS/user-agnostic where supported (never allow `~/.gemini/config` broadly so `config.json` stays behind `Ask`): test `"read_file(~/.gemini/config/skills)"` (and optionally `rules`) first; if `~/` is not expanded on the active build, test `"read_file(**/.gemini/config/skills)"`, or fall back to normalized absolute paths per OS (`/home/<user>/.gemini/config/skills` on Fedora, `/Users/<user>/.gemini/config/skills` on Windows 11 — drive letter stripped, forward slashes).
  - Expand `"deny"` beyond `.git`, `.env`, `.env.local`, and `.env.production` to include `.env.development`, `.env.staging`, and `.env.test` to cover the safety net previously provided by `read_file(*)` in `ask`; use project-level `deny` grants for repos with nested `.env` or `secrets/` paths.
- **Next**:
  1. User edits local `config.json` and runs 4 live checks after restarting Antigravity: (a) active-project file read auto-allowed, (b) `~/.gemini/config/skills` read auto-allowed (verifying `~/` vs. `**/` vs. normalized absolute path), (c) unrelated non-workspace read (e.g., `~/.gemini/config/config.json`) still prompts `Ask`, and (d) `.git` / `.env` reads still blocked (`Deny`).
  2. Update `skills/agy-support/SKILL.md` (Baseline summary) and `skills/agy-support/references/01_agy-preferred-settings.md` (`config.json` template, verified path syntax, and expanded `deny` note) with the confirmed behavior, and check whether `rules/git-skill-policy.md` (`Environment Constraints`, line 10) should be aligned on file-read approval.
  3. Sync updated skill/rule via `./sync-sr.sh` and run a quick cold re-audit on `agy-support` if needed.
- **Files**: `skills/agy-support/SKILL.md`, `skills/agy-support/references/01_agy-preferred-settings.md`, `rules/git-skill-policy.md`
- Recommended config.json: 
```json
{
  "userSettings": {
    "artifactReviewMode": "ARTIFACT_REVIEW_MODE_ALWAYS",
    "autoExecutionPolicy": "CASCADE_COMMANDS_AUTO_EXECUTION_OFF",
    "browserJsExecutionPolicy": "BROWSER_JS_EXECUTION_POLICY_DISABLED",
    "enableTerminalSandbox": true,
    "globalPermissionGrants": {
      "allow": [
        "read_file(~/.gemini/config/skills)",
        "read_file(~/.gemini/config/rules)"
      ],
      "ask": [
        "write_file(*)",
        "command(*)",
        "read_url(*)",
        "execute_url(*)",
        "mcp(*)"
      ],
      "deny": [
        "read_file(.git)",
        "read_file(.env)",
        "read_file(.env.local)",
        "read_file(.env.development)",
        "read_file(.env.staging)",
        "read_file(.env.production)",
        "read_file(.env.test)"
      ]
    },
    "nonWorkspaceFileAccessPolicy": "AGENT_SETTING_POLICY_ASK",
    "permissionPreset": "AGENT_PERMISSION_PRESET_DEFAULT"
  }
}
```
