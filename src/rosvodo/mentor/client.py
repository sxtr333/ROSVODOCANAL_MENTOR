"""Клиент sync: outbox → EventIngester."""

from __future__ import annotations

import httpx

from rosvodo.mentor.models import EventBatch, EventRecord


def push_events(base_url: str, events: list[EventRecord]) -> dict:
    batch = EventBatch(events=events)
    with httpx.Client(base_url=base_url, timeout=30.0) as client:
        r = client.post("/api/v1/events", json=batch.model_dump())
        r.raise_for_status()
        return r.json()


def compile_skill(base_url: str, session_id: str, skill_id: str = "oco.pilot.v1") -> dict:
    with httpx.Client(base_url=base_url, timeout=60.0) as client:
        r = client.post(
            f"/api/v1/sessions/{session_id}/compile-skill",
            params={"skill_id": skill_id},
        )
        r.raise_for_status()
        return r.json()