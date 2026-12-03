#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT/.venv/bin/activate"
pip install 'PySide6>=6.6.0' 'pynput>=1.7.6'
echo "Запуск: ./scripts/run_copilot_app.sh"