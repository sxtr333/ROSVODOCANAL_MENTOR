"""Телесуфлёр L1: текст + опционально edge-tts."""

from __future__ import annotations

import asyncio
from pathlib import Path


def hint_text(step: dict) -> str:
    voice = step.get("voice_hint")
    target = step.get("ui_target", {})
    name = target.get("name", "окно")
    if voice:
        return voice
    action = step.get("action", "действие")
    return f"Шаг {step.get('id')}: в «{name}» — {action}"


async def speak_edge_tts(text: str, out_mp3: Path, voice: str = "ru-RU-DmitryNeural") -> Path:
    import edge_tts

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(out_mp3))
    return out_mp3


def speak(text: str, out_mp3: Path, voice: str = "ru-RU-DmitryNeural") -> Path | None:
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        print("[prompter] edge-tts не установлен: pip install edge-tts")
        print("[prompter] текст:", text)
        return None
    try:
        return asyncio.run(speak_edge_tts(text, out_mp3, voice=voice))
    except Exception as exc:  # noqa: BLE001
        print(f"[prompter] TTS недоступен ({exc}); остаётся только текст")
        return None