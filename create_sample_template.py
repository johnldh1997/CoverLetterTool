"""One-off script that generates sample_template.docx — an example cover
letter template with placeholders. Edit the generated .docx directly (in
Word) afterwards, or rerun this script after editing this file."""

from docx import Document
from docx.shared import Pt

document = Document()

date_paragraph = document.add_paragraph("[DATE]")

document.add_paragraph()
document.add_paragraph("[COMPANY]")
document.add_paragraph("[ADDRESS]")

document.add_paragraph()
document.add_paragraph("Dear Hiring Manager,")

body = document.add_paragraph(
    "I am writing to express my interest in the [JOB TITLE] position at "
    "[COMPANY]. With my background and skills, I am confident I would be "
    "a strong addition to your team."
)

document.add_paragraph(
    "I would welcome the opportunity to discuss how my experience aligns "
    "with the needs of [COMPANY]. Thank you for your time and consideration."
)

document.add_paragraph()
document.add_paragraph("Sincerely,")
document.add_paragraph("Your Name")

for paragraph in document.paragraphs:
    for run in paragraph.runs:
        run.font.size = Pt(11)
        run.font.name = "Calibri"

document.save("sample_template.docx")
print("Created sample_template.docx")
