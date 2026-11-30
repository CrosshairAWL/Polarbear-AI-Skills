#!/usr/bin/env bash
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="${SRC_DIR}/skills"
RULES_SRC="${SRC_DIR}/rules"
DEST_DIR="${HOME}/.gemini/config"
DRY_RUN=false
SYNC_SKILLS=false
SYNC_RULES=false
TARGETS=()

usage() {
  cat <<EOF
Usage: $(basename "$0") [OPTIONS] [TARGET...]

Sync skill directories (skills/*/SKILL.md) and rule files (rules/*.md) from
this repository to the target config directory using rsync.

Options:
  -n, --dry-run     Preview changes without modifying any files
  -s, --skills      Sync only skills
  -r, --rules       Sync only rules
  -d, --dest DIR    Target config directory (default: ~/.gemini/config)
  -h, --help        Show this help message and exit

Arguments:
  TARGET            Optional skill or rule name(s) to sync (default: all)
                    Accepts bare names (e.g. git-assist, git-skill-policy) or
                    prefixed paths (e.g. skills/git-assist, rules/git-skill-policy.md).

Behavior:
  - Only skills/*/SKILL.md and rules/*.md are synced into <dest>/skills and
    <dest>/rules; repo files like README.md, .git/, and obsolete-skills/ are skipped.
  - Unmanaged skills and rules already in the destination directories are left untouched.
  - Files deleted or renamed inside a synced skill are cleaned up within that
    skill's folder, while deleted or renamed skills or rules must be removed
    manually from the destination directories.

Examples:
  $(basename "$0")                                   # Sync all skills and rules to ~/.gemini/config
  $(basename "$0") --dry-run                         # Preview what would be synced
  $(basename "$0") --skills                          # Sync only skills
  $(basename "$0") --rules                           # Sync only rules
  $(basename "$0") git-assist git-skill-policy       # Sync specific skill and rule
  $(basename "$0") -d /tmp/test-config               # Sync to a custom config directory
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    -n|--dry-run)
      DRY_RUN=true
      shift
      ;;
    -s|--skills)
      SYNC_SKILLS=true
      shift
      ;;
    -r|--rules)
      SYNC_RULES=true
      shift
      ;;
    -d|--dest)
      if [[ $# -lt 2 || -z "$2" ]]; then
        echo "Error: $1 requires a directory path." >&2
        exit 1
      fi
      DEST_DIR="$2"
      shift 2
      ;;
    --)
      shift
      while [[ $# -gt 0 ]]; do
        TARGETS+=("${1%/}")
        shift
      done
      ;;
    -*)
      echo "Error: unknown option '$1'. Run '$(basename "$0") --help' for usage." >&2
      exit 1
      ;;
    *)
      TARGETS+=("${1%/}")
      shift
      ;;
  esac
done

if [[ "${SYNC_SKILLS}" == false && "${SYNC_RULES}" == false ]]; then
  SYNC_SKILLS=true
  SYNC_RULES=true
fi

if [[ "${DEST_DIR}" != "/" ]]; then
  DEST_DIR="${DEST_DIR%/}"
fi
SKILLS_DEST="${DEST_DIR}/skills"
RULES_DEST="${DEST_DIR}/rules"

if ! command -v rsync >/dev/null 2>&1; then
  echo "Error: rsync is not installed." >&2
  exit 1
fi

RSYNC_OPTS=(-a)
if [[ "${DRY_RUN}" == true ]]; then
  RSYNC_OPTS+=(--dry-run --itemize-changes)
fi

resolve_rule_file() {
  local name="$1"
  if [[ "${name}" == */* ]]; then
    return 1
  fi
  if [[ "${name}" == *.md && -f "${RULES_SRC}/${name}" ]]; then
    echo "${name}"
    return 0
  fi
  if [[ -f "${RULES_SRC}/${name}.md" ]]; then
    echo "${name}.md"
    return 0
  fi
  return 1
}

