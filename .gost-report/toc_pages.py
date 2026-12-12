"""Считает номера страниц заголовков собранного отчёта для toc_static.

Использование: python toc_pages.py ../docs/report_pr13.docx
Результат пишется в toc_pages_pr<N>.json рядом со скриптом.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document


def squeeze(text):
    return re.sub(r"\s+", "", text)

def has_contents_heading(page):
    return any(
        squeeze(line).upper() == "СОДЕРЖАНИЕ"
        for line in page.splitlines()
    )


def main(docx_path):
    docx_path = Path(docx_path).resolve()
    document = Document(str(docx_path))
    headings = [
        (paragraph.style.name, paragraph.text.strip())
        for paragraph in document.paragraphs
        if paragraph.style.name in ("Heading 1", "Heading 2")
        and paragraph.text.strip().upper() != "СОДЕРЖАНИЕ"
        and paragraph.text.strip()
    ]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(docx_path)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        pdf = Path(tmp) / f"{docx_path.stem}.pdf"
        text = subprocess.run(
            ["pdftotext", "-layout", str(pdf), "-"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        pages = text.split("\f")

    start = 0
    for index, page in enumerate(pages):
        if has_contents_heading(page):
            start = index + 1
    result = {}
    for style, title in headings:
        needle = squeeze(title)
        for index in range(start, len(pages)):
            if needle in squeeze(pages[index]):
                result[title.lower()] = index + 1
                break
        else:
            print(f"НЕ НАЙДЕН заголовок: {title}")
    number = re.search(r"report_pr(\d+)", docx_path.stem).group(1)
    target = Path(__file__).resolve().parent / f"toc_pages_pr{number}.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    print(f"{docx_path.name}: страниц {len([p for p in pages if p.strip()])}, заголовков {len(headings)}")
    for style, title in headings:
        print(f"  {result.get(title.lower(), '?'):>3}  {title}")


if __name__ == "__main__":
    main(sys.argv[1])
