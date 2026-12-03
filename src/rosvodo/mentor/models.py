"""Модель событий MENTOR (Tier-0, совместимо с ТЗ Event)."""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


def new_event_id() -> str:
    return str(uuid.uuid4())


class EventRecord(BaseModel):
    event_id: str = Field(default_factory=new_event_id)
    session_id: str
    user_id: str = "pilot_user"
    ts: float = Field(default_factory=lambda: datetime.now(timezone.utc).timestamp())
    app: str
    window_title: str
    action: str = "focus"
    tier: int = 0
    correlation_id: str | None = None
    voice_anchor: str | None = None

    def canonical_text(self) -> str:
        return f"{self.app}|{self.window_title}|{self.action}"

    def md5_key(self) -> str:
        return hashlib.md5(self.canonical_text().encode()).hexdigest()

    def to_storage(self) -> dict[str, Any]:
        return self.model_dump()


class EventBatch(BaseModel):
    events: list[EventRecord]


class IngestResponse(BaseModel):
    accepted: int
    dedup_dropped_md5: int
    stored: int
    session_id: str