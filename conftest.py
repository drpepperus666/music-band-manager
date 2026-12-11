"""Общие фикстуры pytest для тестов приложений Bandly (ПР15).

Фикстуры создают тестовых пользователей, группы и репетиции.
Общие объекты размещены в корневом conftest.py, фикстуры отдельных
приложений лежат в каталогах tests/ этих приложений.
"""

from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.utils import timezone

from bands.models import Band
from rehearsals.models import Rehearsal

User = get_user_model()

TEST_PASSWORD = "Bandly-Test-2026"


@pytest.fixture
def future_date():
    """Возвращает функцию даты на заданное число дней вперёд."""
    def make(days=10):
        return timezone.localdate() + timedelta(days=days)

    return make


@pytest.fixture
def test_password():
    """Возвращает пароль тестовых пользователей."""
    return TEST_PASSWORD


@pytest.fixture
def user(db):
    """Создаёт тестового пользователя (владельца репетиций)."""
    return User.objects.create_user(
        username="test_user",
        email="test_user@example.com",
        password=TEST_PASSWORD,
        name="Тестовый пользователь",
    )


@pytest.fixture
def another_user(db):
    """Создаёт второго тестового пользователя (чужие репетиции)."""
    return User.objects.create_user(
        username="another_user",
        email="another_user@example.com",
        password=TEST_PASSWORD,
        name="Другой пользователь",
    )


@pytest.fixture
def manager(db):
    """Создаёт пользователя-менеджера с правом на чужие репетиции."""
    group = Group.objects.create(name="Менеджеры репетиций")
    group.permissions.add(
        Permission.objects.get(codename="cancel_rehearsal"),
    )
    user = User.objects.create_user(
        username="manager_user",
        email="manager_user@example.com",
        password=TEST_PASSWORD,
        name="Менеджер репетиций",
    )
    user.groups.add(group)
    return user


@pytest.fixture
def band(db):
    """Создаёт тестовую музыкальную группу."""
    return Band.objects.create(
        name="Тестовая группа",
        foundation_date=date(2020, 1, 1),
        required_instrument="Гитара",
        is_active=True,
    )


@pytest.fixture
def rehearsal(db, user, band):
    """Создаёт активную репетицию на завтрашнюю дату."""
    return Rehearsal.objects.create(
        band=band,
        user=user,
        rehearsal_date=timezone.localdate() + timedelta(days=1),
        participants=4,
        status=Rehearsal.Status.ACTIVE,
    )


@pytest.fixture
def cancelled_rehearsal(db, user, band):
    """Создаёт отменённую репетицию."""
    return Rehearsal.objects.create(
        band=band,
        user=user,
        rehearsal_date=timezone.localdate() + timedelta(days=2),
        participants=3,
        status=Rehearsal.Status.CANCELLED,
    )


@pytest.fixture
def completed_rehearsal(db, user, band):
    """Создаёт завершённую репетицию."""
    return Rehearsal.objects.create(
        band=band,
        user=user,
        rehearsal_date=timezone.localdate() + timedelta(days=3),
        participants=2,
        status=Rehearsal.Status.COMPLETED,
    )


@pytest.fixture
def another_rehearsal(db, another_user, band):
    """Создаёт активную репетицию другого пользователя."""
    return Rehearsal.objects.create(
        band=band,
        user=another_user,
        rehearsal_date=timezone.localdate() + timedelta(days=4),
        participants=2,
        status=Rehearsal.Status.ACTIVE,
    )


@pytest.fixture
def authenticated_client(client, user):
    """Возвращает клиент с авторизованным пользователем user."""
    client.force_login(user)
    return client


@pytest.fixture
def another_client(client, another_user):
    """Возвращает клиент второго пользователя another_user."""
    client.force_login(another_user)
    return client


@pytest.fixture
def manager_client(client, manager):
    """Возвращает клиент пользователя-менеджера manager."""
    client.force_login(manager)
    return client
