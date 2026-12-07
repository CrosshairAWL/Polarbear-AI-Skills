# Deep Clean Antigravity Local State (Fedora & Windows 11)

> **Baseline snapshot** (verified against Antigravity v1.107.0 on Fedora KDE 44 & Windows 11; reviewed 2026-12-07). Verify paths exist on your machine before deleting.

## Contents

- [1. Pre-Clean Checklist & Scope Tiers](#1-pre-clean-checklist--scope-tiers)
- [2. Fedora KDE (Bash)](#2-fedora-kde-bash)
- [3. Windows 11 (PowerShell)](#3-windows-11-powershell)
- [4. Post-Clean Verification](#4-post-clean-verification)

## 1. Pre-Clean Checklist & Scope Tiers

All deletions below are **irreversible**. Before running:
1. **Confirm scope tier**:
   - **STEP A (Chats & conversation state):** Deletes `conversations`, `brain` *(saved conversation artifacts, plans, and scratch files)*, `annotations`, `code_tracker`, `implicit`, `browser_recordings`, and `conversation_summaries.db`.
   - **STEP B (Opened projects & workspace cache — run after STEP A):** Deletes `projects/*.json`, `agyhub_summaries_proto.pb`, and `User/workspaceStorage/*`.
   - **STEP C (Optional — Local file edit timeline):** Deletes `User/History/*` *(wipes local IDE/Hub file edit history; run only when explicitly requested)*.
2. **Quit Antigravity Hub and Antigravity IDE completely** (and confirm no background processes remain) so SQLite DBs and Electron storage are not corrupted or rewritten on exit.
3. **Back up** any needed files from `brain/` (or list target paths first) before deleting.

## 2. Fedora KDE (Bash)

```bash
# --- STEP A: Delete chats & conversation state
for base in ~/.gemini/antigravity ~/.gemini/antigravity-ide; do
  [ -d "$base" ] && rm -rf \
    "$base/conversations" \
    "$base/brain" \
    "$base/annotations" \
    "$base/code_tracker" \
    "$base/implicit" \
    "$base/browser_recordings" \
    "$base/conversation_summaries.db"
done

# --- STEP B: Delete opened projects & workspace cache (run after STEP A)
rm -f ~/.gemini/config/projects/*.json
rm -f ~/.gemini/antigravity/agyhub_summaries_proto.pb
rm -rf ~/.config/"Antigravity IDE"/User/workspaceStorage/* \
       ~/.config/Antigravity/User/workspaceStorage/*

# --- STEP C (Optional): Delete local file edit timeline (irreversible)
rm -rf ~/.config/"Antigravity IDE"/User/History/* \
       ~/.config/Antigravity/User/History/*
```

## 3. Windows 11 (PowerShell)

```powershell
# --- STEP A: Delete chats & conversation state
$bases = @(
    "$env:USERPROFILE\.gemini\antigravity",
    "$env:USERPROFILE\.gemini\antigravity-ide"
)
$chatTargets = @(
    "conversations",
    "brain",
    "annotations",
    "code_tracker",
    "implicit",
    "browser_recordings",
    "conversation_summaries.db"
)

foreach ($base in $bases) {
    if (Test-Path $base) {
        foreach ($target in $chatTargets) {
            $path = Join-Path $base $target
            if (Test-Path $path) {
                Remove-Item -LiteralPath $path -Recurse -Force
            }
        }
    }
}

# --- STEP B: Delete opened projects & workspace cache (run after STEP A)
$projectTargets = @(
    "$env:USERPROFILE\.gemini\config\projects\*.json",
    "$env:USERPROFILE\.gemini\antigravity\agyhub_summaries_proto.pb",
    "$env:APPDATA\Antigravity IDE\User\workspaceStorage\*",
    "$env:APPDATA\Antigravity\User\workspaceStorage\*"
)

foreach ($item in $projectTargets) {
    Remove-Item -Path $item -Recurse -Force -ErrorAction SilentlyContinue
}

# --- STEP C (Optional): Delete local file edit timeline (irreversible)
$historyTargets = @(
    "$env:APPDATA\Antigravity IDE\User\History\*",
    "$env:APPDATA\Antigravity\User\History\*"
)

foreach ($item in $historyTargets) {
    Remove-Item -Path $item -Recurse -Force -ErrorAction SilentlyContinue
}
```

## 4. Post-Clean Verification

Confirm cleared directories are empty/absent before relaunching:

- **Fedora KDE (Bash):**
```bash
ls -la ~/.gemini/antigravity ~/.gemini/antigravity-ide ~/.gemini/config/projects
```
- **Windows 11 (PowerShell):**
```powershell
Get-ChildItem "$env:USERPROFILE\.gemini\antigravity", "$env:USERPROFILE\.gemini\antigravity-ide", "$env:USERPROFILE\.gemini\config\projects" -ErrorAction SilentlyContinue
```

Relaunch Antigravity Hub/IDE and confirm chat history (STEP A) and opened projects (STEP A+B) start clean.
