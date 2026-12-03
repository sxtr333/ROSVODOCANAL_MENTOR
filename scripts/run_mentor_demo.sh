#!/usr/bin/env bash
# Полный цикл MENTOR: сервер → record → sync → compile → (опц.) prompt
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv"
# shellcheck disable=SC1091
source "$VENV/bin/activate"
export PYTHONPATH="$ROOT/src"

URL="${MENTOR_URL:-http://127.0.0.1:8010}"
CPU_LIMIT="${ROSVODO_CPU_LIMIT:-75}"

if ! curl -sf "$URL/health" | grep -q '"copilot":"true"' 2>/dev/null; then
  echo "Запускаю сервер Copilot 0.2 на :8010..."
  pkill -f "rosvodo.mentor.cli serve" 2>/dev/null || true
  sleep 0.3
  cpulimit -l "$CPU_LIMIT" -f -- "$VENV/bin/python" -m rosvodo.mentor.cli serve &
  SRV=$!
  for _ in $(seq 1 30); do
    curl -sf "$URL/health" >/dev/null && break
    sleep 0.3
  done
else
  SRV=""
fi

cpulimit -l "$CPU_LIMIT" -f -- "$VENV/bin/python" -m rosvodo.mentor.cli record --mode replay
cpulimit -l "$CPU_LIMIT" -f -- "$VENV/bin/python" -m rosvodo.mentor.cli sync --url "$URL"
cpulimit -l "$CPU_LIMIT" -f -- "$VENV/bin/python" -m rosvodo.mentor.cli compile --url "$URL"

echo "Skill card: $ROOT/mentor-data/skills/oco.pilot.v1.yaml"
echo "--- Prompter Copilot (validate_row) ---"
cpulimit -l "$CPU_LIMIT" -f -- "$VENV/bin/python" -m rosvodo.mentor.cli guide --event-index 5

if [[ -n "${SRV:-}" ]]; then
  kill "$SRV" 2>/dev/null || true
fi