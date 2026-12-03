"""Skill Compiler: цепочка событий → Skill Card YAML."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from rosvodo.mentor.models import EventRecord


def compile_skill_card(
    events: list[EventRecord],
    skill_id: str,
    autonomy_max: str = "L2",
) -> dict[str, Any]:
    anchors: list[dict[str, str]] = []
    seen_apps: set[str] = set()
    for e in events:
        if e.app in seen_apps:
            continue
        seen_apps.add(e.app)
        anchors.append(
            {
                "app": e.app,
                "title_regex": f".*{e.window_title[:24]}.*",
            }
        )

    steps = []
    for idx, e in enumerate(events, start=1):
        step: dict[str, Any] = {
            "id": f"step_{idx}",
            "ui_target": {"name": e.window_title, "role": "Window"},
            "action": e.action,
            "autonomy": "L1",
        }
        if e.voice_anchor:
            step["voice_hint"] = e.voice_anchor
        steps.append(step)

    return {
        "skill_id": skill_id,
        "version": 1,
        "autonomy_max": autonomy_max,
        "anchors": anchors,
        "steps": steps,
        "kpi_targets": {
            "hint_coverage": 0.8,
            "median_duration_sec": 300,
        },
        "mcp_exports": [{"tool": "export_pilot_kpis", "maps_to_presenter_slide": "effects_table"}],
    }


def write_skill_card(card: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.dump(card, allow_unicode=True, sort_keys=False, default_flow_style=False),
        encoding="utf-8",
    )
    return path