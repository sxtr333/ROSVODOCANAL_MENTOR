#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
[[ -f "$ROOT/mentor-data/storage.env" ]] && source "$ROOT/mentor-data/storage.env"
export PYTHONPATH="$ROOT/src"
export MENTOR_URL="${MENTOR_URL:-http://127.0.0.1:8010}"
exec python -m rosvodo.mentor.cli copilot