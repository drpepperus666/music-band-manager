"""Тесты форм приложения bands: загрузка фото группы."""

import io
import os

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from bands.forms import MAX_IMAGE_SIZE, BandImageForm

SIZE_ERROR = "Размер файла не должен превышать 5 МБ."


def make_image_file(name="band.png", size=(4, 4), noise=False):
    """Собирает PNG-файл в памяти (noise даёт большой размер)."""
    if noise:
        image = Image.frombytes(
            "RGB",
            size,
            os.urandom(size[0] * size[1] * 3),
        )
    else:
        image = Image.new("RGB", size, (40, 40, 90))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return SimpleUploadedFile(
        name,
        buffer.getvalue(),
        content_type="image/png",
    )


def test_image_form_accepts_small_image(band, settings, tmp_path):
    """Проверяет, что небольшое изображение проходит проверку."""
    settings.MEDIA_ROOT = tmp_path
    form = BandImageForm({}, {"image": make_image_file()}, instance=band)
    assert form.is_valid(), form.errors
    saved = form.save()
    assert bool(saved.image) is True


def test_image_form_rejects_oversized_image(band):
    """Проверяет ограничение размера файла в 5 МБ."""
    big_file = make_image_file(size=(1500, 1500), noise=True)
    assert big_file.size > MAX_IMAGE_SIZE
    form = BandImageForm({}, {"image": big_file}, instance=band)
    assert not form.is_valid()
    assert SIZE_ERROR in form.errors["image"]


def test_image_form_rejects_non_image(band):
    """Проверяет, что файл без изображения отклоняется."""
    text_file = SimpleUploadedFile("notes.txt", b"not an image")
    form = BandImageForm({}, {"image": text_file}, instance=band)
    assert not form.is_valid()
    assert "image" in form.errors


def test_image_form_edits_only_image_field(db):
    """Проверяет, что форма содержит только поле image."""
    assert list(BandImageForm().fields) == ["image"]
