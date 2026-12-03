#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
[[ -f "$ROOT/mentor-data/storage.env" ]] && source "$ROOT/mentor-data/storage.env"
export PYTHONPATH="$ROOT/src"
export OLLAMA_MAX_LOADED_MODELS="${OLLAMA_MAX_LOADED_MODELS:-1}"
exec python -m rosvodo.mentor.cli app "$@"