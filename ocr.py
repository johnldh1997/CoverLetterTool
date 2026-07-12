"""OCR extraction and best-effort field guessing from a job-posting screenshot."""

import os
import re
import sys

import pytesseract
from PIL import Image

# --- Tesseract binary discovery ---
_DEFAULT_WINDOWS_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def _bundled_tesseract_dir():
    """When frozen by PyInstaller (--onefile), Tesseract is bundled alongside
    the app under a "tesseract" folder in the extracted temp dir."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, "tesseract")
    return None


def _ensure_tesseract_configured():
    bundled_dir = _bundled_tesseract_dir()
    if bundled_dir and os.path.exists(os.path.join(bundled_dir, "tesseract.exe")):
        pytesseract.pytesseract.tesseract_cmd = os.path.join(bundled_dir, "tesseract.exe")
        os.environ["TESSDATA_PREFIX"] = os.path.join(bundled_dir, "tessdata")
    elif os.name == "nt" and os.path.exists(_DEFAULT_WINDOWS_PATH):
        pytesseract.pytesseract.tesseract_cmd = _DEFAULT_WINDOWS_PATH


class TesseractNotFoundError(RuntimeError):
    pass


# --- Screenshot text extraction ---
def extract_text_from_image(image: Image.Image) -> str:
    _ensure_tesseract_configured()
    try:
        return pytesseract.image_to_string(image)
    except pytesseract.TesseractNotFoundError as exc:
        raise TesseractNotFoundError(
            "Tesseract OCR is not installed or not found. Install it from "
            "https://github.com/UB-Mannheim/tesseract/wiki and try again."
        ) from exc


def extract_text(image_path: str) -> str:
    return extract_text_from_image(Image.open(image_path))


# --- Best-effort field guessing from OCR text ---
_JOB_TITLE_KEYWORDS = [
    "engineer", "manager", "developer", "analyst", "specialist", "director",
    "coordinator", "intern", "designer", "consultant", "administrator",
    "associate", "lead", "architect", "scientist", "technician", "representative",
]

_COMPANY_SUFFIXES = [
    "inc", "inc.", "llc", "corp", "corp.", "corporation", "company", "co.",
    "ltd", "ltd.", "group", "technologies", "labs",
]

_ADDRESS_PATTERN = re.compile(
    r"\d{5}(-\d{4})?|"
    r"\b(street|st\.|avenue|ave\.|road|rd\.|suite|ste\.|blvd|boulevard|drive|dr\.)\b",
    re.IGNORECASE,
)


def guess_fields(raw_text: str) -> dict:
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    guess = {"job_title": "", "company": "", "address": ""}

    for line in lines:
        if not guess["address"] and _ADDRESS_PATTERN.search(line):
            guess["address"] = line
            break

    for line in lines:
        low = line.lower()
        if not guess["job_title"] and any(k in low for k in _JOB_TITLE_KEYWORDS):
            guess["job_title"] = line
            break

    for line in lines:
        low = line.lower()
        if not guess["company"] and any(s in low.split() or s in low for s in _COMPANY_SUFFIXES):
            guess["company"] = line
            break

    if not guess["job_title"] and lines:
        guess["job_title"] = lines[0]
    if not guess["company"] and len(lines) > 1:
        guess["company"] = lines[1]

    return guess
