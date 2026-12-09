"""Export report and matching slides from UTF-8 source files."""

from html import escape
from pathlib import Path
import re

from docx import Document
from docx.shared import Inches
from matplotlib import font_manager
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches as SI, Pt
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Table, TableStyle

from entrega_final.verificar_texto import check

ROOT = Path(__file__).resolve().parent
GREEN = "173C34"
TEXT = "243D35"
AMBER = "9A5626"


def paragraph(text, size=10, color=TEXT):
    check("Texto para exportação", text)
    glyphs = pdfmetrics.getFont("Academico").face.charToGlyph
    missing = sorted({char for char in text if not char.isspace() and not glyphs.get(ord(char))})
    if missing:
        raise ValueError(f"A fonte de exportação não contém os glifos: {missing}")
    style = ParagraphStyle("Academico", fontName="Academico", fontSize=size, leading=size*1.27,
                           spaceAfter=8, textColor=colors.HexColor("#" + color))
    return Paragraph(escape(text), style)


def report():
    source = ROOT / "relatorio/RELATORIO.md"
    text = source.read_text(encoding="utf-8")
    sensitivity = ROOT / "ANALISE_DE_SENSIBILIDADE.md"
    if sensitivity.exists():
        appendix = sensitivity.read_text(encoding="utf-8").replace("# Análise de sensibilidade", "## Análise de sensibilidade")
        text = text.replace("## 13. Discussão", appendix + "\n\n## 13. Discussão")
    document = Document()
    story = []
    for block in re.split(r"\n\s*\n", text.strip()):
        if block.startswith("#"):
            marker, words = block.split(" ", 1)
            document.add_heading(words, level=min(len(marker)-1, 3))
            part = paragraph(words, 19 if marker == "#" else 14, GREEN)
            part.style.keepWithNext = True
            story.append(part)
        elif block.startswith("|"):
            rows = [[s.strip() for s in line.strip("|").split("|")] for line in block.splitlines()
                    if not re.fullmatch(r"[| :\-]+", line)]
            grid = document.add_table(rows=0, cols=len(rows[0]))
            grid.style = "Light Shading Accent 1"
            for row in rows:
                for cell, value in zip(grid.add_row().cells, row):
                    cell.text = value
            table = Table([[paragraph(v, 9) for v in row] for row in rows],
                          colWidths=[470 / len(rows[0])] * len(rows[0]), repeatRows=1)
            table.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#deebe4")),
                                       ("VALIGN", (0,0), (-1,-1), "TOP"),
                                       ("LINEBELOW", (0,0), (-1,-1), .3, colors.HexColor("#a5bdad"))]))
            story.append(table)
        elif block.startswith("!["):
            path = source.parent / re.search(r"\(([^)]+)\)", block).group(1)
            document.add_picture(str(path), width=Inches(5.8))
            image = Image(str(path))
            image.drawHeight = image.imageHeight * 450 / image.imageWidth
            image.drawWidth = 450
            story.append(image)
        else:
            for line in block.splitlines():
                line = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1 (\2)", line).replace("**", "")
                document.add_paragraph(line)
                story.append(paragraph(line))
    document.save(source.with_suffix(".docx"))
    SimpleDocTemplate(str(source.with_suffix(".pdf")), pagesize=A4, leftMargin=60, rightMargin=60,
                      topMargin=45, bottomMargin=45, title="PO-RuFaS — Relatório acadêmico").build(story)


def slides():
    destination = ROOT / "apresentacao/PO-RuFaS-V2"
    source = destination.with_suffix(".md").read_text(encoding="utf-8").strip()
    deck = Presentation()
    deck.slide_width, deck.slide_height = SI(13.333333), SI(7.5)
    pdf = Canvas(str(destination.with_suffix(".pdf")), pagesize=(960, 540))
    for number, section in enumerate(source.split("\n\n"), start=1):
        title, lead, *points = section.splitlines()
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string("F2F6F1")
        pdf.setFillColor(colors.HexColor("#f2f6f1"))
        pdf.rect(0, 0, 960, 540, fill=1, stroke=0)

        def text(content, y, size, color):
            box = slide.shapes.add_textbox(Pt(55), Pt(y), Pt(850), Pt(74))
            frame = box.text_frame
            frame.word_wrap = True
            frame.margin_left = frame.margin_top = 0
            run = frame.paragraphs[0].add_run()
            run.text = content
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.font.color.rgb = RGBColor.from_string(color)
            part = paragraph(content, size-1, color)
            _, height = part.wrap(850, 74)
            assert height < 72, (title, content)
            part.drawOn(pdf, 55, 540-y-height)

        text("PO-RuFaS  /  " + ("DEFESA" if number <= 4 else "ARGUIÇÃO"), 37, 15, AMBER)
        text(title.removeprefix("# "), 80, 39, GREEN)
        text(lead, 157, 25, GREEN)
        for index, point in enumerate(points):
            text("•  " + point.removeprefix("- "), 228 + index*77, 21, TEXT)
        text(f"{number:02d}  ·  HiGHS em modo observador", 493, 12, AMBER)
        pdf.showPage()
    deck.save(destination.with_suffix(".pptx"))
    pdf.save()


if __name__ == "__main__":
    pdfmetrics.registerFont(TTFont("Academico", font_manager.findfont("DejaVu Sans")))
    report()
    slides()
