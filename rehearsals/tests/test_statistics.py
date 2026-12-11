"""Тесты страницы статистики репетиций (дополнительный модуль)."""

from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from bands.models import Band
from rehearsals.models import Rehearsal

STATISTICS_URL = reverse("rehearsals:statistics")
STATISTICS_TEMPLATE = "rehearsals/statistics.html"


def make_rehearsal(band, user, days, status, participants):
    """Создаёт репетицию группы с заданным статусом."""
    return Rehearsal.objects.create(
        band=band,
        user=user,
        rehearsal_date=timezone.localdate() + timedelta(days=days),
        participants=participants,
        status=status,
    )


def test_statistics_available_for_anonymous(
    client,
    rehearsal,
    cancelled_rehearsal,
    completed_rehearsal,
):
    """Проверяет доступность статистики без авторизации."""
    response = client.get(STATISTICS_URL)
    assert response.status_code == 200
    template_names = [template.name for template in response.templates]
    assert STATISTICS_TEMPLATE in template_names
    assert response.context["total_rehearsals"] == 3
    assert response.context["active_count"] == 1
    assert response.context["cancelled_count"] == 1
    assert response.context["completed_count"] == 1


def test_statistics_available_for_authorized(authenticated_client, rehearsal):
    """Проверяет доступность статистики для авторизованного."""
    response = authenticated_client.get(STATISTICS_URL)
    assert response.status_code == 200
    assert response.context["total_rehearsals"] == 1
    assert response.context["active_count"] == 1


def test_statistics_counts_by_status(client, user, another_user, band):
    """Проверяет подсчёт репетиций по статусам."""
    second_band = Band.objects.create(
        name="Вторая группа",
        foundation_date="2020-01-01",
        required_instrument="Барабаны",
    )
    make_rehearsal(band, user, 10, Rehearsal.Status.ACTIVE, 4)
    make_rehearsal(band, user, 11, Rehearsal.Status.ACTIVE, 2)
    make_rehearsal(band, user, 12, Rehearsal.Status.CANCELLED, 3)
    make_rehearsal(second_band, another_user, 13, Rehearsal.Status.ACTIVE, 6)
    make_rehearsal(
        second_band,
        another_user,
        14,
        Rehearsal.Status.COMPLETED,
        5,
    )
    response = client.get(STATISTICS_URL)
    assert response.context["total_rehearsals"] == 5
    assert response.context["active_count"] == 3
    assert response.context["cancelled_count"] == 1
    assert response.context["completed_count"] == 1
    assert response.context["avg_participants"] == 4


def test_statistics_groups_show_active_counts(client, user, band):
    """Проверяет число активных репетиций по группам."""
    make_rehearsal(band, user, 10, Rehearsal.Status.ACTIVE, 4)
    make_rehearsal(band, user, 11, Rehearsal.Status.CANCELLED, 2)
    response = client.get(STATISTICS_URL)
    assert list(response.context["statistics"]) == [
        {
            "band_name": band.name,
            "band_slug": band.slug,
            "rehearsals_count": 1,
        }
    ]
