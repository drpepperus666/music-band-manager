"""Тесты форм приложения rehearsals: фильтр списка и форма репетиции."""

import pytest

from rehearsals.forms import RehearsalFilterForm, RehearsalForm

PAST_DATE_ERROR = "Нельзя указать прошедшую дату."
BUSY_BAND_ERROR = "Эта группа уже занята на выбранную дату."


def form_data(band, **overrides):
    """Собирает корректные данные формы репетиции."""
    data = {
        "band": band.pk,
        "rehearsal_date": "",
        "participants": 2,
    }
    data.update(overrides)
    return data


@pytest.mark.parametrize(
    "data, is_valid, error_field",
    [
        ({}, True, None),
        (
            {
                "date": "2026-12-20",
                "band": "",
                "q": "гитара",
                "sort": "participants",
            },
            True,
            None,
        ),
        ({"date": "not-a-date"}, False, "date"),
        ({"band": "999999"}, False, "band"),
        ({"sort": "nope"}, False, "sort"),
    ],
)
def test_filter_form_validation(db, data, is_valid, error_field):
    """Проверяет фильтр списка на корректные и некорректные данные."""
    form = RehearsalFilterForm(data)
    assert form.is_valid() is is_valid
    if error_field:
        assert error_field in form.errors


def test_form_valid_with_future_date(band, future_date):
    """Проверяет форму с корректной будущей датой."""
    data = form_data(band, rehearsal_date=future_date().isoformat())
    form = RehearsalForm(data)
    assert form.is_valid(), form.errors


@pytest.mark.parametrize("participants", ["1", "5", "100"])
def test_form_accepts_participants_in_bounds(
    band,
    future_date,
    participants,
):
    """Проверяет допустимые значения числа участников."""
    data = form_data(
        band,
        rehearsal_date=future_date().isoformat(),
        participants=participants,
    )
    assert RehearsalForm(data).is_valid()


@pytest.mark.parametrize("participants", ["0", "101", "-1"])
def test_form_rejects_participants_out_of_bounds(
    band,
    future_date,
    participants,
):
    """Проверяет недопустимые значения числа участников."""
    data = form_data(
        band,
        rehearsal_date=future_date().isoformat(),
        participants=participants,
    )
    form = RehearsalForm(data)
    assert not form.is_valid()
    assert "participants" in form.errors


def test_form_rejects_past_date(band, future_date):
    """Проверяет отклонение прошедшей даты."""
    yesterday = future_date(-1).isoformat()
    form = RehearsalForm(form_data(band, rehearsal_date=yesterday))
    assert not form.is_valid()
    assert PAST_DATE_ERROR in form.errors["rehearsal_date"]


def test_form_rejects_double_booking(band, rehearsal):
    """Проверяет запрет второй активной репетиции на ту же дату."""
    data = form_data(
        band,
        rehearsal_date=rehearsal.rehearsal_date.isoformat(),
    )
    form = RehearsalForm(data)
    assert not form.is_valid()
    assert BUSY_BAND_ERROR in form.non_field_errors()


def test_form_allows_date_of_cancelled_rehearsal(
    band,
    cancelled_rehearsal,
):
    """Проверяет, что отменённая запись не блокирует дату."""
    data = form_data(
        band,
        rehearsal_date=cancelled_rehearsal.rehearsal_date.isoformat(),
    )
    form = RehearsalForm(data)
    assert form.is_valid(), form.errors


def test_form_allows_editing_own_instance(rehearsal):
    """Проверяет редактирование без смены даты."""
    data = form_data(
        rehearsal.band,
        rehearsal_date=rehearsal.rehearsal_date.isoformat(),
        participants=3,
    )
    assert RehearsalForm(data, instance=rehearsal).is_valid()
