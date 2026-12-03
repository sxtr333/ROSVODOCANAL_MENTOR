#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv"
python3 -m venv "$VENV"
# shellcheck disable=SC1091
source "$VENV/bin/activate"
pip install -U pip wheel
# RTX 50 (sm_120) — нужен cu128+, не cu124
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
pip install -r "$ROOT/requirements-pilot.txt"