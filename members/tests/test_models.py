"""Тесты модели Member приложения members."""

from members.models import Member


def test_member_creation(band):
    """Проверяет создание участника и связь с группой."""
    member = Member.objects.create(
        band=band,
        instrument="Бас-гитара",
        experience_years=3,
    )
    assert member.pk is not None
    assert member.band == band


def test_member_str(band):
    """Проверяет строковое представление участника."""
    member = Member.objects.create(band=band, instrument="Бас-гитара")
    assert str(member) == f"Бас-гитара ({band})"


def test_member_is_experienced_from_three_years(band):
    """Проверяет вычисляемый признак опытного участника."""
    experienced = Member.objects.create(
        band=band,
        instrument="Гитара",
        experience_years=3,
    )
    novice = Member.objects.create(
        band=band,
        instrument="Укулеле",
        experience_years=2,
    )
    assert experienced.is_experienced is True
    assert novice.is_experienced is False


def test_members_are_ordered_by_experience(band):
    """Проверяет порядок участников по убыванию опыта."""
    novice = Member.objects.create(
        band=band,
        instrument="Укулеле",
        experience_years=1,
    )
    experienced = Member.objects.create(
        band=band,
        instrument="Гитара",
        experience_years=5,
    )
    assert list(band.members.all()) == [experienced, novice]
