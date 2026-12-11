"""Тесты приложения users: модель, формы, представления (ПР14)."""

from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from users.forms import (
    CustomUserCreationForm,
    LoginForm,
    UserProfileForm,
)

User = get_user_model()

PASSWORD = "Bandly-Test-2026"
NEW_PASSWORD = "Bandly-New-2026"


def make_user(username="musician", name="Курт Музыкант"):
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password=PASSWORD,
        name=name,
    )


def register_data(**overrides):
    data = {
        "username": "sting",
        "name": "Стинг",
        "email": "sting@example.com",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }
    data.update(overrides)
    return data


class UserModelTests(TestCase):
    def test_create_user_with_name(self):
        user = make_user()
        self.assertEqual(user.name, "Курт Музыкант")
        self.assertTrue(user.check_password(PASSWORD))

    def test_password_is_hashed(self):
        user = make_user()
        self.assertFalse(user.password.startswith(PASSWORD))

    def test_str_returns_name(self):
        self.assertEqual(str(make_user()), "Курт Музыкант")

    def test_str_returns_username_without_name(self):
        self.assertEqual(str(User(username="musician")), "musician")


class UserFormsTests(TestCase):
    def test_creation_form_is_valid(self):
        form = CustomUserCreationForm(data=register_data())
        self.assertTrue(form.is_valid(), form.errors)

    def test_creation_form_requires_email(self):
        form = CustomUserCreationForm(data=register_data(email=""))
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_creation_form_rejects_taken_username(self):
        make_user(username="sting", name="Стинг")
        form = CustomUserCreationForm(data=register_data())
        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_login_form_rejects_wrong_password(self):
        make_user()
        form = LoginForm(
            data={"username": "musician", "password": "wrong-password"}
        )
        self.assertFalse(form.is_valid())
        self.assertIn(
            "Неверное имя пользователя или пароль.",
            form.errors["__all__"],
        )

    def test_login_form_accepts_correct_password(self):
        make_user()
        form = LoginForm(
            data={"username": "musician", "password": PASSWORD}
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_profile_form_has_no_username(self):
        self.assertEqual(list(UserProfileForm.Meta.fields), ["name", "email"])


class RegisterViewTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("users:register"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registration/register.html")

    def test_post_creates_user_and_redirects(self):
        response = self.client.post(
            reverse("users:register"), register_data()
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("users:register_done"))
        user = User.objects.get(username="sting")
        self.assertEqual(user.name, "Стинг")
        self.assertTrue(user.check_password(PASSWORD))

    def test_post_with_errors_does_not_create_user(self):
        response = self.client.post(
            reverse("users:register"),
            register_data(password2="Another-Pass-2026"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="sting").exists())

    def test_register_done_page(self):
        response = self.client.get(reverse("users:register_done"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "registration/register_done.html")


class AuthViewsTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_login_redirects_to_next(self):
        url = reverse("users:login") + "?next=/rehearsals/"
        response = self.client.post(
            url, {"username": "musician", "password": PASSWORD}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, "/rehearsals/")

    def test_login_with_wrong_password(self):
        response = self.client.post(
            reverse("users:login"),
            {"username": "musician", "password": "wrong-password"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("users:logout"))
        self.assertEqual(response.status_code, 405)

    def test_logout_post_ends_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("users:logout"))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_profile_requires_login(self):
        response = self.client.get(reverse("users:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("users:login")))

    def test_profile_shows_login_read_only(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("users:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="profile-username"')
        self.assertContains(response, "readonly")

    def test_profile_update_keeps_username(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("users:profile"),
            {"name": "Курт Кобейн", "email": "kurt@example.com"},
        )
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertEqual(self.user.name, "Курт Кобейн")
        self.assertEqual(self.user.username, "musician")


class PasswordViewsTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_password_change_requires_login(self):
        response = self.client.get(reverse("users:password_change"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("users:login")))

    def test_password_change(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("users:password_change"),
            {
                "old_password": PASSWORD,
                "new_password1": NEW_PASSWORD,
                "new_password2": NEW_PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))

    def test_password_reset_sends_email(self):
        response = self.client.post(
            reverse("users:password_reset"), {"email": "musician@example.com"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["musician@example.com"])
        self.assertEqual(
            mail.outbox[0].subject, "Восстановление пароля в Bandly"
        )

    def test_password_reset_unknown_email_sends_nothing(self):
        response = self.client.post(
            reverse("users:password_reset"), {"email": "nobody@example.com"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 0)

    def test_password_reset_confirm_sets_new_password(self):
        url = reverse(
            "users:password_reset_confirm",
            kwargs={
                "uidb64": urlsafe_base64_encode(force_bytes(self.user.pk)),
                "token": default_token_generator.make_token(self.user),
            },
        )
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        response = self.client.post(
            response.url,
            {"new_password1": NEW_PASSWORD, "new_password2": NEW_PASSWORD},
        )
        self.assertEqual(response.status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
