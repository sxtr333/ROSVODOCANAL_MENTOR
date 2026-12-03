"""MD5 + LRU дедупликация (ядро EventIngester)."""

from __future__ import annotations

from collections import OrderedDict

from rosvodo.mentor.models import EventRecord

LRU_SIZE = 10_000


class DedupStore:
    def __init__(self, capacity: int = LRU_SIZE) -> None:
        self.capacity = capacity
        self._keys: OrderedDict[str, None] = OrderedDict()

    def seen_or_add(self, key: str) -> bool:
        if key in self._keys:
            return True
        self._keys[key] = None
        if len(self._keys) > self.capacity:
            self._keys.popitem(last=False)
        return False

    def filter_events(self, events: list[EventRecord]) -> tuple[list[EventRecord], int]:
        kept: list[EventRecord] = []
        dropped = 0
        for e in events:
            if self.seen_or_add(e.md5_key()):
                dropped += 1
                continue
            kept.append(e)
        return kept, dropped