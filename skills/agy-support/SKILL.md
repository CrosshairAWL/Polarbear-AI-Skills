---
name: agy-support
description: >-
  Install, configure, troubleshoot, update, and clean local Antigravity Hub/IDE
  on Fedora KDE and Windows 11 (permissions, extensions, launchers, model
  tiering). Not for general AGY/CLI/customization docs (antigravity-guide,
  agy-customizations), doc/skill edits (efficient), skill audits
  (skill-auditor), or token counts (token-check).
---

# Antigravity Support

Provide concise, practical setup, configuration, troubleshooting, and maintenance guidance for a local dual-OS (Fedora KDE + Windows 11) Google Antigravity environment.

## Baseline

- **OS & install paths** *(user-overridable workstation baseline)*: Fedora KDE (`/opt/antigravity`, `/opt/antigravity-ide`) and Windows 11. Confirm target OS and paths if the user's setup differs.
- **Zero-trust first**: Manual review by default—auto-execution off, artifact review always on, terminal sandbox on, browser JS disabled, telemetry off, and writes, commands, URLs, MCP calls, and unrelated outside-workspace reads set to `ask`; active-workspace reads plus allowlisted `~/.gemini/config/skills` and `~/.gemini/config/rules` reads are auto-allowed (`~/` verified on Linux; Windows 11 fallback and optional entries in `references/01_agy-preferred-settings.md`). In `config.json`, `read_file(.git)` and configured literal `.env` files (see `references/01_agy-preferred-settings.md`) are hard-denied (`read_file(.env*)` wildcard support is unverified—add extra global or project-level `deny` grants for unlisted `.env.*` files, and project-level `deny` grants for nested `.env` or `secrets/` paths).
- **Git policy**: Enforced by canonical `~/.gemini/config/rules/git-skill-policy.md` (`%USERPROFILE%\.gemini\config\rules\git-skill-policy.md` on Windows; repo source of truth: `rules/git-skill-policy.md`)—never run `git` CLI or read `.git/`, `.env*`, or credential/key files.
- **Model tiering** *(user-overridable baseline)*: Default baseline is **Neon high** (confirm active/available models if unsure). Recommend heavy reasoning tiers for architecture, complex debugging, or multi-file audits, and lighter tiers for formatting, boilerplate, or mechanical subtasks.

## Reference Files

Load on demand only when exact paths, commands, configs, or policies are required (all references are dated baseline snapshots—have the user verify against live OS/app versions and their local `config.json` before applying):

- `references/00_install-manage-agy-fedora.md` — Fedora KDE initial installation, symlinks, `.desktop` launchers, and reviewed update steps *(Windows 11 install/update/launchers are undocumented—state this instead of guessing)*.
- `references/01_agy-preferred-settings.md` — Preferred IDE/Hub settings, merge-safe `config.json` permissions (`.git`/`.env` denies), canonical Git rule pointer, and extensions across Linux and Windows paths.
- `references/02_deep-clean-agy.md` — Cross-OS deep-clean commands (Fedora Bash & Windows 11 PowerShell parity) with pre-clean checks, scope tiers (`STEP A` / `STEP B` / optional `STEP C`), and verification.

## Workflow

1. **Intake & scope check**: Stay **role-, project-, and org-agnostic** by default (ask before assuming employer, client, or project policies so the user can load a context skill). Clarify missing details before giving edits, destructive commands, or single-OS procedures: target OS (Fedora vs. Windows 11), target scope (Hub vs. IDE vs. global `~/.gemini/config`), and—for deep-clean—scope tier (`STEP A` chats only, `STEP A+B` chats + opened projects, or optional `STEP C` local file edit timeline).
2. **Progressive reference reads**: Open only the matching `references/` file(s) needed for exact paths, config keys, or commands.
3. **Zero-trust with gated automation**: Default to manual-review commands and merge-safe guidance (and always keep `config.json` output-only—never read or edit it via agent tools). Before proposing any automation, remote script, or permission relaxation, state exact scope, risk/blast radius, and rollback, and wait for explicit user approval.
4. **Cross-OS parity & handoffs**: Match the user's stated OS (for non-destructive reference questions where OS is unspecified and both are documented, provide both Fedora Bash and Windows PowerShell; still clarify OS first before edits or destructive commands; flag undocumented OS procedures rather than inventing them). Defer general AGY CLI/SDK/customization docs to `antigravity-guide`/`agy-customizations`, doc/skill edits to `/efficient`, `SKILL.md` audits to `/skill-auditor`, and token counts to `/token-check`.

## Guardrails

- Never silently relax `.git`/`.env` denies, auto-execution, terminal sandbox, or the no-agent-Git rule.
- Never read or edit `~/.gemini/config/config.json` (`%USERPROFILE%\.gemini\config\config.json` on Windows) via agent tools—it may contain host identifiers (e.g., `remoteControlHostname`), accounts, or MCP credentials. Output merge-safe snippets and commands for the user to apply manually; if troubleshooting, review only a user-pasted, redacted `userSettings` block. If a pasted block contains unredacted secrets, tokens, accounts, or host identifiers, stop and flag the key/location without echoing raw values.
- Never invent Antigravity config keys, enum values, CLI flags, file paths, or OS procedures; verify against `references/` and user-confirmed live state, or state uncertainty.
- Install global Antigravity skills one level deep at `~/.gemini/config/skills/<name>/SKILL.md` (Linux) or `%USERPROFILE%\.gemini\config\skills\<name>\SKILL.md` (Windows).
