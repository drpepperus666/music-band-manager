"""Тесты маршрутов приложения users."""

from django.urls import reverse


def test_login_url():
    """Проверяет URL страницы входа."""
    assert reverse("users:login") == "/users/login/"


def test_logout_url():
    """Проверяет URL выхода из системы."""
    assert reverse("users:logout") == "/users/logout/"


def test_register_url():
    """Проверяет URL регистрации."""
    assert reverse("users:register") == "/users/register/"


def test_register_done_url():
    """Проверяет URL страницы успешной регистрации."""
    assert reverse("users:register_done") == "/users/register-done/"


def test_profile_url():
    """Проверяет URL профиля пользователя."""
    assert reverse("users:profile") == "/users/profile/"


def test_password_change_url():
    """Проверяет URL смены пароля."""
    assert reverse("users:password_change") == "/users/password-change/"


def test_password_reset_url():
    """Проверяет URL запроса восстановления пароля."""
    assert reverse("users:password_reset") == "/users/password-reset/"


def test_password_reset_confirm_url():
    """Проверяет URL установки нового пароля."""
    url = reverse(
        "users:password_reset_confirm",
        args=["uidb64-value", "token-value"],
    )
    assert url == "/users/password-reset/uidb64-value/token-value/"
