#!/usr/bin/env python3
"""PRESENTER — 3 слайда: проект + архитектура + связка с MENTOR."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rosvodo.presenter.deck_builder import SlideSpec
from rosvodo.presenter.styled_deck import build_styled_deck

ARCH = """Вход: описание + цифры (JSON / Excel)
              │
              ▼
     ┌────────────────────┐
     │   PRESENTER        │
     │  · план слайдов (ИИ, позже)   │
     │  · цифры (программа)          │
     │  · шаблон .pptx               │
     └─────────┬──────────┘
               ▼
         готовый .pptx

MENTOR (рядом): учит L1 → метрики пилота ──► те же цифры на вход"""


def main() -> int:
    slides = [
        SlideSpec(
            "title_slide",
            "PRESENTER — Презентатор",
            ["Сборка презентаций из отчётов · связка с MENTOR · УИИ"],
        ),
        SlideSpec(
            "explainer",
            "Что это за проект",
            [
                "Презентатор собирает файл PowerPoint из описания и таблиц с цифрами.",
                "Нейросеть не придумывает KPI: числа только из файла заказчика.",
                "Наставник (MENTOR) помогает сотруднику в 1С; Презентатор упаковывает эффект пилота в слайды.",
                "Два продукта — одна платформа: позже метрики с Наставника попадут сюда автоматически.",
            ],
        ),
        SlideSpec(
            "architecture",
            "Архитектура в двух словах",
            [ARCH],
        ),
        SlideSpec(
            "explainer",
            "Что к чему",
            [
                "MENTOR — вход: работа оператора, пилот ОЦО. Выход: KPI и факты пилота.",
                "Файл manifest / Excel — вход Презентатора: текст слайдов + таблицы + данные для графиков.",
                "Скрипт run_pilot (сейчас) или API (позже) — запускает сборку → .pptx.",
                "На слайдах: слова из описания; цифры из таблицы; оформление из шаблона Росводоканала.",
            ],
        ),
    ]
    out = ROOT / "presentator" / "architecture" / "Vitamin_D" / "PRESENTER_simple_3slides.pptx"
    meta = build_styled_deck(slides, out)
    print(meta)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())