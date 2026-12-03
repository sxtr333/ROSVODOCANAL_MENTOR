#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
. .venv/bin/activate
python3 scripts/build_presenter_stack_deck.py
exec libreoffice --impress "$ROOT/presentator/architecture/Vitamin_D/PRESENTER_stack_deck.pptx"