SKILL_NAMES=()
RULE_NAMES=()
if [[ ${#TARGETS[@]} -gt 0 ]]; then
  for target in "${TARGETS[@]}"; do
    case "${target}" in
      skills/*)
        name="${target#skills/}"
        if [[ "${SYNC_SKILLS}" == false ]]; then
          echo "Error: '${target}' is a skill target, but skills sync is disabled." >&2
          exit 1
        fi
        if [[ -z "${name}" || "${name}" == */* || ! -f "${SKILLS_SRC}/${name}/SKILL.md" ]]; then
          echo "Error: '${target}' is not a valid skill directory (missing SKILL.md)." >&2
          exit 1
        fi
        SKILL_NAMES+=("${name}")
        ;;
      rules/*)
        name="${target#rules/}"
        if [[ "${SYNC_RULES}" == false ]]; then
          echo "Error: '${target}' is a rule target, but rules sync is disabled." >&2
          exit 1
        fi
        if [[ -z "${name}" ]] || ! rule_file="$(resolve_rule_file "${name}")"; then
          echo "Error: '${target}' is not a valid rule file in ${RULES_SRC}." >&2
          exit 1
        fi
        RULE_NAMES+=("${rule_file}")
        ;;
      *)
        skill_match=false
        rule_match=false
        rule_file=""

        if [[ "${SYNC_SKILLS}" == true && "${target}" != */* && -f "${SKILLS_SRC}/${target}/SKILL.md" ]]; then
          skill_match=true
        fi
        if [[ "${SYNC_RULES}" == true ]] && rule_file="$(resolve_rule_file "${target}")"; then
          rule_match=true
        fi

        if [[ "${skill_match}" == true && "${rule_match}" == true ]]; then
          echo "Error: '${target}' matches both a skill and a rule; use skills/${target} or rules/${target}." >&2
          exit 1
        elif [[ "${skill_match}" == true ]]; then
          SKILL_NAMES+=("${target}")
        elif [[ "${rule_match}" == true ]]; then
          RULE_NAMES+=("${rule_file}")
        else
          echo "Error: '${target}' does not match any enabled skill or rule." >&2
          exit 1
        fi
        ;;
    esac
  done
else
  if [[ "${SYNC_SKILLS}" == true ]]; then
    for skill_md in "${SKILLS_SRC}"/*/SKILL.md; do
      [[ -e "${skill_md}" ]] || continue
      SKILL_NAMES+=("$(basename "$(dirname "${skill_md}")")")
    done
  fi
  if [[ "${SYNC_RULES}" == true ]]; then
    for rule_md in "${RULES_SRC}"/*.md; do
      [[ -e "${rule_md}" ]] || continue
      RULE_NAMES+=("$(basename "${rule_md}")")
    done
  fi
fi

if [[ ${#SKILL_NAMES[@]} -eq 0 && ${#RULE_NAMES[@]} -eq 0 ]]; then
  echo "No skills or rules found in ${SRC_DIR}."
  exit 0
fi

if [[ ${#SKILL_NAMES[@]} -gt 0 ]]; then
  if [[ "${DRY_RUN}" == false ]]; then
    mkdir -p "${SKILLS_DEST}"
  fi
  for skill_name in "${SKILL_NAMES[@]}"; do
    if [[ "${DRY_RUN}" == true ]]; then
      echo "[dry-run] Syncing skill ${skill_name} -> ${SKILLS_DEST}/${skill_name}/"
    else
      echo "Syncing skill ${skill_name} -> ${SKILLS_DEST}/${skill_name}/"
    fi
    rsync "${RSYNC_OPTS[@]}" --delete "${SKILLS_SRC}/${skill_name}/" "${SKILLS_DEST}/${skill_name}/"
  done
fi

if [[ ${#RULE_NAMES[@]} -gt 0 ]]; then
  if [[ "${DRY_RUN}" == false ]]; then
    mkdir -p "${RULES_DEST}"
  fi
  for rule_name in "${RULE_NAMES[@]}"; do
    if [[ "${DRY_RUN}" == true ]]; then
      echo "[dry-run] Syncing rule ${rule_name} -> ${RULES_DEST}/${rule_name}"
    else
      echo "Syncing rule ${rule_name} -> ${RULES_DEST}/${rule_name}"
    fi
    rsync "${RSYNC_OPTS[@]}" "${RULES_SRC}/${rule_name}" "${RULES_DEST}/"
  done
fi

echo "Done (${#SKILL_NAMES[@]} skill(s), ${#RULE_NAMES[@]} rule(s))."
