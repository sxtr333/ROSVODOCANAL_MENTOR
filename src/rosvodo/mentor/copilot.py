"""Prompter Copilot: контекст → следующий шаг Skill Card (ShadowHint-подобный UX, on-prem)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from rosvodo.mentor.models import EventRecord
from rosvodo.mentor.prompter import hint_text


@dataclass
class CopilotHint:
    step_index: int
    step_id: str
    text: str
    confidence: float
    reason: str


def load_skill_card(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _matches_anchor(event: EventRecord, anchor: dict[str, Any]) -> bool:
    app_ok = anchor.get("app", "*") in ("*", event.app) or event.app == anchor.get("app")
    rx = anchor.get("title_regex")
    if rx:
        try:
            title_ok = bool(re.search(rx, event.window_title))
        except re.error:
            title_ok = rx in event.window_title
    else:
        title_ok = True
    return app_ok and title_ok


def locate_step(event: EventRecord, card: dict[str, Any]) -> int | None:
    steps: list[dict[str, Any]] = card.get("steps") or []
    if event.action not in ("focus", "pulse", ""):
        for i, step in enumerate(steps):
            if event.action == step.get("action"):
                return i
    for i, step in enumerate(steps):
        target = step.get("ui_target") or {}
        name = target.get("name", "")
        if name and name in event.window_title:
            return i
        if event.action == step.get("action"):
            return i
    for anchor in card.get("anchors") or []:
        if _matches_anchor(event, anchor):
            for i, step in enumerate(steps):
                target = step.get("ui_target") or {}
                if target.get("name", "")[:12] in event.window_title:
                    return i
    return None


def next_hint(
    event: EventRecord,
    card: dict[str, Any],
    current_step: int | None = None,
) -> CopilotHint:
    steps: list[dict[str, Any]] = card.get("steps") or []
    if not steps:
        return CopilotHint(-1, "", "Skill Card пуст", 0.0, "no_steps")

    idx = current_step if current_step is not None else locate_step(event, card)
    if idx is None:
        idx = 0
        reason = "context_unknown → с шага 1"
        conf = 0.5
    else:
        reason = f"контекст: {event.app}|{event.window_title}"
        conf = 0.92

    step = steps[idx]
    text = hint_text(step)
    next_idx = min(idx + 1, len(steps) - 1)
    if idx < len(steps) - 1:
        lookahead = hint_text(steps[next_idx])
        text = f"{text}\n→ Далее: {lookahead}"
    return CopilotHint(idx, step.get("id", f"step_{idx}"), text, conf, reason)


def guide_for_event(event: EventRecord, skill_path: Path) -> CopilotHint:
    card = load_skill_card(skill_path)
    return next_hint(event, card)