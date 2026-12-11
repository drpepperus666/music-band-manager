"""Тесты представлений rehearsals: список, карточка, формы и доступ."""

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from bands.models import Band
from rehearsals.models import Rehearsal

LIST_URL = reverse("rehearsals:list")
CREATE_URL = reverse("rehearsals:create")
LOGIN_URL = reverse("users:login")
LIST_TEMPLATE = "rehearsals/rehearsal_list.html"
DETAIL_TEMPLATE = "rehearsals/rehearsal_detail.html"
FORM_TEMPLATE = "rehearsals/rehearsal_form.html"
FILTER_ERROR = "Проверьте корректность параметров фильтрации."
BUSY_BAND_ERROR = "Эта группа уже занята на выбранную дату."
MISSING_ID = 999999


def template_names(response):
    """Возвращает имена шаблонов, использованных для ответа."""
    return [template.name for template in response.templates]


def detail_url(rehearsal_id):
    """Собирает адрес карточки репетиции."""
    return reverse("rehearsals:detail", args=[rehearsal_id])


def update_url(rehearsal_id):
    """Собирает адрес редактирования репетиции."""
    return reverse("rehearsals:update", args=[rehearsal_id])


def cancel_url(rehearsal_id):
    """Собирает адрес отмены репетиции."""
    return reverse("rehearsals:cancel", args=[rehearsal_id])


def make_rehearsal(
    band,
    user,
    days,
    participants=2,
    status=Rehearsal.Status.ACTIVE,
):
    """Создаёт репетицию группы на будущую дату."""
    today = timezone.localdate()
    return Rehearsal.objects.create(
        band=band,
        user=user,
        rehearsal_date=today + timedelta(days=days),
        participants=participants,
        status=status,
    )


def item_ids(response):
    """Возвращает идентификаторы репетиций на странице списка."""
    return [item["id"] for item in response.context["rehearsals"]]


def rehearsal_data(rehearsal, **overrides):
    """Собирает данные формы для существующей репетиции."""
    data = {
        "band": rehearsal.band.pk,
        "rehearsal_date": rehearsal.rehearsal_date.isoformat(),
        "participants": rehearsal.participants,
    }
    data.update(overrides)
    return data


# --- список репетиций ---


def test_list_shows_only_own_rehearsals(
    authenticated_client,
    rehearsal,
    another_rehearsal,
):
    """Проверяет, что в списке только записи текущего пользователя."""
    response = authenticated_client.get(LIST_URL)
    assert response.status_code == 200
    assert item_ids(response) == [rehearsal.id]
    assert response.context["total_rehearsals"] == 1


def test_list_uses_template_and_title(authenticated_client, rehearsal):
    """Проверяет шаблон списка и заголовок вкладки из DataMixin."""
    response = authenticated_client.get(LIST_URL)
    assert LIST_TEMPLATE in template_names(response)
    assert response.context["title"] == "Список репетиций"
    assert "Список репетиций – Bandly" in response.content.decode()


def test_list_excludes_cancelled_rehearsals(
    authenticated_client,
    rehearsal,
    cancelled_rehearsal,
):
    """Проверяет, что отменённые записи не входят в список."""
    response = authenticated_client.get(LIST_URL)
    assert item_ids(response) == [rehearsal.id]


def test_list_empty_state(authenticated_client):
    """Проверяет список без записей."""
    response = authenticated_client.get(LIST_URL)
    assert response.status_code == 200
    assert item_ids(response) == []
    assert response.context["total_rehearsals"] == 0
    assert "Репетиции не найдены." in response.content.decode()


def test_list_filters_by_date(authenticated_client, user, band, rehearsal):
    """Проверяет фильтрацию списка по дате."""
    later = make_rehearsal(band, user, days=12)
    response = authenticated_client.get(
        LIST_URL,
        {"date": later.rehearsal_date.isoformat()},
    )
    assert item_ids(response) == [later.id]


