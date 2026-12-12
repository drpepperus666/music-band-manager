"""Общие части скриптов сборки отчётов ПР13, ПР14 и ПР15.

Проект Bandly: система организации музыкальных групп. Отчёты
собираются по профилю РТУ МИРЭА, рисунки лежат в docs/figures.
"""

import json
import zipfile
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from gost_report import MIREA_PROFILE, Report, TitleConfig

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "docs" / "figures"
DOCS_DIR = ROOT / "docs"

STUDENT = "Шаломеенко А.А."


def make_report(number, topic):
    """Создаёт отчёт с титульным листом по шаблону курса."""
    return Report(
        TitleConfig(
            work_type="Практическая работа",
            work_number=f"№ {number}",
            topic=topic,
            discipline=(
                "«Технологии разработки приложений на базе фреймворков»"
            ),
            student_name=STUDENT,
            student_group="ЭФБО-04-24",
            teacher_name="Ящун Т.В.",
            teacher_position="доц.",
            teacher_label="Принял",
            year="2026",
        ),
        profile=MIREA_PROFILE,
    )


def figure(report, name, caption):
    """Вставляет обязательный файл рисунка; отсутствие останавливает сборку."""
    path = FIG_DIR / name
    if not path.is_file():
        raise FileNotFoundError(f"Не найден файл рисунка: {path}")
    width = 14 if name.endswith(".png") else 13
    return report.figure(name, caption, width_cm=width)


def content(report, number, entries):
    """Статическое содержание с номерами страниц из toc_pages_pr<N>.json."""
    pages_file = Path(__file__).resolve().parent / f"toc_pages_pr{number}.json"
    pages = json.loads(pages_file.read_text()) if pages_file.exists() else {}
    report.toc_static(
        [
            (level, title, pages.get(title.lower(), 1))
            for level, title in entries
        ]
    )


def finalize(report, number, core_title):
    """Сохраняет отчёт и правит свойства документа."""
    for paragraph in report.doc.paragraphs:
        if (
            paragraph.style.name == "Heading 1"
            and paragraph.text.strip() == "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ"
        ):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            break
    for table in report.doc.tables:
        row_properties = table.rows[0]._tr.get_or_add_trPr()
        header = OxmlElement("w:tblHeader")
        header.set(qn("w:val"), "true")
        row_properties.append(header)
    out = report.save(str(DOCS_DIR / f"report_pr{number}.docx"))
    with zipfile.ZipFile(str(out)) as archive:
        infos = archive.infolist()
        blobs = {info.filename: archive.read(info.filename) for info in infos}
    core = blobs["docProps/core.xml"].decode("utf-8")
    core = core.replace("<dc:title/>", f"<dc:title>{core_title}</dc:title>", 1)
    core = core.replace(
        "<dc:creator></dc:creator>",
        f"<dc:creator>{STUDENT}</dc:creator>",
        1,
    )
    blobs["docProps/core.xml"] = core.encode("utf-8")
    with zipfile.ZipFile(str(out), "w") as archive:
        for info in infos:
            archive.writestr(info, blobs[info.filename])
    print(f"Wrote {out}")
    return out
