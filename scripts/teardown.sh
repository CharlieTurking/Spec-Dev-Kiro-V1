#!/usr/bin/env bash
# Reset the demo project so the course can be delivered again.
#
# Default: removes generated code, tests, database, venv, caches, and files
#          created during demos (steering, hooks, agents, MCP config, scratch).
#          Keeps the spec in .kiro/specs/url-shortener.
# --all  : also removes the url-shortener spec, for a "write the spec live" run.
# -y     : skip the confirmation prompt.
#
# Never touches .git, COURSE.md, demos/, docs/, scripts/, or other specs.

set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

REMOVE_SPEC=false
ASSUME_YES=false
for arg in "$@"; do
  case "$arg" in
    --all) REMOVE_SPEC=true ;;
    -y|--yes) ASSUME_YES=true ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 1 ;;
  esac
done

TARGETS=(
  # url-shortener implementation
  app tests requirements.txt
  links.db links.db-journal links.db-wal links.db-shm
  .venv venv .pytest_cache .hypothesis .mypy_cache .ruff_cache
  # demo 01
  scratch
  # demo 03
  .kiro/steering/python-conventions.md .kiro/steering/test-conventions.md
  # demo 04
  .kiro/settings/mcp.json session.json
  # demo 06
  .kiro/hooks .kiro/agents
)
if $REMOVE_SPEC; then
  TARGETS+=(.kiro/specs/url-shortener)
fi

FOUND=()
for t in "${TARGETS[@]}"; do
  [ -e "$t" ] && FOUND+=("$t")
done
while IFS= read -r d; do FOUND+=("$d"); done < <(find . -name __pycache__ -type d -not -path './.git/*' -prune 2>/dev/null)

if [ ${#FOUND[@]} -eq 0 ]; then
  echo "Nothing to remove. Demo is already clean."
  exit 0
fi

echo "This will delete:"
printf '  %s\n' "${FOUND[@]}"
if ! $ASSUME_YES; then
  read -r -p "Continue? [y/N] " reply
  [[ "$reply" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 1; }
fi

# Stop a uvicorn instance left running from the demo
pkill -f "uvicorn app.main:app" 2>/dev/null || true

rm -rf -- "${FOUND[@]}"
echo "Done. Demo reset$($REMOVE_SPEC && echo ' (including spec)')."
echo "Reminder: uninstall any demo Power (demo 05) from the Powers panel."