def test_list_filters_by_band(authenticated_client, user, band, rehearsal):
    """Проверяет фильтрацию списка по группе."""
    other_band = Band.objects.create(
        name="Другая группа",
        foundation_date="2020-01-01",
        required_instrument="Барабаны",
    )
    other = make_rehearsal(other_band, user, days=11)
    response = authenticated_client.get(LIST_URL, {"band": other_band.pk})
    assert item_ids(response) == [other.id]


def test_list_sorts_by_selected_field(authenticated_client, user, band):
    """Проверяет сортировку списка по дате и по участникам."""
    bigger = make_rehearsal(band, user, days=10, participants=5)
    smaller = make_rehearsal(band, user, days=11, participants=2)
    by_date = authenticated_client.get(LIST_URL, {"sort": "date"})
    assert item_ids(by_date) == [bigger.id, smaller.id]
    by_participants = authenticated_client.get(
        LIST_URL,
        {"sort": "participants"},
    )
    assert item_ids(by_participants) == [smaller.id, bigger.id]


def test_list_invalid_filter_shows_error(authenticated_client, rehearsal):
    """Проверяет сообщение об ошибке для некорректного фильтра."""
    response = authenticated_client.get(LIST_URL, {"date": "not-a-date"})
    assert response.status_code == 200
    assert response.context["error"]
    assert FILTER_ERROR in response.content.decode()


def test_list_pagination_five_per_page(authenticated_client, user, band):
    """Проверяет постраничный вывод: 5 записей на странице."""
    rehearsals = [
        make_rehearsal(band, user, days=10 + day) for day in range(7)
    ]
    first = authenticated_client.get(LIST_URL)
    second = authenticated_client.get(LIST_URL, {"page": 2})
    assert item_ids(first) == [item.id for item in rehearsals[:5]]
    assert item_ids(second) == [item.id for item in rehearsals[5:]]
    assert first.context["paginator"].num_pages == 2
    assert first.context["total_rehearsals"] == 7


def test_list_pagination_keeps_sort_parameter(
    authenticated_client,
    user,
    band,
):
    """Проверяет сохранение сортировки в ссылках пагинации."""
    for day in range(6):
        make_rehearsal(band, user, days=10 + day)
    response = authenticated_client.get(LIST_URL, {"sort": "participants"})
    assert "sort=participants" in response.content.decode()


def test_list_invalid_page_number_returns_404(
    authenticated_client,
    rehearsal,
):
    """Проверяет ответ 404 для некорректного номера страницы."""
    response = authenticated_client.get(LIST_URL, {"page": "abc"})
    assert response.status_code == 404


# --- карточка репетиции ---


def test_detail_shows_own_rehearsal(authenticated_client, rehearsal):
    """Проверяет карточку своей репетиции и заголовок вкладки."""
    response = authenticated_client.get(detail_url(rehearsal.pk))
    assert response.status_code == 200
    assert DETAIL_TEMPLATE in template_names(response)
    assert response.context["rehearsal"] == rehearsal
    assert response.context["title"] == f"Репетиция № {rehearsal.pk}"
    assert rehearsal.band.name in response.content.decode()


def test_detail_missing_rehearsal_returns_404(authenticated_client):
    """Проверяет ответ 404 для отсутствующей репетиции."""
    response = authenticated_client.get(detail_url(MISSING_ID))
    assert response.status_code == 404


def test_detail_another_user_rehearsal_returns_404(
    another_client,
    rehearsal,
):
    """Проверяет запрет просмотра чужой репетиции по прямой ссылке."""
    response = another_client.get(detail_url(rehearsal.pk))
    assert response.status_code == 404


# --- создание репетиции ---


def test_create_page_opens(authenticated_client):
    """Проверяет открытие формы создания."""
    response = authenticated_client.get(CREATE_URL)
    assert response.status_code == 200
    assert FORM_TEMPLATE in template_names(response)
    assert response.context["title"] == "Создание репетиции"


