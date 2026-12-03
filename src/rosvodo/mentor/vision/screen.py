"""Захват экрана для dev (Linux)."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path


def capture_screenshot(out_dir: Path | None = None) -> Path | None:
    """Один кадр; без зависимостей кроме системных утилит."""
    out_dir = out_dir or Path(tempfile.gettempdir()) / "mentor-vision"
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = out_dir / f"screen_{ts}.png"

    env = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    if not env and not shutil.which("grim"):
        return None

    for cmd in (
        ["gnome-screenshot", "-f", str(out)],
        ["scrot", str(out)],
        ["import", "-window", "root", str(out)],
        ["grim", str(out)],
    ):
        if not shutil.which(cmd[0]):
            continue
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=15)
            if out.exists() and out.stat().st_size > 0:
                return out
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            continue
    return None