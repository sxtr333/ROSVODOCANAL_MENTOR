"""Чат с локальной LLM + фрагменты базы знаний + опциональный скриншот."""

from __future__ import annotations

import re
from pathlib import Path

from rosvodo.mentor.knowledge.store import DEFAULT_KB, search_snippets
from rosvodo.mentor.settings import CopilotSettings
from rosvodo.mentor.vision.ollama_client import OllamaClient

CHAT_SYSTEM = """Ты наставник L1 в ОЦО / 1С (Росводоканал). Только русский язык — ни иероглифов, ни английского, если не просят.
Отвечай кратко: пункты, регламент, следующий шаг оператору. Не пиши код и длинные статьи, если сотрудник этого не просил.
Опирайся на «База знаний». Нет данных — скажи прямо, не выдумывай операции и ПДн.
На болтовню («как дела») — одно вежливое предложение и предложи помощь по 1С/ОЦО."""

# Qwen2.5: меньше температура — меньше «ухода в китайский» и галлюцинаций.
LLM_OPTIONS = {"temperature": 0.35, "top_p": 0.9, "num_predict": 700, "repeat_penalty": 1.1}

_HAN = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff]")


def trim_language_bleed(text: str) -> str:
    """Обрезать ответ, если модель переключилась на CJK (типичный сбой Qwen)."""
    m = _HAN.search(text)
    if not m:
        return text.strip()
    head = text[: m.start()].strip()
    if len(head) >= 20:
        return head
    return (
        "Ответ модели ушёл не на русский. Переформулируй вопрос по 1С/ОЦО "
        "или нажми F12 по экрану с формой."
    )


def chat_reply(
    settings: CopilotSettings,
    user_text: str,
    *,
    screenshot: Path | None = None,
    kb_dir: Path | None = None,
) -> str:
    kb = search_snippets(user_text, kb_dir=kb_dir or DEFAULT_KB)
    prompt = f"""База знаний (фрагменты):
{kb}

Вопрос сотрудника:
{user_text}

Ответ:"""

    client = OllamaClient(base_url=settings.ollama_host)
    if screenshot and screenshot.exists() and client.has_model(settings.vlm_model):
        from rosvodo.mentor.vision.vlm import SCREEN_OCR_PROMPT, VLM_OPTIONS

        vision_note = client.generate(
            settings.vlm_model,
            SCREEN_OCR_PROMPT,
            image_path=screenshot,
            options=VLM_OPTIONS,
            timeout_s=240.0,
        )
        prompt = f"Контекст экрана: {vision_note}\n\n{prompt}"

    if not client.has_model(settings.llm_model):
        return (
            f"[нет LLM {settings.llm_model}] По базе знаний:\n\n{kb[:1500]}"
        )
    raw = client.generate(
        settings.llm_model,
        prompt,
        system=CHAT_SYSTEM,
        options=LLM_OPTIONS,
    )
    return trim_language_bleed(raw)