"""Тесты представлений приложения bands: список, карточка, свободные группы."""

from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from bands.models import Band

from .test_forms import make_image_file

LIST_TEMPLATE = "bands/band_list.html"
DETAIL_TEMPLATE = "bands/band_detail.html"
AVAILABLE_TEMPLATE = "bands/available.html"
CHOOSE_DATE_HINT = "Выберите дату"


def template_names(response):
    """Возвращает имена шаблонов, использованных для ответа."""
    return [template.name for template in response.templates]


def make_band(name, instrument="Гитара"):
    """Создаёт группу с указанным названием."""
    return Band.objects.create(
        name=name,
        foundation_date="2020-01-01",
        required_instrument=instrument,
        is_active=True,
    )


def band_names(response):
    """Возвращает названия групп из контекста ответа."""
    return [item.name for item in response.context["bands"]]


def test_band_list_shows_all_bands(client, db, band):
    """Проверяет вывод списка групп для всех посетителей."""
    make_band("Вторая группа")
    response = client.get(reverse("bands:list"))
    assert response.status_code == 200
    assert LIST_TEMPLATE in template_names(response)
    assert band_names(response) == ["Вторая группа", "Тестовая группа"]
    assert "Группы" in response.content.decode()


def test_band_list_search_filters_by_query(client, db, band):
    """Проверяет поиск группы по названию и инструменту."""
    make_band("Вторая группа", instrument="Барабаны")
    response = client.get(reverse("bands:list"), {"q": "Барабаны"})
    assert band_names(response) == ["Вторая группа"]
    assert response.context["query"] == "Барабаны"


def test_band_detail_shows_band(client, band):
    """Проверяет карточку группы и заголовок вкладки."""
    response = client.get(band.get_absolute_url())
    assert response.status_code == 200
    assert DETAIL_TEMPLATE in template_names(response)
    assert response.context["band"] == band
    assert response.context["members_count"] == 0
    assert response.context["available"] is True
    assert response.context["title"] == f"Группа: {band.name}"


def test_band_detail_unknown_slug_returns_404(client, db):
    """Проверяет ответ 404 для отсутствующей группы."""
    response = client.get("/bands/no-such-band/")
    assert response.status_code == 404


def test_available_bands_excludes_band_with_active_rehearsal(
    client,
    band,
    rehearsal,
):
    """Проверяет, что занятая группа не попадает в список свободных."""
    free_band = make_band("Свободная группа")
    response = client.get(
        reverse("bands:available"),
        {"date": rehearsal.rehearsal_date.isoformat()},
    )
    assert response.status_code == 200
    assert AVAILABLE_TEMPLATE in template_names(response)
    assert list(response.context["bands"]) == [free_band]
    assert band.name not in response.content.decode()


def test_available_bands_cancelled_rehearsal_frees_band(
    client,
    band,
    cancelled_rehearsal,
):
    """Проверяет, что отменённая репетиция не блокирует группу."""
    response = client.get(
        reverse("bands:available"),
        {"date": cancelled_rehearsal.rehearsal_date.isoformat()},
    )
    assert list(response.context["bands"]) == [band]


def test_available_bands_without_date_shows_hint(client, db):
    """Проверяет подсказку при отсутствии даты."""
    response = client.get(reverse("bands:available"))
    assert response.status_code == 200
    assert response.context["error"] is None
    assert CHOOSE_DATE_HINT in response.content.decode()


def test_available_bands_invalid_date_shows_error(client, db):
    """Проверяет сообщение об ошибке для некорректной даты."""
    response = client.get(reverse("bands:available"), {"date": "not-a-date"})
    assert response.context["error"] == "Укажите корректную дату."


def test_available_bands_past_date_shows_error(client, db):
    """Проверяет сообщение об ошибке для прошедшей даты."""
    yesterday = timezone.localdate() - timedelta(days=1)
    response = client.get(
        reverse("bands:available"),
        {"date": yesterday.isoformat()},
    )
    assert "Дата уже прошла" in response.context["error"]


def test_band_photo_upload(client, db, band, settings, tmp_path):
    """Проверяет загрузку фото группы через карточку."""
    settings.MEDIA_ROOT = tmp_path
    with make_image_file() as upload:
        response = client.post(band.get_absolute_url(), {"image": upload})
    assert response.status_code == 302
    band.refresh_from_db()
    assert band.image
