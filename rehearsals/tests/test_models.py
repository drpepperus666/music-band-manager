"""Тесты модели Rehearsal: создание, связи, строковое представление."""

from django.contrib.auth.models import Permission
from django.utils import timezone

from rehearsals.models import Rehearsal


def test_rehearsal_creation(rehearsal, user, band):
    """Проверяет создание репетиции и значения полей."""
    assert rehearsal.pk is not None
    assert rehearsal.user == user
    assert rehearsal.band == band
    assert rehearsal.participants == 4
    assert rehearsal.status == Rehearsal.Status.ACTIVE


def test_rehearsal_str(rehearsal, band):
    """Проверяет строковое представление репетиции."""
    assert str(rehearsal) == f"{band} — {rehearsal.rehearsal_date}"


def test_rehearsal_relations(rehearsal, user, band):
    """Проверяет связи репетиции с пользователем и группой."""
    assert list(user.rehearsals.all()) == [rehearsal]
    assert list(band.rehearsals.all()) == [rehearsal]


def test_rehearsal_defaults(db, user, band):
    """Проверяет статус и число участников по умолчанию."""
    rehearsal = Rehearsal.objects.create(
        band=band,
        user=user,
        rehearsal_date=timezone.localdate(),
    )
    assert rehearsal.status == Rehearsal.Status.ACTIVE
    assert rehearsal.participants == 1


def test_cancel_changes_status_without_deletion(rehearsal):
    """Проверяет отмену: статус меняется, запись остаётся."""
    rehearsal_pk = rehearsal.pk
    rehearsal.cancel()
    rehearsal.refresh_from_db()
    assert rehearsal.status == Rehearsal.Status.CANCELLED
    assert Rehearsal.objects.filter(pk=rehearsal_pk).exists()


def test_model_permissions(db):
    """Проверяет набор разрешений, созданных для модели."""
    codenames = set(
        Permission.objects.filter(
            content_type__app_label="rehearsals",
        ).values_list("codename", flat=True)
    )
    assert codenames == {
        "add_rehearsal",
        "change_rehearsal",
        "delete_rehearsal",
        "view_rehearsal",
        "cancel_rehearsal",
    }
