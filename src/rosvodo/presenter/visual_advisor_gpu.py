"""Visual Advisor: rules + GPU embeddings for layout similarity (P2 pilot)."""

from __future__ import annotations

import importlib.util
import sys  # noqa: F401 — used for dynamic module load
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
POC = ROOT / "presentator" / "poc" / "visual_advisor_demo.py"


def _load_rule_advisor():
    spec = importlib.util.spec_from_file_location("visual_advisor_demo", POC)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader
    sys.modules["visual_advisor_demo"] = mod
    spec.loader.exec_module(mod)
    return mod.profile_table, mod.advise


def embed_dataset_descriptions(
    model,
    datasets: dict[str, list[dict[str, Any]]],
    device: str,
) -> dict[str, np.ndarray]:
    texts = []
    keys = []
    for name, rows in datasets.items():
        cols = ", ".join(rows[0].keys()) if rows else "empty"
        texts.append(f"dataset {name}: {len(rows)} rows, columns: {cols}")
        keys.append(name)
    emb = model.encode(texts, convert_to_numpy=True, device=device, show_progress_bar=False)
    return dict(zip(keys, emb, strict=True))


def rank_slide_types_gpu(
    model,
    datasets: dict[str, list[dict[str, Any]]],
    slide_type_catalog: list[str],
    device: str,
) -> dict[str, dict[str, Any]]:
    profile_table, advise = _load_rule_advisor()
    type_emb = model.encode(slide_type_catalog, convert_to_numpy=True, device=device, show_progress_bar=False)
    type_emb = type_emb / (np.linalg.norm(type_emb, axis=1, keepdims=True) + 1e-9)

    out: dict[str, dict[str, Any]] = {}
    for name, rows in datasets.items():
        rule_prof = profile_table(rows)
        rule_rec = advise(rule_prof, rows)
        desc = f"таблица KPI регионы график тренд {name}"
        q = model.encode([desc], convert_to_numpy=True, device=device, show_progress_bar=False)[0]
        q = q / (np.linalg.norm(q) + 1e-9)
        sims = (type_emb @ q).tolist()
        best_i = int(np.argmax(sims))
        out[name] = {
            "rule_based": asdict(rule_rec),
            "gpu_nearest_slide_type": slide_type_catalog[best_i],
            "gpu_similarity": round(sims[best_i], 4),
            "profile": asdict(rule_prof),
        }
    return out