"""Тесты менеджера Rehearsal.objects: статусы, даты и владельцы."""

import pytest

from rehearsals.models import Rehearsal


@pytest.mark.parametrize(
    "status, method_name",
    [
        (Rehearsal.Status.ACTIVE, "active"),
        (Rehearsal.Status.CANCELLED, "cancelled"),
        (Rehearsal.Status.COMPLETED, "completed"),
    ],
)
def test_status_manager_returns_only_matching_status(
    rehearsal,
    status,
    method_name,
):
    """Проверяет, что метод менеджера возвращает один статус."""
    rehearsal.status = status
    rehearsal.save(update_fields=["status"])
    assert list(getattr(Rehearsal.objects, method_name)()) == [rehearsal]


def test_active_manager_returns_active_rehearsals(
    rehearsal,
    cancelled_rehearsal,
    completed_rehearsal,
):
    """Проверяет получение активных репетиций."""
    active_rehearsals = Rehearsal.objects.active()
    assert rehearsal in active_rehearsals
    assert cancelled_rehearsal not in active_rehearsals
    assert completed_rehearsal not in active_rehearsals


def test_for_date_returns_rehearsals_for_selected_date(
    rehearsal,
    cancelled_rehearsal,
):
    """Проверяет фильтрацию репетиций по дате."""
    rehearsals_for_date = Rehearsal.objects.for_date(
        rehearsal.rehearsal_date
    )
    assert rehearsal in rehearsals_for_date
    assert cancelled_rehearsal not in rehearsals_for_date


@pytest.mark.parametrize(
    "blocking_fixture",
    ["rehearsal", "cancelled_rehearsal", "completed_rehearsal"],
)
def test_only_active_rehearsal_occupies_band(
    request,
    band,
    blocking_fixture,
):
    """Проверяет, что группу на дату занимает только активная запись."""
    blocking = request.getfixturevalue(blocking_fixture)
    active_on_date = (
        Rehearsal.objects.active()
        .for_date(blocking.rehearsal_date)
        .filter(band=band)
    )
    assert active_on_date.exists() is (
        blocking.status == Rehearsal.Status.ACTIVE
    )


def test_for_user_returns_own_rehearsals_only(
    rehearsal,
    another_rehearsal,
    user,
):
    """Проверяет, что пользователь видит только свои репетиции."""
    assert list(Rehearsal.objects.for_user(user)) == [rehearsal]


def test_for_user_returns_all_rehearsals_for_manager(
    rehearsal,
    another_rehearsal,
    manager,
):
    """Проверяет, что менеджер видит репетиции всех пользователей."""
    rehearsals = Rehearsal.objects.for_user(manager)
    assert rehearsal in rehearsals
    assert another_rehearsal in rehearsals


def test_active_manager_combines_filters(rehearsal, another_rehearsal, user):
    """Проверяет цепочку методов менеджера."""
    assert list(Rehearsal.objects.active().for_user(user)) == [rehearsal]
