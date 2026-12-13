"""Тесты представлений users: вход, регистрация, профиль и пароли."""

from django.contrib.auth import SESSION_KEY, get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from users.forms import LoginForm

User = get_user_model()

LOGIN_URL = reverse("users:login")
LOGOUT_URL = reverse("users:logout")
REGISTER_URL = reverse("users:register")
REGISTER_DONE_URL = reverse("users:register_done")
PROFILE_URL = reverse("users:profile")
PASSWORD_CHANGE_URL = reverse("users:password_change")
PASSWORD_CHANGE_DONE_URL = reverse("users:password_change_done")
PASSWORD_RESET_URL = reverse("users:password_reset")
PASSWORD_RESET_DONE_URL = reverse("users:password_reset_done")
PASSWORD_RESET_COMPLETE_URL = reverse("users:password_reset_complete")
NEW_PASSWORD = "Bandly-New-2026"


def template_names(response):
    """Возвращает имена шаблонов, использованных для ответа."""
    return [template.name for template in response.templates]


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


# --- вход и выход ---


def test_login_page_opens(client, db):
    """Проверяет открытие страницы входа."""
    response = client.get(LOGIN_URL)
    assert response.status_code == 200
    assert "registration/login.html" in template_names(response)
    assert isinstance(response.context["form"], LoginForm)


def test_login_page_keeps_site_name_in_footer(client, db):
    """Проверяет название сайта в подвале страницы входа."""
    response = client.get(LOGIN_URL)
    assert response.context["site_name"] == "Bandly"
    assert "testserver" not in response.content.decode()


def test_login_with_correct_credentials(client, user, test_password):
    """Проверяет вход с верными учётными данными."""
    response = client.post(
        LOGIN_URL,
        {"username": "test_user", "password": test_password},
    )
    assert response.status_code == 302
    assert response.url == "/"
    assert SESSION_KEY in client.session


def test_login_with_wrong_password(client, user, test_password):
    """Проверяет отказ при неверном пароле."""
    response = client.post(
        LOGIN_URL,
        {"username": "test_user", "password": "wrong-password"},
    )
    assert response.status_code == 200
    assert SESSION_KEY not in client.session
    content = response.content.decode()
    assert LoginForm.error_messages["invalid_login"] in content


def test_login_with_next_parameter_returns_to_page(client, user, test_password):
    """Проверяет возврат на страницу, открытую до входа."""
    response = client.post(
        f"{LOGIN_URL}?next=/rehearsals/",
        {"username": "test_user", "password": test_password},
    )
    assert response.status_code == 302
    assert response.url == "/rehearsals/"


def test_logout_requires_post(authenticated_client):
    """Проверяет, что выход выполняется только методом POST."""
    response = authenticated_client.get(LOGOUT_URL)
    assert response.status_code == 405
    assert SESSION_KEY in authenticated_client.session


def test_logout_ends_session(authenticated_client):
    """Проверяет завершение сеанса после выхода."""
    response = authenticated_client.post(LOGOUT_URL)
    assert response.status_code == 302
    assert response.url == "/"
    assert SESSION_KEY not in authenticated_client.session


def test_navigation_shows_login_link_for_anonymous(client, db):
    """Проверяет ссылку «Войти» для неавторизованного."""
    content = client.get("/").content.decode()
    assert LOGIN_URL in content
    assert LOGOUT_URL not in content
    assert "Менеджер" not in content


def test_navigation_shows_user_name_and_logout(authenticated_client, user):
    """Проверяет имя пользователя и кнопку выхода в навигации."""
    content = authenticated_client.get("/").content.decode()
    assert user.name in content
    assert LOGOUT_URL in content
    assert reverse("users:profile") in content


# --- регистрация ---


def test_register_page_opens(client, db):
    """Проверяет открытие страницы регистрации."""
    response = client.get(REGISTER_URL)
    assert response.status_code == 200
    assert "registration/register.html" in template_names(response)


def test_register_creates_user(client, db, test_password):
    """Проверяет регистрацию нового пользователя."""
    response = client.post(REGISTER_URL, registration_data(test_password))
    assert response.status_code == 302
    assert response.url == REGISTER_DONE_URL
    created = User.objects.get(username="new_user")
    assert created.check_password(test_password) is True
    assert created.is_active is True


