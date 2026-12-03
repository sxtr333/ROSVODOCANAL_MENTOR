#!/usr/bin/env python3
"""PRESENTER: идея проекта + ИИ-архитектура + внутренний API (без «скриптов»)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rosvodo.presenter.deck_builder import SlideSpec
from rosvodo.presenter.styled_deck import build_styled_deck

API_DIAGRAM = """                    Внутренний API (единый контур)
┌─────────────────────────────────────────────────────────┐
│  FastAPI  +  MCP (Streamable HTTP)  +  X-API-Key        │
└─────────────────────────────────────────────────────────┘
         │                    │                    │
         ▼                    ▼                    ▼
   ┌──────────┐        ┌──────────────┐     ┌─────────────┐
   │ MENTOR   │        │  PRESENTER   │     │  Общие      │
   │ events   │        │  /v1/decks   │     │  Ollama     │
   │ prompter │        │  render_deck │     │  MinIO      │
   │ skill    │        │  layouts     │     │  Postgres   │
   └──────────┘        └──────────────┘     └─────────────┘"""

AI_DIAGRAM = """  ИИ-архитектура (два контура)

  Narrative (LLM)              Data (без генерации)
  ─────────────────            ───────────────────
  Ollama OpenAI-API            pandas / openpyxl
  qwen2.5 7B–32B               JSON / Excel заказчика
  только: outline, тексты      таблицы, графики, hash
  Langfuse — логи              python-pptx — сборка

  VLM (только MENTOR): qwen2.5vl:7b — скрин L1, не для KPI слайдов"""


def main() -> int:
    slides = [
        SlideSpec(
            "title_slide",
            "PRESENTER + внутренний API",
            ["Идея проекта · ИИ-архитектура · связка с MENTOR"],
        ),
        SlideSpec(
            "explainer",
            "Идея проекта",
            [
                "Два продукта в одном контуре Росводоканал (УИИ).",
                "Наставник (MENTOR): подсказки L1, пилот, метрики процесса.",
                "Презентатор (PRESENTER): сборка .pptx для руководства из тех же данных.",
                "Всё строится вокруг внутреннего API — без «чата, который сам выдумал цифры».",
                "Сейчас: архитектура и прототипы идей; прод — сервисы за API (по ТЗ).",
            ],
        ),
        SlideSpec(
            "architecture",
            "Ось: внутренний API",
            [
                API_DIAGRAM,
                "Клиенты: UI позже, MCP-агенты, MENTOR → PRESENTER, RPA, 1С-контур.",
            ],
        ),
        SlideSpec(
            "architecture",
            "ИИ-архитектура",
            [AI_DIAGRAM],
        ),
        SlideSpec(
            "comparison_table",
            "Модели on-prem (ориентир 40 GB VRAM)",
            [],
            table_rows=[
                ["Назначение", "Модель", "Роль"],
                ["План слайдов, формулировки", "qwen2.5:7b-instruct", "PRESENTER P1"],
                ["Стабильнее outline", "qwen2.5:14b-instruct", "PRESENTER / опц."],
                ["Оператор L1, регламент", "qwen2.5:14b–32b", "MENTOR"],
                ["Скрин, OCR UI", "qwen2.5vl:7b", "MENTOR"],
                ["Тип графика (лёгкий)", "правила + опц. эмбеддинги", "PRESENTER P2"],
                ["Цифры KPI на слайде", "не LLM", "data-plane"],
            ],
        ),
        SlideSpec(
            "text_block",
            "Как создаём Презентатор (этапы)",
            [
                "1. API-контракт: POST /v1/decks, статус job, выдача .pptx из хранилища.",
                "2. Data-plane: шаблон заказчика + Excel → валидация → python-pptx.",
                "3. Narrative-plane: openai SDK → Ollama — только JSON outline слайдов.",
                "4. Visual Advisor: правила bar/line/pie; LLM — только если правил мало.",
                "5. MCP: render_deck, list_layouts; вход KPI от MENTOR (export_pilot_kpis).",
            ],
        ),
        SlideSpec(
            "comparison_table",
            "Что есть сейчас vs цель",
            [],
            table_rows=[
                ["Компонент", "Сейчас", "Цель"],
                ["Внутренний API Презентатора", "в ТЗ, не сервис", "FastAPI + очередь"],
                ["Сборка pptx", "идея P0 в коде", "PresentationFactory + MinIO"],
                ["LLM outline", "не подключён", "Ollama qwen2.5 + Langfuse"],
                ["MENTOR API", "частично :8010", "events, prompter, MCP out"],
                ["Сквозняк KPI", "концепт", "MCP → deck без копипаста"],
            ],
        ),
        SlideSpec(
            "explainer",
            "Связка MENTOR ↔ PRESENTER",
            [
                "MENTOR копит доказательства пилота и отдаёт KPI JSON через MCP.",
                "PRESENTER принимает тот же JSON + шаблон pptx + опционально текст брифа.",
                "LLM читает только бриф; KPI в слайды вставляет data-plane по ID полей.",
                "Пользователь получает файл из API, правит в PowerPoint при необходимости.",
            ],
        ),
        SlideSpec(
            "explainer",
            "Итог одной мыслью",
            [
                "Проект = внутренние микросервисы и MCP, не разрозненные скрипты.",
                "ИИ = отдельный narrative-слой; цифры = детерминированный контур.",
                "Дальше: утвердить API, шаблон заказчика, вынести Презентатор в сервис.",
            ],
        ),
    ]
    out = ROOT / "presentator" / "architecture" / "Vitamin_D" / "PRESENTER_vision_api_deck.pptx"
    meta = build_styled_deck(slides, out)
    print(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())