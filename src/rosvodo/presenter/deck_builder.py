"""Minimal P0 deck builder (Dual-Plane data plane only)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.util import Inches, Pt


@dataclass
class SlideSpec:
    slide_type: str
    title: str
    body: list[str]
    table_rows: list[list[str]] | None = None


def build_deck(slides: list[SlideSpec], out_path: Path) -> dict[str, Any]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    for spec in slides:
        if spec.slide_type == "title_slide":
            layout = prs.slide_layouts[0]
            slide = prs.slides.add_slide(layout)
            slide.shapes.title.text = spec.title
            if len(slide.placeholders) > 1:
                slide.placeholders[1].text = spec.body[0] if spec.body else ""
        elif spec.slide_type == "comparison_table" and spec.table_rows:
            layout = prs.slide_layouts[5] if len(prs.slide_layouts) > 5 else prs.slide_layouts[1]
            slide = prs.slides.add_slide(layout)
            slide.shapes.title.text = spec.title
            rows, cols = len(spec.table_rows), len(spec.table_rows[0])
            left, top, width, height = Inches(0.8), Inches(1.8), Inches(11.5), Inches(4.5)
            shape = slide.shapes.add_table(rows, cols, left, top, width, height)
            table = shape.table
            for r, row in enumerate(spec.table_rows):
                for c, val in enumerate(row):
                    table.cell(r, c).text = str(val)
        else:
            layout = prs.slide_layouts[1]
            slide = prs.slides.add_slide(layout)
            slide.shapes.title.text = spec.title
            tf = slide.placeholders[1].text_frame
            tf.clear()
            for i, line in enumerate(spec.body):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                p.text = line
                p.font.size = Pt(18)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return {
        "path": str(out_path),
        "slide_count": len(prs.slides),
        "bytes": out_path.stat().st_size,
    }


def deck_from_pilot_manifest(manifest: dict[str, Any]) -> list[SlideSpec]:
    slides: list[SlideSpec] = []
    slides.append(
        SlideSpec(
            "title_slide",
            manifest["title"],
            [manifest.get("subtitle", "Пилот DPDC + Skill Compiler")],
        )
    )
    slides.append(
        SlideSpec(
            "text_block",
            "Контекст пилота",
            manifest.get("context_bullets", []),
        )
    )
    kpi = manifest.get("kpi_table", [])
    if kpi:
        header = list(kpi[0].keys())
        rows = [header] + [[str(r[k]) for k in header] for r in kpi]
        slides.append(
            SlideSpec(
                "comparison_table",
                "Эффекты (data-plane, без LLM)",
                [],
                table_rows=rows,
            )
        )
    slides.append(
        SlideSpec(
            "text_block",
            "Архитектура",
            manifest.get("architecture_bullets", []),
        )
    )
    return slides


def load_manifest(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))