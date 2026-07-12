"""Renders a filled .docx cover letter to PDF (no MS Word / LibreOffice needed)."""

from xml.sax.saxutils import escape

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table, _Cell
from docx.text.paragraph import Paragraph
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph as RLParagraph
from reportlab.platypus import SimpleDocTemplate, Spacer

_ALIGNMENT_MAP = {
    WD_ALIGN_PARAGRAPH.LEFT: TA_LEFT,
    WD_ALIGN_PARAGRAPH.CENTER: TA_CENTER,
    WD_ALIGN_PARAGRAPH.RIGHT: TA_RIGHT,
    WD_ALIGN_PARAGRAPH.JUSTIFY: TA_JUSTIFY,
}

_DEFAULT_FONT_SIZE = 11


# --- Walk the docx body in document order (paragraphs + tables interleaved) ---
def _iter_block_items(document: Document):
    body = document.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, document)
        elif child.tag == qn("w:tbl"):
            yield Table(child, document)


def _paragraph_markup(paragraph: Paragraph) -> str:
    parts = []
    for run in paragraph.runs:
        text = escape(run.text)
        if not text:
            continue
        if run.bold:
            text = f"<b>{text}</b>"
        if run.italic:
            text = f"<i>{text}</i>"
        if run.underline:
            text = f"<u>{text}</u>"
        parts.append(text)
    return "".join(parts)


def _paragraph_font_size(paragraph: Paragraph) -> float:
    for run in paragraph.runs:
        if run.font.size is not None:
            return run.font.size.pt
    return _DEFAULT_FONT_SIZE


def _table_row_texts(table: Table):
    # Walk the raw XML tree instead of python-docx's row.cells, which raises
    # "list index out of range" on tables with irregular merged-cell grids
    # (a known python-docx limitation - common in letterhead-style tables).
    for tr in table._tbl.tr_lst:
        yield [_Cell(tc, table).text.strip() for tc in tr.tc_lst]


def _docx_to_story(document: Document) -> list:
    story = []
    for block in _iter_block_items(document):
        if isinstance(block, Paragraph):
            markup = _paragraph_markup(block)
            if not markup:
                story.append(Spacer(1, _DEFAULT_FONT_SIZE))
                continue
            style = ParagraphStyle(
                name="Body",
                fontName="Helvetica",
                fontSize=_paragraph_font_size(block),
                leading=_paragraph_font_size(block) * 1.3,
                alignment=_ALIGNMENT_MAP.get(block.alignment, TA_LEFT),
                spaceAfter=6,
            )
            story.append(RLParagraph(markup, style))
        else:  # Table
            for cell_texts in _table_row_texts(block):
                line = "    ".join(t for t in cell_texts if t)
                if line:
                    style = ParagraphStyle(
                        name="TableRow",
                        fontName="Helvetica",
                        fontSize=_DEFAULT_FONT_SIZE,
                        spaceAfter=4,
                    )
                    story.append(RLParagraph(escape(line), style))
    return story


_DEFAULT_MARGIN_PT = 72  # 1 inch, used if the template has no usable section margins


def _page_margins(document: Document):
    try:
        section = document.sections[0]
        margins = (
            section.left_margin.pt,
            section.right_margin.pt,
            section.top_margin.pt,
            section.bottom_margin.pt,
        )
        if any(m is None for m in margins):
            raise ValueError("section margin missing")
        return margins
    except (IndexError, AttributeError, ValueError):
        return (_DEFAULT_MARGIN_PT,) * 4


# --- Public entry point ---
def docx_to_pdf(docx_path: str, pdf_path: str) -> None:
    document = Document(docx_path)
    left, right, top, bottom = _page_margins(document)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        leftMargin=left,
        rightMargin=right,
        topMargin=top,
        bottomMargin=bottom,
    )
    doc.build(_docx_to_story(document))
