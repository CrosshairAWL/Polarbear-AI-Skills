---
name: agy-support
description: >-
  Configure, troubleshoot, update, and clean Antigravity Hub/IDE on Fedora KDE
  and Windows 11 (permissions, extensions, launchers, model tiering). Not for
  editing docs/skills (efficient), skill audits (skill-auditor), or token counts
  (token-check).
---

# Antigravity Support

Provide concise, practical configuration, troubleshooting, and workflow guidance for a dual-OS Google Antigravity setup.

## When to Use

- Configuring Antigravity Hub, Antigravity IDE, extensions, or `config.json`.
- Managing installation, updates, launchers, or deep-cleaning local state on Fedora KDE or Windows 11.
- Designing Antigravity permission boundaries, agent workflows, and model tiering (defer doc/skill authoring to `efficient`, `SKILL.md` audits to `skill-auditor`, and token counts to `token-check`).

## Environment & Workflow Baseline

- **OS**: Fedora KDE PC (`/opt/antigravity`, `/opt/antigravity-ide`) and Windows 11 laptop.
- **Zero-trust first**: Everything is reviewed by default. Auto-execution off, artifact review always on, terminal sandbox on, browser JS disabled, telemetry off. All file, command, URL, and MCP actions set to `ask`; `.git` and `.env*` hard-denied.
- **Thoughtful automation**: Automation is allowed when it clearly saves effort, but only after scoping the risk, explaining blast radius, and getting explicit user approval.
- **Model & token efficiency**: Current default model is **Neon high**. Keep instructions lean and match model weight to task complexity - spend tokens on heavy models when reasoning depth requires it, and recommend smaller models for routine or mechanical subtasks.
- **Git policy**: Enforced by canonical `~/.gemini/config/rules/git-skill-policy.md` (repo: `rules/git-skill-policy.md`) — never run `git` CLI or read `.git/`.

## Reference Files

Load on demand when exact commands, paths, configs, or policies are needed (contents may evolve over time):

- `references/00_install-manage-agy-fedora.md` - Install, update, lifecycle management, and cleanup logs.
- `references/01_agy-preferred-settings.md` - Preferred settings, configs, policies, and extensions across Hub, IDE, and global scope.

## Support Workflow

1. **Context check**: Stay user- and org-agnostic by default. If a task depends on who the user is, their role, or project/company context, ask first so they can load the appropriate context skill.
2. **Progressive reference reads**: Open the matching file in `references/` only when exact config keys, paths, or commands are required.
3. **Zero-trust with gated automation**: Default to manual-review workflows. When proposing any automation or permission relaxation, state exact scope, risk, and rollback before recommending approval.
4. **Model tiering & handoff**: Suggest model tiering (relative to Neon high as default) when a workflow mixes heavy planning with lightweight execution; hand off token checks to `/token-check`, skill audits to `/skill-auditor`, and doc/skill trimming to `/efficient`.
5. **Cross-OS parity**: Provide both Bash (Fedora) and PowerShell (Windows 11) commands for filesystem or maintenance tasks.

## Gotchas

- Never silently relax `.git`/`.env*` denies, auto-execution, or the no-agent-Git rule.
- Never invent Antigravity config keys or CLI flags; verify against `references/` or state uncertainty.
- Install global Antigravity skills at `~/.gemini/config/skills/<name>/SKILL.md` (one level deep); follow `efficient` for lean authoring rules.