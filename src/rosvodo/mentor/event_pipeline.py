"""Synthetic event stream + semantic dedup prototype (GPU embeddings)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, asdict
from typing import Any

import numpy as np


@dataclass
class UIEvent:
    ts: float
    app: str
    window_title: str
    action: str

    def canonical_text(self) -> str:
        return f"{self.app}|{self.window_title}|{self.action}"

    def md5_key(self) -> str:
        return hashlib.md5(self.canonical_text().encode()).hexdigest()


def synthetic_oco_session() -> list[UIEvent]:
    return [
        UIEvent(0.0, "1cv8", "1С — Реестр платежей", "focus"),
        UIEvent(1.2, "1cv8", "1С — Реестр платежей", "click_filter"),
        UIEvent(2.0, "1cv8", "1С — Реестр платежей", "focus"),
        UIEvent(3.5, "browser", "Портал ЛК — договор", "focus"),
        UIEvent(4.0, "excel", "Сверка.xlsx", "focus"),
        UIEvent(5.1, "1cv8", "1С — Реестр платежей", "validate_row"),
    ]


def dedup_md5(events: list[UIEvent]) -> tuple[list[UIEvent], int]:
    seen: set[str] = set()
    out: list[UIEvent] = []
    dropped = 0
    for e in events:
        k = e.md5_key()
        if k in seen:
            dropped += 1
            continue
        seen.add(k)
        out.append(e)
    return out, dropped


def dedup_semantic_gpu(
    model,
    events: list[UIEvent],
    device: str,
    threshold: float = 0.92,
) -> tuple[list[UIEvent], int, list[dict[str, Any]]]:
    if not events:
        return [], 0, []
    texts = [e.canonical_text() for e in events]
    emb = model.encode(texts, convert_to_numpy=True, device=device, show_progress_bar=False)
    emb = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9)

    kept: list[UIEvent] = []
    kept_emb: list[np.ndarray] = []
    dropped = 0
    pairs: list[dict[str, Any]] = []

    for i, e in enumerate(events):
        if not kept_emb:
            kept.append(e)
            kept_emb.append(emb[i])
            continue
        sims = [float(np.dot(emb[i], k)) for k in kept_emb]
        j = int(np.argmax(sims))
        if sims[j] >= threshold:
            dropped += 1
            pairs.append(
                {
                    "dropped": e.canonical_text(),
                    "similar_to": kept[j].canonical_text(),
                    "cosine": round(sims[j], 4),
                }
            )
        else:
            kept.append(e)
            kept_emb.append(emb[i])

    return kept, dropped, pairs


def export_skill_steps(events: list[UIEvent]) -> list[dict[str, str]]:
    steps = []
    for idx, e in enumerate(events, start=1):
        steps.append(
            {
                "id": f"step_{idx}",
                "ui_target": e.window_title,
                "action": e.action,
                "autonomy": "L1",
            }
        )
    return steps


def pipeline_report(model, device: str) -> dict[str, Any]:
    raw = synthetic_oco_session()
    md5_events, md5_drop = dedup_md5(raw)
    sem_events, sem_drop, pairs = dedup_semantic_gpu(model, raw, device)
    return {
        "raw_count": len(raw),
        "after_md5": {"count": len(md5_events), "dropped": md5_drop},
        "after_semantic_gpu": {"count": len(sem_events), "dropped": sem_drop, "pairs": pairs},
        "skill_steps_draft": export_skill_steps(sem_events),
        "events_sample": [asdict(e) for e in raw[:3]],
    }