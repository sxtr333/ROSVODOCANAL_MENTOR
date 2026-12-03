#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
. .venv/bin/activate
python3 scripts/build_mentor_vision_deck.py
exec libreoffice --impress "$ROOT/mentor/architecture/Vitamin_D/MENTOR_vision_deck.pptx"