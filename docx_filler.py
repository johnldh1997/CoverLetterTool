"""Fills [PLACEHOLDER] tokens in a .docx cover letter template."""

from docx import Document
from docx.table import Table, _Cell


# --- Placeholder replacement ---
def _replace_in_paragraph(paragraph, replacements: dict) -> None:
    full_text = "".join(run.text for run in paragraph.runs)
    if not full_text or not any(token in full_text for token in replacements):
        return

    new_text = full_text
    for token, value in replacements.items():
        new_text = new_text.replace(token, value)

    if new_text == full_text:
        return

    # Put the merged text in the first run (keeps its formatting) and blank the rest.
    paragraph.runs[0].text = new_text
    for run in paragraph.runs[1:]:
        run.text = ""


def _iter_table_cells(table: Table):
    # Walk the raw XML tree instead of python-docx's row.cells, which raises
    # "list index out of range" on tables with irregular merged-cell grids
    # (a known python-docx limitation - common in letterhead-style tables).
    for tr in table._tbl.tr_lst:
        for tc in tr.tc_lst:
            yield _Cell(tc, table)


def _iter_all_paragraphs(document: Document):
    for paragraph in document.paragraphs:
        yield paragraph
    for table in document.tables:
        for cell in _iter_table_cells(table):
            for paragraph in cell.paragraphs:
                yield paragraph


def fill_template(template_path: str, output_path: str, replacements: dict) -> None:
    """replacements maps placeholder tokens (e.g. "[COMPANY]") to their values."""
    document = Document(template_path)
    for paragraph in _iter_all_paragraphs(document):
        _replace_in_paragraph(paragraph, replacements)
    document.save(output_path)
