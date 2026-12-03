"""Простое файловое хранилище событий (dev; в проде — PostgreSQL)."""

from __future__ import annotations

import json
from pathlib import Path

from rosvodo.mentor.models import EventRecord


class EventStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def _load(self) -> list[dict]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def append_many(self, events: list[EventRecord]) -> int:
        data = self._load()
        data.extend(e.to_storage() for e in events)
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return len(events)  # noqa: RET504 — явный возврат для API

    def by_session(self, session_id: str) -> list[EventRecord]:
        return [
            EventRecord.model_validate(row)
            for row in self._load()
            if row.get("session_id") == session_id
        ]