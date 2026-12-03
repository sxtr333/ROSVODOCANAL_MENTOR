#!/usr/bin/env python3
"""Полный пилотный прогон: MENTOR event dedup (GPU) + PRESENTER deck (.pptx)."""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rosvodo.tz_summary import MENTOR_TZ_ANCHORS, PRESENTER_TZ_ANCHORS
from rosvodo.mentor.event_pipeline import pipeline_report
from rosvodo.presenter.deck_builder import build_deck, deck_from_pilot_manifest, load_manifest
from rosvodo.presenter.visual_advisor_gpu import rank_slide_types_gpu


def main() -> int:
    out_dir = ROOT / "output" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)

    import torch
    from sentence_transformers import SentenceTransformer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda":
        try:
            cap = torch.cuda.get_device_capability(0)
            arch = f"sm_{cap[0]}{cap[1]}"
            arch_list = torch.cuda.get_arch_list()
            if arch_list and arch not in arch_list and not any(
                a.startswith(f"sm_{cap[0]}") for a in arch_list
            ):
                print(f"WARN: {arch} not in torch arch list {arch_list}; trying CUDA anyway")
        except Exception as exc:  # noqa: BLE001
            print("WARN: capability check:", exc)
    print("=== TZ anchors (PRESENTER) ===")
    for a in PRESENTER_TZ_ANCHORS:
        print(" -", a)
    print("=== TZ anchors (MENTOR) ===")
    for a in MENTOR_TZ_ANCHORS:
        print(" -", a)

    # Лёгкая модель — основная нагрузка на GPU; CPU только загрузка весов
    model_name = os.environ.get("ROSVODO_EMBED_MODEL", "sentence-transformers/paraphrase-MiniLM-L3-v2")
    t0 = time.perf_counter()
    model = SentenceTransformer(model_name, device=device)
    if device == "cuda":
        torch.cuda.synchronize()
    print(f"Model {model_name} on {device} loaded in {time.perf_counter() - t0:.2f}s")

    manifest_path = ROOT / "data" / "pilot_manifest.json"
    manifest = load_manifest(manifest_path)

    mentor_report = pipeline_report(model, device)
    mentor_path = out_dir / "mentor_pipeline_report.json"
    mentor_path.write_text(json.dumps(mentor_report, ensure_ascii=False, indent=2), encoding="utf-8")

    catalog = [
        "bar_chart столбчатая диаграмма KPI",
        "pie_chart доли процентов",
        "line_chart временной ряд тренд",
        "comparison_table таблица сравнения",
        "text_block текстовый слайд",
    ]
    datasets = manifest["datasets_for_advisor"]
    advisor = rank_slide_types_gpu(model, datasets, catalog, device)
    advisor_path = out_dir / "visual_advisor_report.json"
    advisor_path.write_text(json.dumps(advisor, ensure_ascii=False, indent=2), encoding="utf-8")

    slides = deck_from_pilot_manifest(manifest)
    pptx_path = out_dir / "pilot_invest_deck.pptx"
    deck_meta = build_deck(slides, pptx_path)

    summary = {
        "device": device,
        "gpu_name": torch.cuda.get_device_name(0) if device == "cuda" else None,
        "mentor_report": str(mentor_path),
        "visual_advisor_report": str(advisor_path),
        "pptx": deck_meta,
        "tz_checked": True,
    }
    summary_path = out_dir / "pilot_run_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=== MENTOR pipeline ===")
    print(json.dumps(mentor_report["after_semantic_gpu"], ensure_ascii=False, indent=2))
    print("=== Visual Advisor ===")
    print(json.dumps(advisor, ensure_ascii=False, indent=2))
    print("=== PRESENTER deck ===")
    print(json.dumps(deck_meta, ensure_ascii=False, indent=2))
    print("Summary:", summary_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())