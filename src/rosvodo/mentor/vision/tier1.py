"""Tier-1: VLM контекст экрана + LLM перефраз (не меняет смысл шага)."""

from __future__ import annotations

import os
from pathlib import Path

from rosvodo.mentor.vision.ollama_client import OllamaClient

DEFAULT_VLM = os.environ.get("MENTOR_VLM_MODEL", "moondream")
DEFAULT_LLM = os.environ.get("MENTOR_LLM_MODEL", "qwen2.5:3b")

_VISION_PROMPT = (
    "Опиши кратко (1–2 предложения, русский): какое приложение и какое окно/форма видны. "
    "Не перечисляй персональные данные, суммы и договоры — только тип UI."
)

_REPHRASE_SYSTEM = (
    "Ты телесуфлёр L1. Перефразируй подсказку короче и проще, сохрани все действия и порядок. "
    "Не добавляй новых шагов и кнопок. Только русский текст, без markdown."
)


def vision_context_line(image_path: Path, client: OllamaClient | None = None) -> str:
    client = client or OllamaClient()
    if not client.has_model(DEFAULT_VLM):
        return f"[vision: нет модели {DEFAULT_VLM}, запусти scripts/setup_local_models.sh]"
    return client.generate(DEFAULT_VLM, _VISION_PROMPT, image_path=image_path)


def rephrase_hint(text: str, client: OllamaClient | None = None) -> str:
    client = client or OllamaClient()
    if not client.has_model(DEFAULT_LLM):
        return text
    prompt = f"Исходная подсказка:\n{text}\n\nПерефраз:"
    try:
        return client.generate(DEFAULT_LLM, prompt, system=_REPHRASE_SYSTEM)
    except Exception:
        return text