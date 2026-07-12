"""Builds a single self-contained CoverLetterTool.exe with PyInstaller,
bundling the Tesseract OCR engine so the recipient needs no separate install.

Run from a machine with Tesseract installed at the default location:
    python build_exe.py
Output: dist\\CoverLetterTool.exe
"""

import glob
import os
import sys

import PyInstaller.__main__

TESSERACT_DIR = r"C:\Program Files\Tesseract-OCR"


def main():
    tesseract_exe = os.path.join(TESSERACT_DIR, "tesseract.exe")
    traineddata = os.path.join(TESSERACT_DIR, "tessdata", "eng.traineddata")

    if not os.path.exists(tesseract_exe) or not os.path.exists(traineddata):
        sys.exit(
            f"Tesseract OCR not found at {TESSERACT_DIR}. Install it from "
            "https://github.com/UB-Mannheim/tesseract/wiki (default location) "
            "before building the exe."
        )

    args = [
        "main.py",
        "--onefile",
        "--windowed",
        "--name", "CoverLetterTool",
        "--noconfirm",
        "--add-binary", f"{tesseract_exe};tesseract",
        "--add-data", f"{traineddata};tesseract/tessdata",
    ]

    # Bundle every DLL tesseract.exe depends on at runtime.
    for dll in glob.glob(os.path.join(TESSERACT_DIR, "*.dll")):
        args += ["--add-binary", f"{dll};tesseract"]

    PyInstaller.__main__.run(args)


if __name__ == "__main__":
    main()
