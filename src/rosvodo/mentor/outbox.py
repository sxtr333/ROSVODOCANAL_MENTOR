"""Offline-first outbox (JSONL), как в ТЗ."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

from rosvodo.mentor.models import EventRecord


class Outbox:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.pending = root / "pending.jsonl"
        self.sent = root / "sent.jsonl"

    def append(self, event: EventRecord) -> None:
        with self.pending.open("a", encoding="utf-8") as f:
            f.write(json.dumps(event.to_storage(), ensure_ascii=False) + "\n")

    def append_many(self, events: list[EventRecord]) -> None:
        for e in events:
            self.append(e)

    def iter_pending(self) -> Iterator[EventRecord]:
        if not self.pending.exists():
            return
        for line in self.pending.read_text(encoding="utf-8").splitlines():
            if line.strip():
                yield EventRecord.model_validate(json.loads(line))

    def clear_pending(self, archived: list[EventRecord]) -> None:
        with self.sent.open("a", encoding="utf-8") as f:
            for e in archived:
                f.write(json.dumps(e.to_storage(), ensure_ascii=False) + "\n")
        self.pending.write_text("", encoding="utf-8")

    def pending_count(self) -> int:
        if not self.pending.exists():
            return 0
        return sum(1 for ln in self.pending.read_text(encoding="utf-8").splitlines() if ln.strip())