"""Рендерит текстовые логи docs/logs в рисунки терминала docs/figures.

Лог записан так: строка "$ команда", затем вывод. Фрагменты длинных
логов помечаются строкой с многоточием. Формат спецификации:
имя рисунка -> (заголовок окна, [(файл, первых_строк, последних_строк)], кегль).
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "docs" / "logs"
FIGURES = ROOT / "docs" / "figures"

MENLO = "/System/Library/Fonts/Menlo.ttc"
WIDTH = 1300
PAD = 20
BAR = 44
BG = (26, 27, 30)
FG = (230, 230, 230)
GREEN = (140, 230, 140)
RED = (246, 147, 147)
PROMPT = (120, 190, 255)
DIM = (150, 150, 150)
BAR_BG = (48, 48, 52)
BAR_FG = (200, 200, 200)
MAX_HEIGHT = 1800

GREEN_MARKS = (
    " PASSED", " passed", "passed in", "tests collected", "collected",
    "No changes detected", "no issues", "OK (", "all issues", "exit 0",
)
RED_MARKS = (" FAILED", " failed", "Error", "assert ", "E   ", "FAIL")


def classify(line):
    if line.startswith("$ "):
        return PROMPT
    if line.strip() in ("OK", "0"):
        return GREEN
    if any(mark in line for mark in RED_MARKS):
        return RED
    if any(mark in line for mark in GREEN_MARKS):
        return GREEN
    if line.startswith(("==", "--", "···")) or line.strip() == "…":
        return DIM
    return FG


def wrap(draw, line, max_width, indent="    "):
    if draw.textlength(line, font=FONT) <= max_width:
        return [line]
    result, current, prefix = [], "", ""
    for char in line:
        piece = prefix + current + char
        if current and draw.textlength(piece, font=FONT) > max_width:
            result.append(prefix + current)
            current, prefix = "", indent
        current += char
    result.append(prefix + current)
    return result


def slice_lines(path, head, tail):
    lines = path.read_text().splitlines()
    if head <= 0 or len(lines) <= head + tail:
        return lines
    return lines[:head] + ["…"] + (lines[-tail:] if tail else [])


def render(name, title, sources, font_size=20):
    global FONT
    FONT = ImageFont.truetype(MENLO, font_size)
    bar_font = ImageFont.truetype(MENLO, 16)
    line_height = round(font_size * 1.3)
    lines = []
    for file_name, head, tail in sources:
        lines.extend(slice_lines(LOGS / file_name, head, tail))
        lines.append("")
    while lines and lines[-1] == "":
        lines.pop()
    measure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    wrapped, colors = [], []
    for line in lines:
        pieces = wrap(measure, line, WIDTH - 2 * PAD)
        wrapped.extend(pieces)
        colors.extend([classify(line)] * len(pieces))
    height = BAR + PAD + len(wrapped) * line_height + PAD
    if height > MAX_HEIGHT:
        print(f"ПРЕДУПРЕЖДЕНИЕ: {name} выше {MAX_HEIGHT}px: {height}")
    image = Image.new("RGB", (WIDTH, height), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, WIDTH, BAR), fill=BAR_BG)
    for x, color in ((22, (255, 95, 87)), (50, (254, 188, 46)), (78, (40, 200, 64))):
        draw.ellipse((x, 14, x + 16, 30), fill=color)
    title_width = draw.textlength(title, font=bar_font)
    draw.text(((WIDTH - title_width) / 2, 13), title, font=bar_font, fill=BAR_FG)
    y = BAR + PAD
    for line, color in zip(wrapped, colors):
        draw.text((PAD, y), line, font=FONT, fill=color)
        y += line_height
    image.save(FIGURES / f"{name}.png")
    print(f"{name}.png {image.size[0]}x{image.size[1]}, строк: {len(wrapped)}")


SPECS = {
    "pr15_pytest_ini": ("Версии окружения и pytest.ini", [("pr15/pytest_ini.txt", 0, 0)]),
    "pr15_tree": ("Структура файлов с тестами", [("pr15/tree.txt", 0, 0)]),
    "pr15_collect": ("Сборка тестов pytest", [("pr15/collect.txt", 34, 4)]),
    "pr15_full_run": ("Полный запуск набора тестов", [("pr15/full.txt", 0, 0)]),
    "pr15_apps_run": ("Тесты отдельных приложений", [("pr15/apps_run.txt", 0, 0)]),
    "pr15_module_run": ("Модуль и отдельный тест", [("pr15/module_run.txt", 0, 0)]),
    "pr15_filter_k": ("Выборочный запуск по имени", [("pr15/filter_k.txt", 0, 0)]),
    "pr15_debug_fail": ("Неудачный тест и повторный запуск", [("pr15/debug_fail.txt", 0, 0)]),
    "pr15_debug_db": ("Обращение к базе без фикстуры db", [("pr15/debug_db_view.txt", 0, 0)]),
    "pr15_debug_edit": ("Тест на запрет правки чужой репетиции менеджером", [("pr15/debug_edit.txt", 0, 0)]),
    "pr15_checks": ("Проверки проекта", [("pr15/checks.txt", 0, 0)]),
    "pr15_git": ("Состояние Git и коммиты ПР15", [("pr15/git.txt", 0, 0)]),
    "pr14_checks": ("Проверки проекта ПР14", [("pr14/checks.txt", 0, 0)]),
    "pr14_scenarios": ("Сценарии доступа через тестовый клиент Django", [("pr14/scenarios.txt", 0, 0)], 18),
    "pr14_has_perm": ("Оболочка shell: проверка has_perm()", [("pr14/has_perm.txt", 0, 0)]),
    "pr14_reset_email": ("Письмо восстановления в каталоге sent_emails", [("pr14/reset_email.txt", 0, 0)]),
    "pr14_git": ("Состояние Git и коммит ПР14", [("pr14/git.txt", 0, 0)]),
    "pr13_terminal": ("Проверки проекта ПР13", [("pr13/checks.txt", 0, 0)]),
    "pr13_git": ("Коммиты ПР13", [("pr13/git.txt", 0, 0)]),
    "pr13_scenarios": ("Сценарии ПР13 через тестовый клиент Django", [("pr13/scenarios.txt", 0, 0)]),
}

if __name__ == "__main__":
    wanted = sys.argv[1:]
    for figure, spec in SPECS.items():
        if not wanted or figure in wanted:
            render(figure, *spec)
