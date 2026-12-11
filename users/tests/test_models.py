"""Тесты модели пользователя: создание, пароль, права доступа."""

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

from users.models import User

MANAGER_PERMISSION = "rehearsals.cancel_rehearsal"


def test_custom_user_model_is_active():
    """Проверяет, что Django использует модель users.User."""
    assert get_user_model() is User
    assert User._meta.db_table == "users_user"


def test_create_user_hashes_password(db, test_password):
    """Проверяет создание пользователя и хэширование пароля."""
    user = User.objects.create_user(
        username="kurt",
        email="kurt@example.com",
        password=test_password,
        name="Курт",
    )
    assert user.pk is not None
    assert user.password != test_password
    assert user.check_password(test_password) is True
    assert user.is_active is True
    assert user.is_staff is False


def test_create_superuser_flags(db, test_password):
    """Проверяет признаки суперпользователя."""
    admin = User.objects.create_superuser(
        username="root",
        email="root@example.com",
        password=test_password,
        name="Администратор",
    )
    assert admin.is_superuser is True
    assert admin.is_staff is True


@pytest.mark.parametrize(
    "name, expected",
    [("Анастасия", "Анастасия"), ("", "kurt")],
)
def test_str_returns_name_or_username(db, name, expected, test_password):
    """Проверяет строковое представление пользователя."""
    user = User.objects.create_user(
        username="kurt",
        email="kurt@example.com",
        password=test_password,
        name=name,
    )
    assert str(user) == expected


def test_required_fields_for_createsuperuser():
    """Проверяет состав обязательных полей модели."""
    assert User.REQUIRED_FIELDS == ["email", "name"]


def test_group_grants_permission_to_manager(manager):
    """Проверяет получение права через группу."""
    assert manager.has_perm(MANAGER_PERMISSION) is True


def test_regular_user_has_no_manager_permission(user):
    """Проверяет отсутствие права у обычного пользователя."""
    assert user.has_perm(MANAGER_PERMISSION) is False


def test_group_permissions_stop_after_leaving_group(manager):
    """Проверяет, что после выхода из группы право не действует."""
    manager.groups.clear()
    refreshed = User.objects.get(pk=manager.pk)
    assert refreshed.has_perm(MANAGER_PERMISSION) is False


def test_individual_permission_add_and_remove(user):
    """Проверяет назначение и удаление индивидуального права."""
    permission = Permission.objects.get(codename="cancel_rehearsal")
    user.user_permissions.add(permission)
    refreshed = User.objects.get(pk=user.pk)
    assert refreshed.has_perm(MANAGER_PERMISSION) is True
    user.user_permissions.remove(permission)
    refreshed = User.objects.get(pk=user.pk)
    assert refreshed.has_perm(MANAGER_PERMISSION) is False
