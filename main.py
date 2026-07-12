"""Cover Letter Tool: fill a .docx cover letter template from a job-posting
screenshot (via OCR) and export the result as a PDF."""

import datetime
import os
import tempfile
import traceback
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from PIL import ImageGrab

import docx_filler
import ocr
import pdf_export

_ERROR_LOG_PATH = os.path.join(tempfile.gettempdir(), "CoverLetterTool_error.log")


def _log_error(context: str) -> None:
    with open(_ERROR_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n--- {context} ---\n")
        f.write(traceback.format_exc())


class CoverLetterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cover Letter Tool")
        self.geometry("640x680")
        self.resizable(False, False)

        self.template_path = tk.StringVar()
        self.screenshot_path = tk.StringVar()
        self.job_title = tk.StringVar()
        self.company = tk.StringVar()
        self.address = tk.StringVar()
        self.date = tk.StringVar(value=datetime.date.today().strftime("%B %d, %Y"))
        self._clipboard_image = None

        self._build_ui()

    # --- UI layout ---
    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        template_frame = ttk.LabelFrame(self, text="1. Cover Letter Template (.docx)")
        template_frame.pack(fill="x", **pad)
        ttk.Entry(template_frame, textvariable=self.template_path, width=60).pack(
            side="left", padx=(8, 4), pady=8
        )
        ttk.Button(template_frame, text="Browse...", command=self._browse_template).pack(
            side="left", padx=4, pady=8
        )

        screenshot_frame = ttk.LabelFrame(self, text="2. Job Posting Screenshot")
        screenshot_frame.pack(fill="x", **pad)
        ttk.Entry(screenshot_frame, textvariable=self.screenshot_path, width=48).pack(
            side="left", padx=(8, 4), pady=8
        )
        ttk.Button(screenshot_frame, text="Browse...", command=self._browse_screenshot).pack(
            side="left", padx=4, pady=8
        )
        ttk.Button(screenshot_frame, text="Paste (Ctrl+V)", command=self._paste_screenshot).pack(
            side="left", padx=4, pady=8
        )
        ttk.Button(screenshot_frame, text="Run OCR", command=self._run_ocr).pack(
            side="left", padx=4, pady=8
        )
        self.bind("<Control-v>", self._on_ctrl_v)

        ocr_frame = ttk.LabelFrame(self, text="OCR Result (copy any missed details into the fields below)")
        ocr_frame.pack(fill="both", expand=True, **pad)
        self.ocr_text = scrolledtext.ScrolledText(ocr_frame, height=10, wrap="word")
        self.ocr_text.pack(fill="both", expand=True, padx=8, pady=8)

        fields_frame = ttk.LabelFrame(self, text="3. Review / Edit Details")
        fields_frame.pack(fill="x", **pad)
        self._labeled_entry(fields_frame, "Job Title:", self.job_title)
        self._labeled_entry(fields_frame, "Company:", self.company)
        self._labeled_entry(fields_frame, "Company Address:", self.address)
        self._labeled_entry(fields_frame, "Date:", self.date)

        ttk.Button(self, text="Generate PDF", command=self._generate_pdf).pack(pady=12)

        self.status_label = ttk.Label(self, text="", foreground="green")
        self.status_label.pack()

    def _labeled_entry(self, parent, label, variable):
        row = ttk.Frame(parent)
        row.pack(fill="x", padx=8, pady=4)
        ttk.Label(row, text=label, width=16).pack(side="left")
        ttk.Entry(row, textvariable=variable, width=55).pack(side="left", fill="x", expand=True)

    # --- File pickers ---
    def _browse_template(self):
        path = filedialog.askopenfilename(
            title="Select cover letter template",
            filetypes=[("Word Document", "*.docx")],
        )
        if path:
            self.template_path.set(path)

    def _browse_screenshot(self):
        path = filedialog.askopenfilename(
            title="Select job posting screenshot",
            filetypes=[("Image", "*.png *.jpg *.jpeg *.bmp *.webp")],
        )
        if path:
            self._clipboard_image = None
            self.screenshot_path.set(path)

    # --- Clipboard paste ---
    def _on_ctrl_v(self, event):
        focused = self.focus_get()
        if isinstance(focused, (ttk.Entry, tk.Text)):
            return  # let the focused field's own paste behavior handle it
        self._paste_screenshot()

    def _paste_screenshot(self):
        grabbed = ImageGrab.grabclipboard()
        if grabbed is None:
            messagebox.showwarning(
                "Clipboard empty",
                "No image found on the clipboard. Copy a screenshot first "
                "(e.g. Win+Shift+S), then click Paste.",
            )
            return
        if isinstance(grabbed, list):
            if not grabbed:
                messagebox.showwarning("Clipboard empty", "No image found on the clipboard.")
                return
            self._clipboard_image = None
            self.screenshot_path.set(grabbed[0])
            return
        self._clipboard_image = grabbed
        self.screenshot_path.set(f"(pasted image, {grabbed.width}x{grabbed.height}px)")

    # --- OCR ---
    def _run_ocr(self):
        if self._clipboard_image is None and not self.screenshot_path.get():
            messagebox.showwarning("No screenshot", "Please select or paste a screenshot first.")
            return
        try:
            if self._clipboard_image is not None:
                raw_text = ocr.extract_text_from_image(self._clipboard_image)
            else:
                raw_text = ocr.extract_text(self.screenshot_path.get())
        except ocr.TesseractNotFoundError as exc:
            messagebox.showerror("Tesseract OCR not found", str(exc))
            return
        except Exception as exc:  # noqa: BLE001 - surface any OCR failure to the user
            _log_error("OCR failed")
            messagebox.showerror(
                "OCR failed", f"{exc}\n\nDetails logged to {_ERROR_LOG_PATH}"
            )
            return

        self.ocr_text.delete("1.0", tk.END)
        self.ocr_text.insert(tk.END, raw_text)

        guesses = ocr.guess_fields(raw_text)
        self.job_title.set(guesses["job_title"])
        self.company.set(guesses["company"])
        self.address.set(guesses["address"])

        self.status_label.config(
            text="OCR complete — please review the guessed fields above before generating the PDF.",
            foreground="#a06000",
        )

    # --- PDF generation ---
    def _generate_pdf(self):
        template_path = self.template_path.get()
        if not template_path:
            messagebox.showwarning("No template", "Please select a cover letter template (.docx).")
            return
        if not (self.job_title.get() and self.company.get()):
            messagebox.showwarning("Missing details", "Please fill in at least Job Title and Company.")
            return

        replacements = {
            "[COMPANY]": self.company.get(),
            "[JOB TITLE]": self.job_title.get(),
            "[ADDRESS]": self.address.get(),
            "[DATE]": self.date.get(),
        }

        default_name = f"Cover Letter - {self.company.get()}.pdf"
        save_path = filedialog.asksaveasfilename(
            title="Save PDF as",
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF", "*.pdf")],
        )
        if not save_path:
            return

        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                filled_docx = os.path.join(tmp_dir, "filled.docx")
                docx_filler.fill_template(template_path, filled_docx, replacements)
                pdf_export.docx_to_pdf(filled_docx, save_path)
        except Exception as exc:  # noqa: BLE001 - surface any generation failure to the user
            _log_error("PDF generation failed")
            messagebox.showerror(
                "Failed to generate PDF", f"{exc}\n\nDetails logged to {_ERROR_LOG_PATH}"
            )
            return

        self.status_label.config(text=f"Saved: {save_path}", foreground="green")
        if messagebox.askyesno("Done", "PDF generated successfully. Open it now?"):
            os.startfile(save_path)


if __name__ == "__main__":
    app = CoverLetterApp()
    app.mainloop()
