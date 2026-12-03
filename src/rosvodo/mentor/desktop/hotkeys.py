"""Глобальные сочетания клавиш (Linux/Windows) для скриншота."""

from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Any

_listener_thread: threading.Thread | None = None


def start_global_hotkeys(on_screenshot: Callable[[], None]) -> None:
    """Ctrl+Shift+F12 — скриншот (глобально, если установлен pynput)."""

    def _run() -> None:
        try:
            from pynput import keyboard
        except ImportError:
            return

        def on_activate() -> None:
            on_screenshot()

        # F12 редко занята в 1С; с Ctrl+Shift не мешает вводу
        hotkeys = keyboard.GlobalHotKeys(
            {
                "<ctrl>+<shift>+<f12>": on_activate,
            }
        )
        with hotkeys:
            hotkeys.join()

    global _listener_thread
    if _listener_thread and _listener_thread.is_alive():
        return
    t = threading.Thread(target=_run, name="mentor-hotkeys", daemon=True)
    _listener_thread = t
    t.start()


def hotkey_help() -> str:
    return "Ctrl+Shift+F12 — скрин экрана + ответ (глобально)\nCtrl+Shift+R — отправить вопрос в чат (в окне)"