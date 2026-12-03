"""Локальный vision + LLM (Ollama) для Tier-1 Prompter Copilot."""

from rosvodo.mentor.vision.ollama_client import OllamaClient
from rosvodo.mentor.vision.screen import capture_screenshot
from rosvodo.mentor.vision.tier1 import rephrase_hint, vision_context_line

__all__ = [
    "OllamaClient",
    "capture_screenshot",
    "rephrase_hint",
    "vision_context_line",
]