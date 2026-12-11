"""Тесты маршрутов приложения bands."""

from django.urls import reverse


def test_bands_list_url():
    """Проверяет URL списка групп."""
    assert reverse("bands:list") == "/bands/"


def test_bands_available_url():
    """Проверяет URL поиска свободных групп."""
    assert reverse("bands:available") == "/bands/available/"


def test_band_detail_url(band):
    """Проверяет URL карточки группы по slug."""
    assert reverse("bands:detail", args=[band.slug]) == f"/bands/{band.slug}/"
