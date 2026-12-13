"""Тесты форм приложения users: регистрация и профиль."""

import pytest

from users.forms import CustomUserCreationForm, LoginForm, UserProfileForm
from users.models import User


def registration_data(test_password, **overrides):
    """Собирает корректные данные формы регистрации."""
    data = {
        "username": "new_user",
        "name": "Новый пользователь",
        "email": "new_user@example.com",
        "password1": test_password,
        "password2": test_password,
    }
    data.update(overrides)
    return data


def test_registration_form_saves_user_with_hashed_password(
    user,
    test_password,
):
    """Проверяет регистрацию с корректными данными."""
    form = CustomUserCreationForm(registration_data(test_password))
    assert form.is_valid(), form.errors
    created_user = form.save()
    assert User.objects.filter(username="new_user").exists()
    assert User.objects.count() == 2
    assert created_user.check_password(test_password) is True
    assert created_user.name == "Новый пользователь"
    assert created_user.email == "new_user@example.com"


def test_registration_form_rejects_existing_username(user, test_password):
    """Проверяет отказ при занятом имени пользователя."""
    form = CustomUserCreationForm(
        registration_data(test_password, username="test_user"),
    )
    assert not form.is_valid()
    assert "username" in form.errors


@pytest.mark.parametrize(
    "email",
    ["test_user@example.com", "TEST_USER@example.com"],
)
def test_registration_form_rejects_existing_email(
    user,
    test_password,
    email,
):
    """Проверяет отказ при уже зарегистрированном адресе почты."""
    form = CustomUserCreationForm(
        registration_data(test_password, email=email),
    )
    assert not form.is_valid()
    assert "email" in form.errors
    assert User.objects.count() == 1


def test_registration_form_rejects_password_mismatch(db, test_password):
    """Проверяет отказ при несовпадении паролей."""
    data = registration_data(test_password, password2="another-pass-2026")
    form = CustomUserCreationForm(data)
    assert not form.is_valid()
    assert "password2" in form.errors


def test_registration_form_rejects_short_password(db):
    """Проверяет работу валидаторов пароля Django."""
    data = registration_data("", password1="123", password2="123")
    form = CustomUserCreationForm(data)
    assert not form.is_valid()
    assert "password2" in form.errors
    assert User.objects.count() == 0


def test_registration_form_rejects_invalid_email(db, test_password):
    """Проверяет отказ при некорректном адресе почты."""
    data = registration_data(test_password, email="not-an-email")
    form = CustomUserCreationForm(data)
    assert not form.is_valid()
    assert "email" in form.errors


def test_registration_form_requires_name(db, test_password):
    """Проверяет обязательность имени для отображения."""
    data = registration_data(test_password, name="")
    form = CustomUserCreationForm(data)
    assert not form.is_valid()
    assert "name" in form.errors


def test_registration_form_field_order():
    """Проверяет порядок полей формы регистрации."""
    assert list(CustomUserCreationForm().fields) == [
        "username",
        "name",
        "email",
        "password1",
        "password2",
    ]


def test_login_form_has_russian_labels():
    """Проверяет подписи полей формы входа."""
    form = LoginForm()
    assert form.fields["username"].label == "Имя пользователя"
    assert form.fields["password"].label == "Пароль"


def test_profile_form_updates_name_and_email(user):
    """Проверяет редактирование имени и почты."""
    data = {"name": "Новое имя", "email": "new@example.com"}
    form = UserProfileForm(data, instance=user)
    assert form.is_valid(), form.errors
    updated = form.save()
    assert updated.name == "Новое имя"
    assert updated.email == "new@example.com"
    assert updated.username == "test_user"


def test_profile_form_has_no_username_field():
    """Проверяет, что логин нельзя изменить через профиль."""
    assert list(UserProfileForm().fields) == ["name", "email"]


def test_profile_form_rejects_invalid_email(user):
    """Проверяет отклонение некорректного адреса почты."""
    data = {"name": "Новое имя", "email": "not-an-email"}
    assert not UserProfileForm(data, instance=user).is_valid()


def test_profile_form_requires_name(user):
    """Проверяет обязательность имени для отображения."""
    data = {"name": "", "email": "new@example.com"}
    form = UserProfileForm(data, instance=user)
    assert not form.is_valid()
    assert "name" in form.errors
