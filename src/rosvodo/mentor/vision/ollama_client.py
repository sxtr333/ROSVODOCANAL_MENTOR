"""Минимальный клиент Ollama API (on-prem)."""

from __future__ import annotations

import base64
import os
from pathlib import Path

import httpx


class OllamaClient:
    def __init__(self, base_url: str | None = None, timeout_s: float = 120.0) -> None:
        self.base_url = (base_url or os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")).rstrip("/")
        self.timeout = timeout_s

    def tags(self) -> list[str]:
        with httpx.Client(timeout=10.0) as client:
            r = client.get(f"{self.base_url}/api/tags")
            r.raise_for_status()
            models = r.json().get("models") or []
            return [m.get("name", "") for m in models if m.get("name")]

    def has_model(self, name: str) -> bool:
        base = name.split(":")[0]
        for tag in self.tags():
            if tag == name or tag.split(":")[0] == base:
                return True
        return False

    def generate(
        self,
        model: str,
        prompt: str,
        *,
        image_path: Path | None = None,
        system: str | None = None,
        options: dict | None = None,
        timeout_s: float | None = None,
    ) -> str:
        body: dict = {"model": model, "prompt": prompt, "stream": False}
        if system:
            body["system"] = system
        if options:
            body["options"] = options
        if image_path is not None:
            raw = image_path.read_bytes()
            body["images"] = [base64.b64encode(raw).decode("ascii")]
        timeout = timeout_s if timeout_s is not None else self.timeout
        with httpx.Client(timeout=timeout) as client:
            r = client.post(f"{self.base_url}/api/generate", json=body)
            r.raise_for_status()
            return (r.json().get("response") or "").strip()