def test_create_assigns_current_user(authenticated_client, user, band):
    """Проверяет автоматическое назначение владельца."""
    rehearsal_date = timezone.localdate() + timedelta(days=10)
    response = authenticated_client.post(
        CREATE_URL,
        {
            "band": band.pk,
            "rehearsal_date": rehearsal_date.isoformat(),
            "participants": 3,
        },
    )
    assert response.status_code == 302
    assert response.url == LIST_URL
    created = Rehearsal.objects.get(band=band, rehearsal_date=rehearsal_date)
    assert created.user == user
    assert created.status == Rehearsal.Status.ACTIVE


def test_create_busy_band_returns_error(authenticated_client, rehearsal):
    """Проверяет вывод ошибки формы для занятой группы."""
    response = authenticated_client.post(
        CREATE_URL,
        rehearsal_data(rehearsal, participants=3),
    )
    assert response.status_code == 200
    assert FORM_TEMPLATE in template_names(response)
    assert BUSY_BAND_ERROR in response.content.decode()
    assert Rehearsal.objects.count() == 1


def test_create_on_date_of_cancelled_rehearsal_allowed(
    authenticated_client,
    user,
    band,
    cancelled_rehearsal,
):
    """Проверяет бизнес-правило: отменённая запись не блокирует дату."""
    response = authenticated_client.post(
        CREATE_URL,
        rehearsal_data(cancelled_rehearsal),
    )
    assert response.status_code == 302
    assert Rehearsal.objects.count() == 2
    created = Rehearsal.objects.filter(
        band=band,
        rehearsal_date=cancelled_rehearsal.rehearsal_date,
        status=Rehearsal.Status.ACTIVE,
    ).get()
    assert created.user == user


# --- редактирование репетиции ---


def test_update_page_opens(authenticated_client, rehearsal):
    """Проверяет открытие формы редактирования."""
    response = authenticated_client.get(update_url(rehearsal.pk))
    assert response.status_code == 200
    assert FORM_TEMPLATE in template_names(response)
    assert response.context["rehearsal"] == rehearsal
    assert response.context["title"] == "Редактирование репетиции"


def test_update_own_rehearsal_keeps_owner_and_status(
    authenticated_client,
    user,
    rehearsal,
):
    """Проверяет сохранение изменений и целостность данных."""
    response = authenticated_client.post(
        update_url(rehearsal.pk),
        rehearsal_data(rehearsal, participants=6),
    )
    assert response.status_code == 302
    rehearsal.refresh_from_db()
    assert rehearsal.participants == 6
    assert rehearsal.user == user
    assert rehearsal.status == Rehearsal.Status.ACTIVE


def test_update_to_date_of_cancelled_rehearsal_allowed(
    authenticated_client,
    rehearsal,
    cancelled_rehearsal,
):
    """Проверяет перенос своей репетиции на дату отменённой записи."""
    response = authenticated_client.post(
        update_url(rehearsal.pk),
        rehearsal_data(
            rehearsal,
            rehearsal_date=cancelled_rehearsal.rehearsal_date.isoformat(),
        ),
    )
    assert response.status_code == 302
    rehearsal.refresh_from_db()
    assert rehearsal.rehearsal_date == cancelled_rehearsal.rehearsal_date


def test_update_missing_rehearsal_returns_404(authenticated_client):
    """Проверяет ответ 404 при редактировании без объекта."""
    response = authenticated_client.get(update_url(MISSING_ID))
    assert response.status_code == 404


def test_update_another_user_rehearsal_returns_404(
    another_client,
    rehearsal,
):
    """Проверяет запрет редактирования чужой репетиции."""
    response = another_client.post(
        update_url(rehearsal.pk),
        rehearsal_data(rehearsal, participants=9),
    )
    assert response.status_code == 404
    rehearsal.refresh_from_db()
    assert rehearsal.participants == 4


def test_update_cancelled_rehearsal_returns_404(
    authenticated_client,
    cancelled_rehearsal,
):
    """Проверяет запрет редактирования отменённой репетиции."""
    response = authenticated_client.post(
        update_url(cancelled_rehearsal.pk),
        rehearsal_data(cancelled_rehearsal),
    )
    assert response.status_code == 404


