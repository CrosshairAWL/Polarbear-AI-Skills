param(
  [Alias('n')]
  [switch]$DryRun,

  [Alias('s')]
  [switch]$Skills,

  [Alias('r')]
  [switch]$Rules,

  [Alias('d')]
  [string]$Dest,

  [Alias('h')]
  [switch]$Help,

  [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
  [string[]]$Targets = @()
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ScriptName = Split-Path -Leaf $PSCommandPath

function Show-Usage {
  @"
Usage: .\$ScriptName [OPTIONS] [TARGET...]

Sync skill directories (skills\*\SKILL.md) and rule files (rules\*.md) from
this repository to the target config directory using robocopy.

Options:
  -n, -DryRun       Preview changes without modifying any files
  -s, -Skills       Sync only skills
  -r, -Rules        Sync only rules
  -d, -Dest DIR     Target config directory (default: ~\.gemini\config)
  -h, -Help         Show this help message and exit

Arguments:
  TARGET            Optional skill or rule name(s) to sync (default: all)
                    Accepts bare names (e.g. git-assist, git-skill-policy) or
                    prefixed paths (e.g. skills\git-assist, rules\git-skill-policy.md).

Behavior:
  - Only skills\*\SKILL.md and rules\*.md are synced into <dest>\skills and
    <dest>\rules; repo files like README.md, .git\, and obsolete-skills\ are skipped.
  - Unmanaged skills and rules already in the destination directories are left untouched.
  - Files deleted or renamed inside a synced skill are cleaned up within that
    skill's folder, while deleted or renamed skills or rules must be removed
    manually from the destination directories.

Examples:
  .\$ScriptName                                    # Sync all skills and rules to ~\.gemini\config
  .\$ScriptName -DryRun                            # Preview what would be synced
  .\$ScriptName -Skills                            # Sync only skills
  .\$ScriptName -Rules                             # Sync only rules
  .\$ScriptName git-assist git-skill-policy        # Sync specific skill and rule
  .\$ScriptName -Dest C:\temp\test-config          # Sync to a custom config directory
"@ | Write-Output
}

function Exit-WithError {
  param([string]$Message)
  [Console]::Error.WriteLine("Error: $Message")
  exit 1
}

if ($Help) {
  Show-Usage
  exit 0
}

if ($PSBoundParameters.ContainsKey('Dest')) {
  if ([string]::IsNullOrWhiteSpace($Dest)) {
    Exit-WithError '-Dest requires a directory path.'
  }
} else {
  $defaultHome = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
  $Dest = Join-Path $defaultHome '.gemini\config'
}

if ($Dest -notmatch '^([A-Za-z]:[\\/]?|[\\/]+)$') {
  $Dest = $Dest.TrimEnd('\', '/')
}

$SrcDir = $PSScriptRoot
$SkillsSrc = Join-Path $SrcDir 'skills'
$RulesSrc = Join-Path $SrcDir 'rules'
$SkillsDest = Join-Path $Dest 'skills'
$RulesDest = Join-Path $Dest 'rules'

$syncSkills = [bool]$Skills
$syncRules = [bool]$Rules
if (-not $syncSkills -and -not $syncRules) {
  $syncSkills = $true
  $syncRules = $true
}

if (-not (Get-Command robocopy -ErrorAction SilentlyContinue)) {
  Exit-WithError 'robocopy is not available in PATH.'
}

function Resolve-RuleFile {
  param([string]$Name)

  if ([string]::IsNullOrEmpty($Name) -or $Name -in @('.', '..') -or $Name -match '[\\/]') {
    return $null
  }

  if ($Name -like '*.md') {
    $candidate = Join-Path $RulesSrc $Name
    if (Test-Path -LiteralPath $candidate -PathType Leaf) {
      return (Get-Item -LiteralPath $candidate).Name
    }
  }

  $candidateMd = Join-Path $RulesSrc "$Name.md"
  if (Test-Path -LiteralPath $candidateMd -PathType Leaf) {
    return (Get-Item -LiteralPath $candidateMd).Name
  }

  return $null
}

$skillNames = [System.Collections.Generic.List[string]]::new()
$ruleNames = [System.Collections.Generic.List[string]]::new()

if ($Targets.Count -gt 0) {
  foreach ($rawTarget in $Targets) {
    $target = ($rawTarget -replace '\\', '/') -replace '^\./', ''
    $target = $target.TrimEnd('/')

    if ($target -like 'skills/*') {
      $name = $target.Substring(7)
      if (-not $syncSkills) {
        Exit-WithError "'$rawTarget' is a skill target, but skills sync is disabled."
      }
      if ([string]::IsNullOrEmpty($name) -or $name -in @('.', '..') -or $name -match '/') {
        Exit-WithError "'$rawTarget' is not a valid skill directory (missing SKILL.md)."
      }
      $skillDir = Join-Path $SkillsSrc $name
      $skillMd = Join-Path $skillDir 'SKILL.md'
      if (-not (Test-Path -LiteralPath $skillMd -PathType Leaf)) {
        Exit-WithError "'$rawTarget' is not a valid skill directory (missing SKILL.md)."
      }
      $skillNames.Add((Get-Item -LiteralPath $skillDir).Name)
    } elseif ($target -like 'rules/*') {
      $name = $target.Substring(6)
      if (-not $syncRules) {
        Exit-WithError "'$rawTarget' is a rule target, but rules sync is disabled."
      }
      $ruleFile = Resolve-RuleFile -Name $name
      if (-not $ruleFile) {
        Exit-WithError "'$rawTarget' is not a valid rule file in $RulesSrc."
      }
      $ruleNames.Add($ruleFile)
    } else {
      $skillMatch = $false
      $ruleMatch = $false
      $matchedSkillName = $null
      $matchedRuleFile = $null

      if ($syncSkills -and -not [string]::IsNullOrEmpty($target) -and $target -notin @('.', '..') -and $target -notmatch '/') {
        $skillDir = Join-Path $SkillsSrc $target
        $skillMd = Join-Path $skillDir 'SKILL.md'
        if (Test-Path -LiteralPath $skillMd -PathType Leaf) {
          $skillMatch = $true
          $matchedSkillName = (Get-Item -LiteralPath $skillDir).Name
        }
      }

      if ($syncRules) {
        $matchedRuleFile = Resolve-RuleFile -Name $target
        if ($matchedRuleFile) {
          $ruleMatch = $true
        }
      }

      if ($skillMatch -and $ruleMatch) {
        Exit-WithError "'$rawTarget' matches both a skill and a rule; use skills\$target or rules\$target."
      } elseif ($skillMatch) {
        $skillNames.Add($matchedSkillName)
      } elseif ($ruleMatch) {
        $ruleNames.Add($matchedRuleFile)
      } else {
        Exit-WithError "'$rawTarget' does not match any enabled skill or rule."
      }
    }
  }
} else {
  if ($syncSkills -and (Test-Path -LiteralPath $SkillsSrc -PathType Container)) {
    Get-ChildItem -LiteralPath $SkillsSrc -Directory | Sort-Object Name | ForEach-Object {
      $skillMd = Join-Path $_.FullName 'SKILL.md'
      if (Test-Path -LiteralPath $skillMd -PathType Leaf) {
        $skillNames.Add($_.Name)
      }
    }
  }

  if ($syncRules -and (Test-Path -LiteralPath $RulesSrc -PathType Container)) {
    Get-ChildItem -LiteralPath $RulesSrc -File -Filter '*.md' | Sort-Object Name | ForEach-Object {
      $ruleNames.Add($_.Name)
    }
  }
}

if ($skillNames.Count -eq 0 -and $ruleNames.Count -eq 0) {
  Write-Output "No skills or rules found in $SrcDir."
  exit 0
}

$robocopyOpts = @('/R:1', '/W:1', '/NJH', '/NJS', '/NDL', '/NP')
if ($DryRun) {
  $robocopyOpts += '/L'
} else {
  $robocopyOpts += '/NFL'
}

if ($skillNames.Count -gt 0) {
  if (-not $DryRun) {
    New-Item -ItemType Directory -Path $SkillsDest -Force | Out-Null
  }

  foreach ($skillName in $skillNames) {
    $src = (Join-Path $SkillsSrc $skillName).TrimEnd('\', '/')
    $dst = (Join-Path $SkillsDest $skillName).TrimEnd('\', '/')
    if ($DryRun) {
      Write-Output "[dry-run] Syncing skill $skillName -> $dst\"
    } else {
      Write-Output "Syncing skill $skillName -> $dst\"
    }

    & robocopy $src $dst '/MIR' @robocopyOpts
    if ($LASTEXITCODE -ge 8) {
      Exit-WithError "robocopy failed for skill '$skillName' (exit code $LASTEXITCODE)."
    }
  }
}

if ($ruleNames.Count -gt 0) {
  if (-not $DryRun) {
    New-Item -ItemType Directory -Path $RulesDest -Force | Out-Null
  }

  $rulesSrcClean = $RulesSrc.TrimEnd('\', '/')
  $rulesDestClean = $RulesDest.TrimEnd('\', '/')
  foreach ($ruleName in $ruleNames) {
    $dstFile = Join-Path $rulesDestClean $ruleName
    if ($DryRun) {
      Write-Output "[dry-run] Syncing rule $ruleName -> $dstFile"
    } else {
      Write-Output "Syncing rule $ruleName -> $dstFile"
    }

    & robocopy $rulesSrcClean $rulesDestClean $ruleName @robocopyOpts
    if ($LASTEXITCODE -ge 8) {
      Exit-WithError "robocopy failed for rule '$ruleName' (exit code $LASTEXITCODE)."
    }
  }
}

Write-Output "Done ($($skillNames.Count) skill(s), $($ruleNames.Count) rule(s))."
