"""Тесты маршрутов приложения rehearsals."""

from django.urls import reverse


def test_rehearsals_list_url():
    """Проверяет URL списка репетиций."""
    assert reverse("rehearsals:list") == "/rehearsals/"


def test_rehearsal_detail_url():
    """Проверяет URL карточки репетиции."""
    assert reverse("rehearsals:detail", args=[5]) == "/rehearsals/5/"


def test_rehearsal_create_url():
    """Проверяет URL создания репетиции."""
    assert reverse("rehearsals:create") == "/rehearsals/create/"


def test_rehearsal_update_url():
    """Проверяет URL редактирования репетиции."""
    assert reverse("rehearsals:update", args=[5]) == "/rehearsals/5/edit/"


def test_rehearsal_cancel_url():
    """Проверяет URL отмены репетиции."""
    assert reverse("rehearsals:cancel", args=[5]) == "/rehearsals/5/cancel/"


def test_statistics_url():
    """Проверяет URL статистики."""
    assert reverse("rehearsals:statistics") == "/rehearsals/statistics/"
