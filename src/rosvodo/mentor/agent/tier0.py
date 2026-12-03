"""Tier-0 сенсор: replay (dev) и live (Linux: активное окно)."""

from __future__ import annotations

import platform
import subprocess
import time
import uuid
from pathlib import Path
from typing import Literal

from rosvodo.mentor.models import EventRecord


def _active_window_windows() -> tuple[str, str]:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32  # type: ignore[attr-defined]
    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd)
    buff = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buff, length + 1)
    title = buff.value or "untitled"
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    app = "win32"
    if "1с" in title.lower() or "1c" in title.lower():
        app = "1cv8"
    elif pid.value:
        try:
            import psutil

            app = Path(psutil.Process(pid.value).name()).stem.lower()
        except Exception:
            app = "win32"
    return app, title


def _active_window_linux() -> tuple[str, str]:
    try:
        title = subprocess.check_output(
            ["xdotool", "getwindowfocus", "getwindowname"],
            text=True,
            timeout=2,
        ).strip()
        cls = subprocess.check_output(
            ["xdotool", "getwindowfocus", "getwindowclassname"],
            text=True,
            timeout=2,
        ).strip()
        app = cls.split(".")[-1] if cls else "unknown"
        if "бухгалтерия" in title.lower() or "1c:enterprise" in title.lower():
            app = "1cv8"
        return app, title or "untitled"
    except (subprocess.SubprocessError, FileNotFoundError):
        return "linux", "Cursor / dev"


def replay_oco_session(session_id: str | None = None) -> list[EventRecord]:
    sid = session_id or str(uuid.uuid4())
    script = [
        ("1cv8", "1С — Реестр платежей", "focus", None),
        ("1cv8", "1С — Реестр платежей", "click_filter", None),
        ("1cv8", "1С — Реестр платежей", "focus", None),
        ("browser", "Портал ЛК — договор", "focus", None),
        ("excel", "Сверка.xlsx", "focus", None),
        ("1cv8", "1С — Реестр платежей", "validate_row", "Проверяем сумму по договору"),
    ]
    t0 = time.time()
    out: list[EventRecord] = []
    for i, (app, title, action, voice) in enumerate(script):
        out.append(
            EventRecord(
                session_id=sid,
                ts=t0 + i * 1.1,
                app=app,
                window_title=title,
                action=action,
                voice_anchor=voice,
                correlation_id=sid[:8],
            )
        )
    return out


def active_window() -> tuple[str, str]:
    system = platform.system()
    if system == "Windows":
        try:
            return _active_window_windows()
        except Exception:
            return "win32", "Foreground window"
    if system == "Linux":
        return _active_window_linux()
    return "dev-host", "Local session"


def sample_live(
    session_id: str,
    samples: int = 5,
    interval: float = 2.0,
) -> list[EventRecord]:
    app, title = active_window()

    events: list[EventRecord] = []
    for i in range(samples):
        app, title = active_window()
        events.append(
            EventRecord(
                session_id=session_id,
                app=app,
                window_title=title,
                action="focus" if i == 0 else "pulse",
            )
        )
        if i < samples - 1:
            time.sleep(interval)
    return events


def collect(mode: Literal["replay", "live"], session_id: str | None = None) -> list[EventRecord]:
    sid = session_id or str(uuid.uuid4())
    if mode == "replay":
        return replay_oco_session(sid)
    return sample_live(sid)