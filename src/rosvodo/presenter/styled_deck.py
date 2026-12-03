"""Стилизованная сборка .pptx (урок / защита PRESENTER)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from rosvodo.presenter.deck_builder import SlideSpec

# Стиль «вода + акцент» (без логотипа заказчика — placeholder)
C_BG = RGBColor(15, 28, 42)
C_BAR = RGBColor(61, 155, 233)
C_TITLE = RGBColor(251, 191, 36)
C_BODY = RGBColor(232, 237, 245)
C_MUTED = RGBColor(148, 163, 184)
C_TABLE_HEAD = RGBColor(30, 58, 95)
C_TABLE_ROW = RGBColor(22, 40, 62)


def _style_bg(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = C_BG


def _accent_bar(slide) -> None:
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0),
        Inches(0),
        Inches(13.333),
        Inches(0.18),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_BAR
    bar.line.fill.background()


def _set_title(shape, text: str) -> None:
    shape.text = text
    tf = shape.text_frame
    tf.paragraphs[0].font.size = Pt(32)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = C_TITLE


def _add_bullets(
    slide, lines: list[str], top: float = 1.65, *, font_pt: int = 18, leading: int = 10
) -> None:
    box = slide.shapes.add_textbox(Inches(0.75), Inches(top), Inches(11.8), Inches(5.35))
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.level = 0
        size = font_pt
        if line.startswith("→"):
            size = font_pt + 1
        if line.startswith("▸") or line.endswith(":"):
            p.font.bold = True
            p.font.color.rgb = C_TITLE
        else:
            p.font.color.rgb = C_BODY
        p.font.size = Pt(size)
        p.space_after = Pt(leading)


def _add_code_block(slide, text: str, top: float = 1.55) -> None:
    box = slide.shapes.add_textbox(Inches(0.65), Inches(top), Inches(12), Inches(5.4))
    tf = box.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Consolas"
    p.font.size = Pt(15)
    p.font.color.rgb = RGBColor(245, 196, 216)


def _add_table(slide, rows: list[list[str]], title_shape) -> None:
    _set_title(title_shape, title_shape.text)
    nrows, ncols = len(rows), len(rows[0])
    shape = slide.shapes.add_table(
        nrows, ncols, Inches(0.6), Inches(1.7), Inches(12.1), Inches(5.0)
    )
    table = shape.table
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(val)
            para = cell.text_frame.paragraphs[0]
            para.font.size = Pt(14 if ncols > 3 else 16)
            if r == 0:
                para.font.bold = True
                para.font.color.rgb = C_TITLE
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_TABLE_HEAD
            else:
                para.font.color.rgb = C_BODY
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_TABLE_ROW


def build_styled_deck(slides: list[SlideSpec], out_path: Path) -> dict[str, Any]:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for spec in slides:
        slide = prs.slides.add_slide(blank)
        _style_bg(slide)
        _accent_bar(slide)

        if spec.slide_type == "title_slide":
            tbox = slide.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.5), Inches(1.5))
            p = tbox.text_frame.paragraphs[0]
            p.text = spec.title
            p.font.size = Pt(44)
            p.font.bold = True
            p.font.color.rgb = C_TITLE
            p.alignment = PP_ALIGN.CENTER

            sub = slide.shapes.add_textbox(Inches(1), Inches(3.5), Inches(11.3), Inches(1.2))
            sp = sub.text_frame.paragraphs[0]
            sp.text = spec.body[0] if spec.body else ""
            sp.font.size = Pt(22)
            sp.font.color.rgb = C_MUTED
            sp.alignment = PP_ALIGN.CENTER

            foot = slide.shapes.add_textbox(Inches(1), Inches(6.3), Inches(11.3), Inches(0.5))
            fp = foot.text_frame.paragraphs[0]
            fp.text = "ГК «Росводоканал» · УИИ · Vitamin_D"
            fp.font.size = Pt(14)
            fp.font.color.rgb = C_BAR
            fp.alignment = PP_ALIGN.CENTER
            continue

        tbox = slide.shapes.add_textbox(Inches(0.75), Inches(0.45), Inches(12), Inches(0.9))
        title_ph = tbox
        title_ph.text = spec.title
        _set_title(title_ph, spec.title)

        if spec.slide_type == "comparison_table" and spec.table_rows:
            _add_table(slide, spec.table_rows, title_ph)
        elif spec.slide_type == "architecture":
            _add_code_block(slide, spec.body[0] if spec.body else "")
            if len(spec.body) > 1:
                _add_bullets(slide, spec.body[1:], top=4.85, font_pt=14, leading=6)
        elif spec.slide_type == "explainer":
            _add_bullets(slide, spec.body, font_pt=15, leading=8)
        else:
            _add_bullets(slide, spec.body)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return {
        "path": str(out_path),
        "slide_count": len(prs.slides),
        "bytes": out_path.stat().st_size,
        "styled": True,
    }