#!/usr/bin/env python3
"""Сборка pptx для защиты архитектуры MENTOR."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rosvodo.presenter.deck_builder import build_deck, deck_from_pilot_manifest, load_manifest


def main() -> int:
    manifest = load_manifest(ROOT / "data" / "mentor_defense_manifest.json")
    slides = deck_from_pilot_manifest(manifest)
    out = ROOT / "mentor" / "architecture" / "Vitamin_D" / "MENTOR_defense_deck.pptx"
    meta = build_deck(slides, out)
    print(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())