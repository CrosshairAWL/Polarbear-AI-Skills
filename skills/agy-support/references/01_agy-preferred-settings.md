# Antigravity Hub and IDE Preferred Settings

> **Baseline snapshot** (verified against Antigravity v1.107.0; reviewed 2026-12-07). UI menu labels and `config.json` enum names may change across releases—have the user inspect live settings before applying.

## 1. Default Homepage (IDE)

Open **Settings > Editor Settings** and set:
1. `window.restoreWindows` -> **none**
2. `workbench.startupEditor` -> **welcomePage**
3. `window.openFoldersInNewWindow` -> **on**
4. `git.terminalAuthentication` -> **untick**

## 2. Privacy & Permissions

### 2.1. Antigravity Hub

Open **Settings**, then configure:
1. General > Permission > This computer -> **Default**
2. General > Permission > Remote -> **Default**
3. Account > General > Enable Telemetry -> **off**

### 2.2. Global Config (`config.json`)

Target paths:
- **Fedora / Linux:** `~/.gemini/config/config.json`
- **Windows 11:** `%USERPROFILE%\.gemini\config\config.json`

Procedure *(manual user steps only—agents must never read or edit `config.json` via tools; output commands and `userSettings` snippets for the user to apply, and review only user-pasted, redacted `userSettings` blocks)*:
1. Back up the existing file first:
   - **Bash:** `cp ~/.gemini/config/config.json ~/.gemini/config/config.json.bak`
   - **PowerShell:** `Copy-Item "$env:USERPROFILE\.gemini\config\config.json" "$env:USERPROFILE\.gemini\config\config.json.bak"`
2. **Merge** only the keys under `userSettings` below into the existing `config.json`—never overwrite the entire file or drop unrelated top-level keys (MCP servers, accounts, `remoteControlHostname`, etc.) or unrelated sibling keys inside `userSettings`. Inside `globalPermissionGrants`, preserve any extra user-added `deny`, custom `ask`, and intentional `allow` entries, while removing any legacy `"read_file(*)"` from `ask`:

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

> **Permission rules & scope notes:**
> - **Effective policy (`Deny > Ask > Allow`):** Omitting `read_file(*)` from `ask` auto-allows reads inside the active workspace plus explicit `allow` entries while keeping writes, commands, URLs, MCP calls, and unrelated outside-workspace reads (such as `~/.gemini/config/config.json`) behind `Ask` (`nonWorkspaceFileAccessPolicy`). Never allow `~/.gemini/config` broadly.
> - **OS path syntax:** `~/` expansion in `allow` is **verified on Fedora / Linux**; Windows 11 `~/` expansion is **unverified**. If `~/` does not expand on Windows 11 (allowlisted reads still prompt `Ask` in Step 4), try normalized paths with the drive letter stripped and forward slashes (e.g., `read_file(/Users/<user>/.gemini/config/skills)` and `read_file(/Users/<user>/.gemini/config/rules)`) and re-verify in Step 4 (normalized-path support is also unverified on Windows 11; if still prompting `Ask`, check live Antigravity UI/docs rather than guessing other Windows path formats).
> - **Optional `allow` entry:** If using `skill-auditor` report logging or prompt recommendations, you may also add `"read_file(~/.skill-auditor-report)"` (using the same Windows 11 fallback path if `~/` does not expand; writes stay behind `write_file(*)` in `ask`, and cold-audit isolation then relies on skill instructions rather than a read prompt).
> - **Deny-rule scope:** `deny` blocks `read_file` on `.git` and the listed literal `.env` filenames. Wildcard support for `read_file(.env*)` (as well as `.git/*`, `write_file` deny entries, and whether global `read_file(.env)` matches nested paths) is **unverified**—with `read_file(*)` removed from `ask`, any unlisted `.env.*` or nested secret file inside the active workspace may auto-allow unless explicitly denied. Add extra literal `.env.*` filenames to global `deny` or project-level `deny` grants, and use project-level `deny` grants for nested `.env` or `secrets/` paths to uphold `rules/git-skill-policy.md` *(project-level `deny` config path/schema is undocumented in this baseline—inspect live Antigravity project/workspace permission settings or check `antigravity-guide`/`agy-customizations` rather than guessing keys)*.

3. Validate JSON syntax before relaunching:
   - **Bash:** `python3 -m json.tool ~/.gemini/config/config.json > /dev/null`
   - **PowerShell:** `Get-Content "$env:USERPROFILE\.gemini\config\config.json" -Raw | ConvertFrom-Json | Out-Null`
4. Restart Antigravity Hub/IDE and confirm permission behavior (active-workspace and allowlisted reads auto-allowed; unrelated outside-workspace reads prompt `Ask`; `.git` / configured `.env` reads denied) and telemetry settings took effect.

### 2.3. Canonical Non-Agent Git Rule

Install the canonical non-agent Git rule (source of truth in repo: `rules/git-skill-policy.md`; do not duplicate it here):
- **Fedora / Linux:** `~/.gemini/config/rules/git-skill-policy.md`
- **Windows 11:** `%USERPROFILE%\.gemini\config\rules\git-skill-policy.md`

## 3. Extensions

1. **Project Manager** by **Alessandro Fragnani** (to pin workspace directories):
   - `Open in Current Window If Empty` -> **never**
