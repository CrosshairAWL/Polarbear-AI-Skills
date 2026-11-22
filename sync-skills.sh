#!/usr/bin/env bash
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST_DIR="${HOME}/.gemini/config/skills"
DRY_RUN=false
TARGETS=()

usage() {
  cat <<EOF
Usage: $(basename "$0") [OPTIONS] [SKILL...]

Sync skill directories (subdirectories containing SKILL.md) from this repository
to the target skills directory using rsync.

Options:
  -n, --dry-run     Preview changes without modifying any files
  -d, --dest DIR    Target skills directory (default: ~/.gemini/config/skills)
  -h, --help        Show this help message and exit

Arguments:
  SKILL             Optional skill directory name(s) to sync (default: all skills)

Behavior:
  - Only subdirectories containing a SKILL.md are synced; repo files like
    README.md, .git/, and support_doc/ are skipped.
  - Unmanaged skills already in the destination directory are left untouched.
  - Files deleted or renamed inside a synced skill are cleaned up within that
    skill's folder, while deleted or renamed skills must be removed manually
    from the destination directory.

Examples:
  $(basename "$0")                      # Sync all skills to ~/.gemini/config/skills
  $(basename "$0") --dry-run            # Preview what would be synced
  $(basename "$0") git-assist ask       # Sync only specific skills
  $(basename "$0") -d /tmp/test-skills  # Sync to a custom directory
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

if ! command -v rsync >/dev/null 2>&1; then
  echo "Error: rsync is not installed." >&2
  exit 1
fi

RSYNC_OPTS=(-a --delete)
if [[ "${DRY_RUN}" == true ]]; then
  RSYNC_OPTS+=(--dry-run --itemize-changes)
fi

SKILL_NAMES=()
if [[ ${#TARGETS[@]} -gt 0 ]]; then
  for name in "${TARGETS[@]}"; do
    if [[ ! -f "${SRC_DIR}/${name}/SKILL.md" ]]; then
      echo "Error: '${name}' is not a valid skill directory (missing SKILL.md)." >&2
      exit 1
    fi
    SKILL_NAMES+=("${name}")
  done
else
  for skill_md in "${SRC_DIR}"/*/SKILL.md; do
    [[ -e "${skill_md}" ]] || continue
    SKILL_NAMES+=("$(basename "$(dirname "${skill_md}")")")
  done
fi

if [[ ${#SKILL_NAMES[@]} -eq 0 ]]; then
  echo "No skills found in ${SRC_DIR}."
  exit 0
fi

if [[ "${DRY_RUN}" == false ]]; then
  mkdir -p "${DEST_DIR}"
fi

for skill_name in "${SKILL_NAMES[@]}"; do
  if [[ "${DRY_RUN}" == true ]]; then
    echo "[dry-run] Syncing ${skill_name} -> ${DEST_DIR}/${skill_name}/"
  else
    echo "Syncing ${skill_name} -> ${DEST_DIR}/${skill_name}/"
  fi
  rsync "${RSYNC_OPTS[@]}" "${SRC_DIR}/${skill_name}/" "${DEST_DIR}/${skill_name}/"
done

echo "Done (${#SKILL_NAMES[@]} skill(s))."
