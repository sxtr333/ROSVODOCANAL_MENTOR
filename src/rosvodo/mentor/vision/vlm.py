"""Промпты и параметры VLM для скрина (OCR + UI)."""

from __future__ import annotations

# Qwen2.5-VL: читает кириллицу и вёрстку лучше moondream.
SCREEN_OCR_PROMPT = """Скриншот рабочего стола Linux. Ответ строго на русском, не больше 25 уникальных строк.

1) Перечисли разные видимые надписи: заголовки окон, меню, кнопки, поля, вкладки (без повторов одной и той же строки).
2) Только текст, который реально виден; не выдумывай.
3) ФИО, счета, адреса → [ПДн].
4) Последняя строка: «Главное приложение: …» (1С, MENTOR, браузер и т.д.)."""

VLM_OPTIONS = {
    "temperature": 0.1,
    "num_predict": 400,
    "top_p": 0.85,
    "repeat_penalty": 1.25,
}


def compact_vision_text(text: str, *, max_lines: int = 35) -> str:
    """Убрать зацикливание VLM (повтор одной строки)."""
    seen: set[str] = set()
    out: list[str] = []
    for raw in text.splitlines():
        line = raw.strip().lstrip("-•* ").strip()
        if not line or line in seen:
            continue
        seen.add(line)
        out.append(line)
        if len(out) >= max_lines:
            break
    tail = "\n".join(out).strip()
    if len(seen) == 1 and len(out) > 3:
        return f"{out[0]} (модель зациклилась — доверяй скрину глазами)"
    return tail or text.strip()[:800]