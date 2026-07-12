# Cover Letter Tool

Turn a job posting screenshot into a personalized, dated cover letter PDF —
no typing the company name, job title, or address by hand.

![Cover Letter Tool screenshot](screenshot.png)

## Download & run (no coding required)

1. Go to the **[Releases page](../../releases/latest)** and download
   `CoverLetterTool.exe`.
2. Double-click it. That's it — no Python, no installers, nothing else to
   set up.

> **Windows shows a blue "Windows protected your PC" screen.** This happens
> for any new app that isn't from a large registered publisher — it doesn't
> mean anything is wrong. Click **More info**, then **Run anyway**.
>
> **Your antivirus flags it or a browser warns about the download.** This is
> a common false positive for this type of Windows app and not specific to
> this one — the full source code is in this repository if you want to
> check it yourself, or scan the file with [VirusTotal](https://www.virustotal.com/).

## How to use it

1. **Browse** to your cover letter template (a `.docx` Word file — see
   below for how to set one up).
2. Get your job posting screenshot into the app:
   - **Paste** — take a screenshot (`Win+Shift+S` on Windows), then click
     **Paste (Ctrl+V)** in the app, or
   - **Browse...** — pick a saved screenshot file instead.
3. Click **Run OCR**. It reads the screenshot and tries to guess the job
   title, company, and address for you. Check the box above the fields and
   fix anything it got wrong — it's a best-effort guess, not magic. The date
   field is already filled in with today's date.
4. Click **Generate PDF**, choose where to save it, and you're done.

## Setting up your cover letter template

Open your cover letter in Word and, anywhere you want information filled
in automatically, type one of these exactly as shown:

- `[COMPANY]`
- `[JOB TITLE]`
- `[ADDRESS]`
- `[DATE]`

For example:

> Dear Hiring Manager,
>
> I am writing to apply for the **[JOB TITLE]** position at **[COMPANY]**.

Save it as a `.docx` file — that's your reusable template. Use it for every
application; only the screenshot changes each time.

Don't have one yet? Download
[sample_template.docx](sample_template.docx) from this repository and
edit it to fit — it already has the placeholders in place.

## Troubleshooting

- **"Tesseract OCR not found"** — this shouldn't happen with the downloaded
  `.exe` (it's built in). It can happen if you're running the tool from the
  Python source code directly instead — see the developer section below.
- **OCR got the company/title/address wrong** — screenshots vary a lot
  between job sites, so this is expected sometimes. Just type the correct
  value into the field yourself before clicking Generate PDF.
- **"list index out of range" or another crash generating the PDF** — this
  usually means something about the template's formatting tripped up the
  tool. Please open an issue on this repository describing what happened —
  the app also writes error details to
  `%TEMP%\CoverLetterTool_error.log`, which is helpful to include.

---

## For developers

### Running from source

1. Install [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
   (a separate program, not a Python package) to its default location
   (`C:\Program Files\Tesseract-OCR`).
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run it:
   ```
   python main.py
   ```

### Rebuilding the standalone .exe

Requires Tesseract installed as above, plus PyInstaller
(`pip install pyinstaller`):

```
python build_exe.py
```

This bundles `tesseract.exe`, its DLLs, and the English trained-data file
into `dist\CoverLetterTool.exe`, so anyone running the exe needs nothing
else installed.

## License

[MIT](LICENSE) — free to use, modify, and share.
