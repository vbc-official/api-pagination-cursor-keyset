#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="033"
SKILL_SLUG="api-pagination-cursor-keyset"
REPO_URL="https://github.com/vbc-official/api-pagination-cursor-keyset.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Sort Order & Filters" "Primary sort column(s), direction (ASC/DESC), and filter parameters."
  printf '  - %s: %s\n' "Database & Indexes" "SQL engine (PostgreSQL/MySQL) and existing composite indexes."
  printf '  - %s: %s\n' "API Style" "REST (data, next_cursor, has_more) or GraphQL Relay (edges, pageInfo)."
  printf '  - %s: %s\n' "UI Requirements" "Infinite scroll / Next-Prev buttons vs arbitrary page-number jumping."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Composite index migration matching exact ORDER BY tuple."
  printf '%s\n' "2. [ ] Cursor encode/decode helper with strict input validation."
  printf '%s\n' "3. [ ] Query implementation using LIMIT + 1 without OFFSET."
  printf '%s\n' "4. [ ] EXPLAIN ANALYZE verification and concurrent-write pagination test."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
