"""Фасад Copilot Shell: контекст, подсказка, модели (Win/Linux)."""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Any

import httpx

from rosvodo.mentor.agent.tier0 import collect, replay_oco_session
from rosvodo.mentor.copilot import CopilotHint
from rosvodo.mentor.models import EventRecord
from rosvodo.mentor.prompter_service import PrompterCopilot
from rosvodo.mentor.settings import CopilotSettings
from rosvodo.mentor.vision import capture_screenshot, rephrase_hint, vision_context_line
from rosvodo.mentor.vision.ollama_client import OllamaClient

_prompters: dict[str, PrompterCopilot] = {}


def get_prompter_for(skill_path: Path) -> PrompterCopilot:
    key = str(skill_path.resolve())
    if key not in _prompters:
        _prompters[key] = PrompterCopilot(skill_path=skill_path)
    return _prompters[key]


def current_event(settings: CopilotSettings) -> EventRecord:
    sid = settings.session_id or str(uuid.uuid4())
    if settings.tier0_mode == "replay":
        events = replay_oco_session(sid)
        return events[-1]
    events = collect("live", session_id=sid)
    if events:
        ev = events[0]
        ev.session_id = sid
        return ev
    return EventRecord(session_id=sid, app="unknown", window_title="", action="focus")


def build_hint(
    settings: CopilotSettings,
    event: EventRecord | None = None,
    *,
    use_vision: bool | None = None,
) -> dict[str, Any]:
    ev = event or current_event(settings)
    prompter = get_prompter_for(settings.skill_path())
    hint = prompter.on_event(ev)
    text = hint.text
    extras: dict[str, Any] = {}

    if settings.enable_rephrase:
        os.environ["OLLAMA_HOST"] = settings.ollama_host.rstrip("/")
        os.environ["MENTOR_LLM_MODEL"] = settings.llm_model
        client = OllamaClient(base_url=settings.ollama_host)
        if client.has_model(settings.llm_model):
            text = rephrase_hint(text, client)
            extras["rephrase"] = True

    run_vision = settings.enable_vision if use_vision is None else (use_vision and settings.enable_vision)
    if run_vision:
        os.environ["MENTOR_VLM_MODEL"] = settings.vlm_model
        shot = capture_screenshot()
        if shot and shot.exists():
            client = OllamaClient(base_url=settings.ollama_host)
            line = vision_context_line(shot, client)
            extras["vision"] = {"file": shot.name, "summary": line}
            hint = CopilotHint(
                hint.step_index,
                hint.step_id,
                text,
                hint.confidence,
                f"{hint.reason}; vision={line[:160]}",
            )

    return {
        "event": ev.model_dump(),
        "step_id": hint.step_id,
        "step_index": hint.step_index,
        "text": text,
        "confidence": hint.confidence,
        "reason": hint.reason,
        "snapshot": prompter.snapshot(ev.session_id),
        **extras,
    }


def hotkey_next(settings: CopilotSettings) -> dict[str, Any]:
    ev = current_event(settings)
    prompter = get_prompter_for(settings.skill_path())
    hint = prompter.on_hotkey(settings.session_id, ev)
    return {
        "step_id": hint.step_id,
        "text": hint.text,
        "mode": "hotkey_next",
        "snapshot": prompter.snapshot(settings.session_id),
    }


def ollama_health(settings: CopilotSettings) -> dict[str, Any]:
    base = settings.ollama_host.rstrip("/")
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.get(f"{base}/api/tags")
            r.raise_for_status()
            tags = [m.get("name", "") for m in r.json().get("models") or []]
        has_llm = any(t.split(":")[0] == settings.llm_model.split(":")[0] for t in tags)
        has_vlm = any(t.split(":")[0] == settings.vlm_model.split(":")[0] for t in tags)
        return {
            "ok": True,
            "host": base,
            "models": tags[:20],
            "llm_ready": has_llm,
            "vlm_ready": has_vlm,
        }
    except Exception as exc:
        return {"ok": False, "host": base, "error": str(exc)}