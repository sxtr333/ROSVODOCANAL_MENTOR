#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
[[ -f "$ROOT/mentor-data/storage.env" ]] && source "$ROOT/mentor-data/storage.env"
export PYTHONPATH="$ROOT/src"
exec python -m rosvodo.mentor.cli app "$@"