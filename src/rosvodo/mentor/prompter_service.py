"""Prompter Copilot runtime: сопоставление контекста и push подсказки (API + WS задел)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from rosvodo.mentor.copilot import CopilotHint, guide_for_event, load_skill_card, locate_step, next_hint
from rosvodo.mentor.models import EventRecord

DEFAULT_SKILL = Path(__file__).resolve().parents[3] / "mentor-data" / "skills" / "oco.pilot.v1.yaml"


class PrompterCopilot:
    """Рантайм L1: один Skill Card, состояние текущего шага сессии."""

    def __init__(self, skill_path: Path | None = None) -> None:
        self.skill_path = skill_path or DEFAULT_SKILL
        self._card: dict[str, Any] | None = None
        self._step_by_session: dict[str, int] = {}

    @property
    def card(self) -> dict[str, Any]:
        if self._card is None:
            self._card = load_skill_card(self.skill_path)
        return self._card

    def on_event(self, event: EventRecord) -> CopilotHint:
        sid = event.session_id
        current = self._step_by_session.get(sid)
        hint = next_hint(event, self.card, current_step=current)
        self._step_by_session[sid] = hint.step_index
        return hint

    def on_hotkey(self, session_id: str, event: EventRecord) -> CopilotHint:
        """Горячая клавиша «что дальше?» — форсировать следующий шаг."""
        cur = self._step_by_session.get(session_id, 0)
        steps = self.card.get("steps") or []
        nxt = min(cur + 1, len(steps) - 1)
        self._step_by_session[session_id] = nxt
        if steps:
            fake = event.model_copy(update={"action": steps[nxt].get("action", "focus")})
            return guide_for_event(fake, self.skill_path)
        return guide_for_event(event, self.skill_path)

    def snapshot(self, session_id: str) -> dict[str, Any]:
        idx = self._step_by_session.get(session_id, 0)
        steps = self.card.get("steps") or []
        step = steps[idx] if steps else {}
        return {
            "session_id": session_id,
            "skill_id": self.card.get("skill_id"),
            "current_step_index": idx,
            "current_step_id": step.get("id"),
            "autonomy_max": self.card.get("autonomy_max", "L2"),
        }


_prompter = PrompterCopilot()


def get_prompter() -> PrompterCopilot:
    return _prompter