def test_register_with_existing_username_shows_error(
    client,
    user,
    test_password,
):
    """Проверяет отказ регистрации с занятым именем."""
    data = registration_data(test_password, username="test_user")
    response = client.post(REGISTER_URL, data)
    assert response.status_code == 200
    assert "registration/register.html" in template_names(response)
    assert User.objects.count() == 1


def test_register_with_existing_email_shows_error(
    client,
    user,
    test_password,
):
    """Проверяет сообщение об уже зарегистрированном адресе."""
    data = registration_data(test_password, email=user.email)
    response = client.post(REGISTER_URL, data)
    assert response.status_code == 200
    assert "email" in response.context["form"].errors
    assert (
        "Пользователь с таким адресом электронной почты уже зарегистрирован."
        in response.content.decode()
    )
    assert User.objects.count() == 1
    assert not User.objects.filter(username="new_user").exists()


def test_register_with_invalid_data_creates_nothing(client, db):
    """Проверяет отказ регистрации с некорректными данными."""
    data = {
        "username": "new_user",
        "name": "",
        "email": "not-an-email",
        "password1": "123",
        "password2": "456",
    }
    response = client.post(REGISTER_URL, data)
    assert response.status_code == 200
    assert User.objects.count() == 0


def test_register_done_page_opens(client, db):
    """Проверяет страницу успешной регистрации."""
    response = client.get(REGISTER_DONE_URL)
    assert response.status_code == 200
    assert "registration/register_done.html" in template_names(response)
    assert "Учётная запись создана" in response.content.decode()
    assert LOGIN_URL in response.content.decode()


# --- профиль ---


def test_profile_requires_login(client):
    """Проверяет перенаправление на вход для анонимного пользователя."""
    response = client.get(PROFILE_URL)
    assert response.status_code == 302
    assert response.url.startswith(LOGIN_URL)


def test_profile_shows_own_data(authenticated_client, user):
    """Проверяет вывод логина, имени и почты владельца."""
    response = authenticated_client.get(PROFILE_URL)
    assert response.status_code == 200
    assert "registration/profile.html" in template_names(response)
    assert response.context["object"] == user
    content = response.content.decode()
    assert user.username in content
    assert user.name in content
    assert user.email in content


def test_profile_update_changes_name_and_email(authenticated_client, user):
    """Проверяет сохранение имени и почты, логин не меняется."""
    response = authenticated_client.post(
        PROFILE_URL,
        {
            "username": "changed_login",
            "name": "Новое имя",
            "email": "new@example.com",
        },
    )
    assert response.status_code == 302
    assert response.url == PROFILE_URL
    user.refresh_from_db()
    assert user.name == "Новое имя"
    assert user.email == "new@example.com"
    assert user.username == "test_user"


def test_profile_update_with_invalid_email_keeps_data(
    authenticated_client,
    user,
):
    """Проверяет отказ сохранения некорректной почты."""
    response = authenticated_client.post(
        PROFILE_URL,
        {"name": "Новое имя", "email": "not-an-email"},
    )
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.name == "Тестовый пользователь"


def test_profile_of_another_user_is_not_exposed(another_client, user):
    """Проверяет, что профиль показывает данные текущего пользователя."""
    content = another_client.get(PROFILE_URL).content.decode()
    assert user.name not in content
    assert "Другой пользователь" in content


# --- смена пароля ---


def test_password_change_requires_login(client):
    """Проверяет перенаправление на вход без авторизации."""
    response = client.get(PASSWORD_CHANGE_URL)
    assert response.status_code == 302
    assert response.url.startswith(LOGIN_URL)


def test_password_change_page_opens(authenticated_client):
    """Проверяет открытие формы смены пароля."""
    response = authenticated_client.get(PASSWORD_CHANGE_URL)
    assert response.status_code == 200
    assert list(response.context["form"].fields) == [
        "old_password",
        "new_password1",
        "new_password2",
    ]


