"""Скрин → VLM → LLM + база знаний (один вызов)."""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path

from rosvodo.mentor.knowledge.chat import (
    CHAT_SYSTEM,
    LLM_OPTIONS,
    chat_reply,
    trim_language_bleed,
)
from rosvodo.mentor.knowledge.store import search_snippets, DEFAULT_KB
from rosvodo.mentor.settings import CopilotSettings
from rosvodo.mentor.vision.ollama_client import OllamaClient
from rosvodo.mentor.vision.screen import capture_screenshot
from rosvodo.mentor.vision.vlm import SCREEN_OCR_PROMPT, VLM_OPTIONS, compact_vision_text

DEFAULT_SCREEN_QUESTION = (
    "По скриншоту рабочего экрана: что видишь (приложение, форма, без ПДн) "
    "и какой один следующий шаг оператору L1? Коротко, по пунктам."
)


def capture_and_answer(
    settings: CopilotSettings,
    user_text: str | None = None,
    screenshot: Path | None = None,
    on_progress: Callable[[str, int], None] | None = None,
) -> dict[str, str | bool]:
    def prog(msg: str, pct: int) -> None:
        if on_progress:
            on_progress(msg, pct)

    prog("Снимаю экран…", 10)
    shot = screenshot or capture_screenshot()
    if not shot or not shot.exists():
        return {
            "ok": False,
            "error": "Не удалось снять экран (gnome-screenshot / scrot / grim).",
            "shot": "",
            "answer": "",
        }

    client = OllamaClient(base_url=settings.ollama_host)
    question = (user_text or DEFAULT_SCREEN_QUESTION).strip()
    vision_line = ""
    if client.has_model(settings.vlm_model):
        prog(f"VLM ({settings.vlm_model})… OCR экрана, ~40–120 с", 35)
        try:
            vision_line = compact_vision_text(
                client.generate(
                    settings.vlm_model,
                    SCREEN_OCR_PROMPT,
                    image_path=shot,
                    options=VLM_OPTIONS,
                    timeout_s=240.0,
                    keep_alive=0,
                )
            )
        except RuntimeError as e:
            return {"ok": False, "error": str(e), "shot": str(shot), "answer": "", "vision": ""}
        client.unload(settings.vlm_model)
        time.sleep(1.0)
    else:
        prog("VLM не найден — пропуск", 35)

    prog("База знаний…", 55)
    kb = search_snippets(question, kb_dir=DEFAULT_KB)
    merged = f"{question}\n\nКонтекст экрана (VLM): {vision_line}\n\nБаза знаний:\n{kb[:4000]}"

    if client.has_model(settings.llm_model):
        prog(f"LLM ({settings.llm_model})… ~30–90 с", 75)
        try:
            answer = trim_language_bleed(
                client.generate(
                    settings.llm_model,
                    merged,
                    system=CHAT_SYSTEM,
                    options=LLM_OPTIONS,
                    timeout_s=180.0,
                    keep_alive="5m",
                )
            )
        except RuntimeError:
            answer = (
                f"(LLM временно недоступен — освободите VRAM: одна модель в Ollama.)\n\n"
                f"Контекст экрана:\n{vision_line[:1200]}"
            )
    else:
        prog("LLM (fallback)…", 75)
        answer = chat_reply(settings, question, screenshot=shot)

    prog("Готово", 100)
    return {
        "ok": True,
        "shot": str(shot),
        "vision": vision_line,
        "answer": answer,
        "error": "",
    }