# --- отмена репетиции ---


def test_cancel_own_active_rehearsal(authenticated_client, rehearsal):
    """Проверяет отмену своей активной репетиции."""
    response = authenticated_client.post(cancel_url(rehearsal.pk))
    assert response.status_code == 302
    assert response.url == LIST_URL
    rehearsal.refresh_from_db()
    assert rehearsal.status == Rehearsal.Status.CANCELLED


def test_cancel_another_user_rehearsal_forbidden(
    another_client,
    rehearsal,
):
    """Проверяет запрет отмены чужой репетиции."""
    response = another_client.post(cancel_url(rehearsal.pk))
    assert response.status_code == 404
    rehearsal.refresh_from_db()
    assert rehearsal.status == Rehearsal.Status.ACTIVE


def test_cancel_get_is_not_allowed(authenticated_client, rehearsal):
    """Проверяет, что отмена доступна только методом POST."""
    response = authenticated_client.get(cancel_url(rehearsal.pk))
    assert response.status_code == 405
    rehearsal.refresh_from_db()
    assert rehearsal.status == Rehearsal.Status.ACTIVE


def test_cancel_missing_rehearsal_returns_404(authenticated_client):
    """Проверяет ответ 404 при отмене без объекта."""
    response = authenticated_client.post(cancel_url(MISSING_ID))
    assert response.status_code == 404


def test_cancel_already_cancelled_returns_404(
    authenticated_client,
    cancelled_rehearsal,
):
    """Проверяет ответ 404 при повторной отмене."""
    response = authenticated_client.post(cancel_url(cancelled_rehearsal.pk))
    assert response.status_code == 404


def test_manager_can_cancel_another_user_rehearsal(
    manager_client,
    rehearsal,
):
    """Проверяет право менеджера отменять чужие репетиции."""
    response = manager_client.post(cancel_url(rehearsal.pk))
    assert response.status_code == 302
    rehearsal.refresh_from_db()
    assert rehearsal.status == Rehearsal.Status.CANCELLED


def test_manager_cannot_edit_another_user_rehearsal(
    manager_client,
    another_rehearsal,
):
    """Проверяет, что право отмены не разрешает править чужие записи."""
    response = manager_client.get(update_url(another_rehearsal.pk))
    assert response.status_code == 404


# --- разграничение доступа ---


@pytest.mark.parametrize(
    "url_name, args",
    [
        ("rehearsals:list", []),
        ("rehearsals:detail", [1]),
        ("rehearsals:create", []),
        ("rehearsals:update", [1]),
    ],
)
def test_anonymous_is_redirected_to_login(client, rehearsal, url_name, args):
    """Проверяет перенаправление на страницу входа без авторизации."""
    response = client.get(reverse(url_name, args=args))
    assert response.status_code == 302
    assert response.url.startswith(LOGIN_URL)


def test_anonymous_cancel_is_redirected_to_login(client, rehearsal):
    """Проверяет перенаправление при попытке отмены без авторизации."""
    response = client.post(cancel_url(rehearsal.pk))
    assert response.status_code == 302
    assert response.url.startswith(LOGIN_URL)
    rehearsal.refresh_from_db()
    assert rehearsal.status == Rehearsal.Status.ACTIVE


def test_manager_sees_rehearsals_of_all_users(
    manager_client,
    rehearsal,
    another_rehearsal,
):
    """Проверяет список и отметку менеджера в навигации."""
    response = manager_client.get(LIST_URL)
    assert response.status_code == 200
    assert set(item_ids(response)) == {rehearsal.id, another_rehearsal.id}
    assert response.context["is_manager"] is True
    assert "Менеджер" in response.content.decode()


def test_regular_user_has_no_manager_mark(authenticated_client, rehearsal):
    """Проверяет отсутствие отметки менеджера у обычного пользователя."""
    response = authenticated_client.get(LIST_URL)
    assert response.context["is_manager"] is False
    assert "Менеджер" not in response.content.decode()
