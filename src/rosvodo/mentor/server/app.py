"""FastAPI — EventIngester (MVP по ТЗ §9.1)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import Body, FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from rosvodo.mentor.copilot_facade import build_hint, hotkey_next, ollama_health
from rosvodo.mentor.dedup import DedupStore
from rosvodo.mentor.settings import CopilotSettings, load_settings, save_settings, settings_to_public
from rosvodo.mentor.models import EventBatch, EventRecord, IngestResponse
from rosvodo.mentor.prompter_service import get_prompter
from rosvodo.mentor.skill_compiler import compile_skill_card, write_skill_card
from rosvodo.mentor.store import EventStore

DATA_ROOT = Path(__file__).resolve().parents[4] / "mentor-data"
dedup = DedupStore()
store = EventStore(DATA_ROOT / "store" / "events.json")

app = FastAPI(title="MENTOR Skill Compiler", version="0.2.0")

STATIC = Path(__file__).resolve().parents[1] / "desktop" / "static"
if STATIC.is_dir():
    app.mount("/desktop/static", StaticFiles(directory=STATIC), name="desktop-static")


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "component": "EventIngester", "version": "0.2.0", "copilot": "true"}


@app.get("/")
def root() -> RedirectResponse:
    return RedirectResponse(url="/desktop")


@app.post("/api/v1/events", response_model=IngestResponse)
def ingest_events(batch: EventBatch) -> IngestResponse:
    if not batch.events:
        raise HTTPException(status_code=400, detail="empty batch")
    session_id = batch.events[0].session_id
    kept, dropped = dedup.filter_events(batch.events)
    stored = store.append_many(kept) if kept else 0
    return IngestResponse(
        accepted=len(batch.events),
        dedup_dropped_md5=dropped,
        stored=stored,
        session_id=session_id,
    )


@app.get("/api/v1/sessions/{session_id}/events")
def list_session_events(session_id: str) -> list[dict[str, Any]]:
    return [e.to_storage() for e in store.by_session(session_id)]


@app.post("/api/v1/sessions/{session_id}/compile-skill")
def compile_session(session_id: str, skill_id: str = "oco.pilot.v1") -> dict[str, Any]:
    events = store.by_session(session_id)
    if not events:
        raise HTTPException(status_code=404, detail="no events for session")
    events.sort(key=lambda e: e.ts)
    card = compile_skill_card(events, skill_id=skill_id)
    out = DATA_ROOT / "skills" / f"{skill_id}.yaml"
    write_skill_card(card, out)
    return {"skill_id": skill_id, "path": str(out), "steps": len(card["steps"])}


@app.post("/api/v1/prompter/hint")
def prompter_hint(event: EventRecord) -> dict[str, Any]:
    """L1: контекст окна → текст подсказки (Copilot runtime)."""
    hint = get_prompter().on_event(event)
    return {
        "step_id": hint.step_id,
        "step_index": hint.step_index,
        "text": hint.text,
        "confidence": hint.confidence,
        "reason": hint.reason,
    }


@app.post("/api/v1/prompter/hotkey/{session_id}")
def prompter_hotkey(session_id: str, event: EventRecord) -> dict[str, Any]:
    hint = get_prompter().on_hotkey(session_id, event)
    return {"step_id": hint.step_id, "text": hint.text, "mode": "hotkey_next"}


@app.get("/api/v1/prompter/sessions/{session_id}")
def prompter_state(session_id: str) -> dict[str, Any]:
    return get_prompter().snapshot(session_id)


@app.get("/desktop")
def desktop_shell() -> FileResponse:
    index = STATIC / "index.html"
    if not index.is_file():
        raise HTTPException(status_code=404, detail="desktop UI not built")
    return FileResponse(index)


@app.get("/api/v1/copilot/settings")
def copilot_get_settings() -> dict[str, Any]:
    return settings_to_public(load_settings())


@app.put("/api/v1/copilot/settings")
def copilot_put_settings(patch: dict[str, Any] = Body(default_factory=dict)) -> dict[str, Any]:
    cur = load_settings()
    data = cur.model_dump()
    for key, val in patch.items():
        if key in data:
            data[key] = val
    updated = CopilotSettings.model_validate(data)
    save_settings(updated)
    return settings_to_public(updated)


@app.get("/api/v1/copilot/ollama/health")
def copilot_ollama_health() -> dict[str, Any]:
    return ollama_health(load_settings())


@app.post("/api/v1/copilot/hint")
def copilot_hint(body: dict[str, Any] = Body(default_factory=dict)) -> dict[str, Any]:
    use_vision = bool(body.get("vision"))
    return build_hint(load_settings(), use_vision=use_vision)


@app.post("/api/v1/copilot/hotkey")
def copilot_hotkey() -> dict[str, Any]:
    return hotkey_next(load_settings())


def create_app() -> FastAPI:
    return app