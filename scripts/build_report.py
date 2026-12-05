"""Build the technical report from the reviewed Markdown source."""
from html import escape
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs' / 'relatorio' / 'relatorio_tecnico.md'
TARGET = ROOT / 'docs' / 'relatorio' / 'relatorio_tecnico.pdf'
font_directory = Path('C:/Windows/Fonts')
if font_directory.exists():
    regular_font = font_directory / 'arial.ttf'
    bold_font = font_directory / 'arialbd.ttf'
else:
    font_directory = Path('/usr/share/fonts/truetype/dejavu')
    regular_font = font_directory / 'DejaVuSans.ttf'
    bold_font = font_directory / 'DejaVuSans-Bold.ttf'
pdfmetrics.registerFont(TTFont('Arial', str(regular_font)))
pdfmetrics.registerFont(TTFont('Arial-Bold', str(bold_font)))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='ReportTitle', fontName='Arial-Bold', fontSize=17, leading=22,
                          spaceAfter=18, textColor=colors.HexColor('#183153'), alignment=TA_CENTER))
styles.add(ParagraphStyle(name='ReportHeading', fontName='Arial-Bold', fontSize=11.5, leading=15,
                          spaceBefore=11, spaceAfter=6, textColor=colors.HexColor('#183153'), keepWithNext=True))
styles.add(ParagraphStyle(name='ReportBody', fontName='Arial', fontSize=9, leading=12.5,
                          spaceAfter=5, splitLongWords=True))
styles.add(ParagraphStyle(name='ReportList', parent=styles['ReportBody'], leftIndent=16,
                          firstLineIndent=-10, spaceAfter=4))

def inline(value):
    value = escape(value)
    value = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', value)
    value = re.sub(r'`([^`]+)`', r'<font color="#275d92">\1</font>', value)
    return value.replace('  ', ' ')

def footer(canvas, doc):
    canvas.setFont('Arial', 8)
    canvas.setFillColor(colors.HexColor('#526173'))
    canvas.drawString(44, 27, 'Projeto Final - Manuten\u00e7\u00e3o de Software | 03/12/2026')
    canvas.drawRightString(A4[0]-44, 27, str(doc.page))

def pipeline_diagram():
    drawing = Drawing(500, 76)
    labels = [('Push', 'ou PR'), ('Pylint', 'pre-commit'), ('pytest', 'cobertura'),
              ('Sonar', 'Gate'), ('CI', 'aprovada?'), ('Runner', 'Linux'), ('API', 'health')]
    for index, (top, bottom) in enumerate(labels):
        x = index * 71
        drawing.add(Rect(x, 20, 65, 44, rx=4, ry=4,
                         fillColor=colors.HexColor('#e9f0fa' if index < 5 else '#e4f4e9'),
                         strokeColor=colors.HexColor('#51729d' if index < 5 else '#4d8b66')))
        drawing.add(String(x + 32.5, 46, top, textAnchor='middle', fontName='Arial-Bold', fontSize=8))
        drawing.add(String(x + 32.5, 32, bottom, textAnchor='middle', fontName='Arial', fontSize=7))
        if index < 6:
            drawing.add(Line(x + 65, 42, x + 71, 42, strokeColor=colors.HexColor('#526173')))
    return drawing

text = SOURCE.read_text(encoding='utf-8')
story = []
for block in text.strip().split('\n\n'):
    line = block.strip()
    if line.startswith('# '):
        story.append(Paragraph(inline(line[2:]), styles['ReportTitle']))
    elif line.startswith('## '):
        if line.startswith('## 7.'):
            story.append(PageBreak())
        story.append(Paragraph(inline(line[3:]), styles['ReportHeading']))
    elif line.startswith('- '):
        for item in line.splitlines():
            story.append(Paragraph('\u2022 ' + inline(item[2:]), styles['ReportList']))
    else:
        story.append(Paragraph(inline(line.replace('\n', ' ')), styles['ReportBody']))
        if line.startswith('Fluxo:'):
            story.append(pipeline_diagram())

doc = SimpleDocTemplate(str(TARGET), pagesize=A4, rightMargin=44, leftMargin=44,
                        topMargin=43, bottomMargin=44)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(TARGET)
