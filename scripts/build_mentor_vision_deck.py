#!/usr/bin/env python3
"""MENTOR: идея · API · ИИ · связка с PRESENTER (к защите)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rosvodo.presenter.deck_builder import SlideSpec
from rosvodo.presenter.styled_deck import build_styled_deck

API_BLOCK = """        Внутренний API (MENTOR)
┌──────────────────────────────────────────────┐
│ FastAPI :8010  ·  X-API-Key  ·  MCP (план) │
└──────────────────────────────────────────────┘
     │              │                │
     ▼              ▼                ▼
 /events      /prompter/hint    compile-skill
 ingest       hotkey, copilot    → YAML Skill Card
     │              │                │
     └──────────────┴────────────────┘
                    ▼
            Ollama on-prem · knowledge/ · skills/

Связь с PRESENTER: export_pilot_kpis (MCP) → deck"""

AI_BLOCK = """ИИ в MENTOR — не «один чат на всё»

Уровень 0–1 (быстро, без тяжёлого ИИ):
  заголовок окна, UIA, Skill Card step → подсказка < 50 ms

Уровень скрин (F12):
  1) qwen2.5vl:7b — что на экране (OCR)
  2) qwen2.5:14b-instruct — ответ + mentor-data/knowledge/

Ночь (план): Whisper (голос эксперта), точечный OCR

Правило: шаг сценария = YAML, не «придумай LLM»"""


def main() -> int:
    slides = [
        SlideSpec(
            "title_slide",
            "MENTOR — Наставник",
            ["Skill Compiler + Prompter Copilot · on-prem · УИИ"],
        ),
        SlideSpec(
            "explainer",
            "Идея проекта",
            [
                "Регламент на бумаге ≠ как люди реально работают в 1С и ОЦО.",
                "Не склад скриншотов, а компилятор навыков: из действий → Skill Card (YAML).",
                "Prompter Copilot — подсказка L1 в моменте: как consumer-копилот, но открыто и on-prem.",
                "Пилот: один процесс ОЦО (1С + браузер + Office).",
            ],
        ),
        SlideSpec(
            "text_block",
            "Три уровня сбора",
            [
                "Tier-0: окно, процесс, UI — легко, постоянно.",
                "Tier-1: скрин только если мало уверенности; маскирование ПДн на ПК.",
                "Tier-2: голос наставника при записи master-class — якоря шагов.",
                "1С в RDP: два агента, связь событий correlation_id.",
            ],
        ),
        SlideSpec(
            "architecture",
            "Внутренний API",
            [API_BLOCK],
        ),
        SlideSpec(
            "architecture",
            "ИИ-архитектура",
            [AI_BLOCK],
        ),
        SlideSpec(
            "comparison_table",
            "Модели on-prem (ориентир)",
            [],
            table_rows=[
                ["Задача", "Модель", "Когда"],
                ["Экран L1", "qwen2.5vl:7b", "F12, vision"],
                ["Чат, регламент", "qwen2.5:14b-instruct", "текст + KB"],
                ["Следующий шаг (идеал)", "Skill Card YAML", "без LLM"],
                ["Перефраз (P2)", "лёгкая LLM", "опционально"],
                ["Ночной pipeline", "Whisper, OCR", "план"],
            ],
        ),
        SlideSpec(
            "explainer",
            "Prompter Copilot ★",
            [
                "Событие: в каком окне / шаге оператор.",
                "Copilot сопоставляет с утверждённым Skill Card.",
                "Ответ: voice_hint / toast — не новая инструкция от нейросети.",
                "Горячая клавиша и API POST /api/v1/prompter/hint.",
                "Явный режим — видно сотруднику и ИБ (не скрытый копилот).",
            ],
        ),
        SlideSpec(
            "text_block",
            "Сервер: от событий к навыку",
            [
                "События → dedup → граф доказательств (не лента кадров).",
                "Ночью: тяжёлые модели точечно.",
                "Наставник подтверждает → Skill Card v1, v2…",
                "Карта питает: подсказки L1, RPA L2–L3, KPI → PRESENTER.",
            ],
        ),
        SlideSpec(
            "comparison_table",
            "Сейчас vs цель",
            [],
            table_rows=[
                ["Компонент", "Сейчас", "Цель"],
                ["API :8010", "events, prompter, copilot", "+ WS, полный MCP"],
                ["Агент Tier-0", "Linux xdotool / план Windows", "GPO + outbox"],
                ["Skill Card", "YAML в репо", "compile-skill + human approve"],
                ["Демо UI", "Qt + Ollama", "тот же API для всех клиентов"],
                ["KPI → слайды", "концепт", "export_pilot_kpis → PRESENTER"],
            ],
        ),
        SlideSpec(
            "explainer",
            "Итог",
            [
                "MENTOR = внутренний API + Skill Card + on-prem LLM/VLM.",
                "Сначала правила и YAML — LLM усиливает, не подменяет регламент.",
                "Сквозняк с Презентатором: один пилот ОЦО, два продукта.",
                "Нужно от заказчика: тестовая 1С, регламент, подтверждение шагов L2.",
            ],
        ),
    ]
    out = ROOT / "mentor" / "architecture" / "Vitamin_D" / "MENTOR_vision_deck.pptx"
    meta = build_styled_deck(slides, out)
    print(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())