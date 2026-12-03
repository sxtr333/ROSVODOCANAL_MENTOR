#!/usr/bin/env bash
# Перезапуск API после обновления кода (старый процесс без /desktop даёт 404).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
[[ -f "$ROOT/mentor-data/storage.env" ]] && source "$ROOT/mentor-data/storage.env"
export PYTHONPATH="$ROOT/src"
export OLLAMA_MAX_LOADED_MODELS="${OLLAMA_MAX_LOADED_MODELS:-1}"
pkill -f "rosvodo.mentor.cli serve" 2>/dev/null || true
pkill -f "rosvodo.mentor.cli copilot" 2>/dev/null || true
sleep 0.4
echo "Старт :8010 (Copilot 0.2)..."
exec python -m rosvodo.mentor.cli serve