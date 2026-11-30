#!/usr/bin/env bash
# Reset the url-shortener demo so it can be delivered again.
#
# Default: removes the implementation (code, tests, db, venv, caches) but keeps
#          the spec in .kiro/specs/url-shortener.
# --all  : also removes the spec, for a from-scratch "write the spec live" demo.
# -y     : skip the confirmation prompt.
#
# Never touches .git, demo.md, teardown.sh, or other specs.

set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

REMOVE_SPEC=false
ASSUME_YES=false
for arg in "$@"; do
  case "$arg" in
    --all) REMOVE_SPEC=true ;;
    -y|--yes) ASSUME_YES=true ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 1 ;;
  esac
done

TARGETS=(
  app tests requirements.txt
  links.db links.db-journal links.db-wal links.db-shm
  .venv venv .pytest_cache .hypothesis .mypy_cache .ruff_cache
)
if $REMOVE_SPEC; then
  TARGETS+=(.kiro/specs/url-shortener)
fi

FOUND=()
for t in "${TARGETS[@]}"; do
  [ -e "$t" ] && FOUND+=("$t")
done
# __pycache__ directories anywhere outside .git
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
