#!/usr/bin/env bash
# CPU limit ~75% одного процесса (на 16 ядрах суммарно укладываемся в <80% при одном воркере)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv"
if [[ ! -d "$VENV" ]]; then
  bash "$ROOT/scripts/setup_venv.sh"
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate"
export PYTHONPATH="$ROOT/src"
CPU_LIMIT="${ROSVODO_CPU_LIMIT:-75}"
exec cpulimit -l "$CPU_LIMIT" -f -- "$VENV/bin/python" "$ROOT/scripts/run_pilot.py" "$@"