def test_password_change_with_wrong_old_password(
    authenticated_client,
    user,
    test_password,
):
    """Проверяет отказ при неверном текущем пароле."""
    response = authenticated_client.post(
        PASSWORD_CHANGE_URL,
        {
            "old_password": "wrong-password",
            "new_password1": NEW_PASSWORD,
            "new_password2": NEW_PASSWORD,
        },
    )
    assert response.status_code == 200
    user.refresh_from_db()
    assert user.check_password(test_password) is True


def test_password_change_success(authenticated_client, user, test_password):
    """Проверяет смену пароля и сохранение сеанса."""
    response = authenticated_client.post(
        PASSWORD_CHANGE_URL,
        {
            "old_password": test_password,
            "new_password1": NEW_PASSWORD,
            "new_password2": NEW_PASSWORD,
        },
    )
    assert response.status_code == 302
    assert response.url == PASSWORD_CHANGE_DONE_URL
    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD) is True
    assert SESSION_KEY in authenticated_client.session


def test_password_change_done_page_opens(authenticated_client):
    """Проверяет страницу подтверждения смены пароля."""
    response = authenticated_client.get(PASSWORD_CHANGE_DONE_URL)
    assert response.status_code == 200
    assert "Пароль изменён" in response.content.decode()


# --- восстановление пароля ---


def test_password_reset_page_opens(client, db):
    """Проверяет открытие формы восстановления пароля."""
    response = client.get(PASSWORD_RESET_URL)
    assert response.status_code == 200
    assert list(response.context["form"].fields) == ["email"]


def test_password_reset_sends_email(client, user, mailoutbox):
    """Проверяет отправку письма со ссылкой для сброса пароля."""
    response = client.post(PASSWORD_RESET_URL, {"email": user.email})
    assert response.status_code == 302
    assert response.url == PASSWORD_RESET_DONE_URL
    assert len(mailoutbox) == 1
    message = mailoutbox[0]
    assert message.to == [user.email]
    assert user.username in message.body
    assert "/users/password-reset/" in message.body


def test_password_reset_unknown_email_sends_nothing(client, db, mailoutbox):
    """Проверяет отсутствие письма для незарегистрированной почты."""
    response = client.post(
        PASSWORD_RESET_URL,
        {"email": "nobody@example.com"},
    )
    assert response.status_code == 302
    assert response.url == PASSWORD_RESET_DONE_URL
    assert len(mailoutbox) == 0


def test_password_reset_done_page_opens(client, db):
    """Проверяет страницу подтверждения отправки письма."""
    response = client.get(PASSWORD_RESET_DONE_URL)
    assert response.status_code == 200
    assert "Письмо отправлено" in response.content.decode()


def reset_link(user):
    """Собирает действительную ссылку из письма."""
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    return reverse(
        "users:password_reset_confirm",
        args=[uidb64, token],
    )


def test_password_reset_confirm_sets_new_password(client, user):
    """Проверяет установку нового пароля по ссылке."""
    # Django переводит на адрес без токена, чтобы токен не остался
    # в истории браузера; форма открывается уже на этом адресе.
    response = client.get(reset_link(user))
    assert response.status_code == 302
    form_url = response.url
    assert "set-password" in form_url
    assert client.get(form_url).status_code == 200
    response = client.post(
        form_url,
        {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD},
    )
    assert response.status_code == 302
    assert response.url == PASSWORD_RESET_COMPLETE_URL
    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD) is True


def test_password_reset_with_invalid_token_shows_error(client, user):
    """Проверяет сообщение о недействительной ссылке."""
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    response = client.get(
        reverse("users:password_reset_confirm", args=[uidb64, "bad-token"]),
    )
    assert response.status_code == 200
    assert response.context["validlink"] is False
    assert "Ссылка недействительна" in response.content.decode()


def test_password_reset_complete_page_opens(client, db):
    """Проверяет страницу завершения восстановления пароля."""
    response = client.get(PASSWORD_RESET_COMPLETE_URL)
    assert response.status_code == 200
    assert "Пароль восстановлен" in response.content.decode()
    assert LOGIN_URL in response.content.decode()
