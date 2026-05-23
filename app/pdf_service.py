from __future__ import annotations

import os
from html import escape
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from app.services import build_design, build_electric, build_estimate, build_furniture, build_materials, build_summary


def _font() -> str:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont("DomIQFont", path))
            return "DomIQFont"
    return "Helvetica"


def _clean(text: str) -> str:
    return (
        escape(text)
        .replace("&lt;b&gt;", "")
        .replace("&lt;/b&gt;", "")
        .replace("\n", "<br/>")
    )


def generate_pdf(project: dict) -> str:
    Path("reports").mkdir(exist_ok=True)
    file_path = f"reports/domiq_project_{project['id']}.pdf"
    font = _font()
    doc = SimpleDocTemplate(file_path, pagesize=A4, rightMargin=34, leftMargin=34, topMargin=34, bottomMargin=34)
    styles = getSampleStyleSheet()
    title = ParagraphStyle("DomIQTitle", parent=styles["Title"], fontName=font, fontSize=18, leading=22)
    body = ParagraphStyle("DomIQBody", parent=styles["BodyText"], fontName=font, fontSize=10, leading=14, spaceAfter=9)

    blocks = [
        "DomIQ Pro Max — uy remonti hisoboti",
        build_summary(project),
        build_estimate(project),
        build_materials(project),
        build_electric(project),
        build_furniture(project),
        build_design(project),
    ]
    story = [Paragraph(_clean(blocks[0]), title), Spacer(1, 12)]
    for block in blocks[1:]:
        story.append(Paragraph(_clean(block), body))
        story.append(Spacer(1, 8))
    doc.build(story)
    return file_path
