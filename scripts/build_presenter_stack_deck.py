#!/usr/bin/env python3
"""PRESENTER: техническая презентация — стек, LLM, связка с MENTOR."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rosvodo.presenter.deck_builder import SlideSpec
from rosvodo.presenter.styled_deck import build_styled_deck

STACK = """Сейчас (пилот):  manifest.json → run_pilot.py → python-pptx
                  Advisor: sentence-transformers MiniLM + CUDA

Целевой контур:
  Client / MENTOR (MCP export_pilot_kpis)
        → FastAPI  POST /v1/decks
        → Redis+Arq  →  PostgreSQL (статус job)
        → MinIO (шаблоны .pptx, результат)
        → pandas/openpyxl (цифры) | Ollama OpenAI-API (outline P1)
        → python-pptx  →  .pptx"""


def main() -> int:
    slides = [
        SlideSpec(
            "title_slide",
            "PRESENTER — технический стек",
            ["Инструменты · LLM · связка с MENTOR · УИИ"],
        ),
        SlideSpec(
            "explainer",
            "Суть продукта",
            [
                "Презентатор: сервис сборки .pptx из описания и таблиц.",
                "LLM не источник KPI: цифры только Excel / JSON / выгрузка пилота.",
                "LLM (P1): текст запроса → JSON-план слайдов (заголовки, типы, порядок).",
                "MENTOR: отдельный продукт; отдаёт KPI пилота → вход Презентатора (MCP).",
            ],
        ),
        SlideSpec(
            "architecture",
            "Архитектура: сейчас → цель",
            [STACK],
        ),
        SlideSpec(
            "comparison_table",
            "Стек по ТЗ (конкретные инструменты)",
            [],
            table_rows=[
                ["Слой", "Технология", "Фаза"],
                ["API", "FastAPI + Uvicorn", "P0"],
                ["Очередь", "Arq + Redis", "P0"],
                ["БД задач", "PostgreSQL 15 + asyncpg", "P0"],
                ["Файлы", "MinIO (S3)", "P0"],
                ["Сборка pptx", "python-pptx", "P0 ✓ в коде"],
                ["Таблицы", "pandas + openpyxl", "P1/P2"],
                ["LLM-клиент", "openai SDK → Ollama /v1", "P1"],
                ["Трейсинг LLM", "Langfuse", "P1"],
                ["Интеграция", "MCP Streamable HTTP", "P1"],
                ["PDF", "LibreOffice headless", "P2"],
            ],
        ),
        SlideSpec(
            "comparison_table",
            "Где участвует LLM (размерность)",
            [],
            table_rows=[
                ["Задача", "Модель (Ollama)", "VRAM ориентир"],
                ["План слайдов P1 (JSON outline)", "qwen2.5:7b-instruct", "~5–6 GB"],
                ["Или стабильнее outline", "qwen2.5:14b-instruct", "~10 GB"],
                ["Visual Advisor (пилот сейчас)", "MiniLM-L3-v2 (не LLM)", "~0.5 GB"],
                ["Цифры на слайдах", "без LLM", "CPU"],
                ["MENTOR чат/скрин (тот же хост)", "qwen2.5vl:7b + 14b/32b", "17–30 GB"],
            ],
        ),
        SlideSpec(
            "text_block",
            "Режимы P0 / P1 / P2",
            [
                "P0 — готовый JSON + шаблон .pptx, без LLM (наш run_pilot + deck_builder).",
                "P1 — текст описания → LLM → outline JSON → те же цифры из Excel.",
                "P2 — сырые данные → Advisor (правила + опц. LLM) → типы графиков.",
                "При падении LLM: откат на P0 с уведомлением (по ТЗ).",
            ],
        ),
        SlideSpec(
            "explainer",
            "Связка MENTOR → PRESENTER",
            [
                "MENTOR: события, Skill Card, KPI пилота ОЦО (FastAPI :8010, Qt, Ollama).",
                "Целевой шаг: MCP export_pilot_kpis → render_deck / POST /v1/decks.",
                "Сейчас в репо: data/pilot_manifest.json + scripts/run_pilot.sh.",
                "Один Ollama на сервере: outline Презентатора и чат MENTOR — по очереди или 14B общая.",
            ],
        ),
        SlideSpec(
            "comparison_table",
            "Команды пилота",
            [],
            table_rows=[
                ["Действие", "Команда"],
                ["Окружение", "./scripts/setup_venv.sh"],
                ["Демо pptx + Advisor", "./scripts/run_pilot.sh"],
                ["Вход данных", "data/pilot_manifest.json"],
                ["Выход", "output/generated/pilot_invest_deck.pptx"],
                ["Наставник UI", "./scripts/run_copilot_app.sh"],
            ],
        ),
        SlideSpec(
            "explainer",
            "Итог",
            [
                "Презентатор — не чат с выдуманными цифрами, а конвейер FastAPI + python-pptx.",
                "LLM только narrative (outline); data-plane — pandas и файлы заказчика.",
                "Пилот доказывает P0; P1 = Ollama qwen2.5 + openai SDK + Langfuse.",
                "С MENTOR: общая платформа, KPI пилота → автоматический deck.",
            ],
        ),
    ]
    out = ROOT / "presentator" / "architecture" / "Vitamin_D" / "PRESENTER_stack_deck.pptx"
    meta = build_styled_deck(slides, out)
    print(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())