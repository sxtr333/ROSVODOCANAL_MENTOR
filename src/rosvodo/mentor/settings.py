"""Настройки Copilot Shell: соединение с API и локальными моделями."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SETTINGS_PATH = ROOT / "mentor-data" / "copilot_settings.json"


class CopilotSettings(BaseModel):
    api_base: str = "http://127.0.0.1:8010"
    ollama_host: str = Field(default_factory=lambda: os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"))
    llm_model: str = Field(default_factory=lambda: os.environ.get("MENTOR_LLM_MODEL", "qwen2.5:7b-instruct"))
    vlm_model: str = Field(default_factory=lambda: os.environ.get("MENTOR_VLM_MODEL", "qwen2.5vl:7b"))
    enable_rephrase: bool = False
    enable_vision: bool = False
    tier0_mode: str = "live"  # live | replay
    session_id: str = "copilot-shell"
    poll_interval_sec: float = 2.0
    skill_yaml: str = ""

    def skill_path(self) -> Path:
        if self.skill_yaml:
            return Path(self.skill_yaml)
        return ROOT / "mentor-data" / "skills" / "oco.pilot.v1.yaml"


def load_settings(path: Path | None = None) -> CopilotSettings:
    p = path or DEFAULT_SETTINGS_PATH
    if p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
        return CopilotSettings.model_validate(data)
    s = CopilotSettings()
    save_settings(s, p)
    return s


def save_settings(settings: CopilotSettings, path: Path | None = None) -> None:
    p = path or DEFAULT_SETTINGS_PATH
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(settings.model_dump_json(indent=2), encoding="utf-8")


def settings_to_public(settings: CopilotSettings) -> dict[str, Any]:
    return settings.model_dump()