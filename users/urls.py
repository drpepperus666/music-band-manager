"""Маршруты users: вход, выход, регистрация, профиль, пароль (ПР14)."""

from django.conf import settings
from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from . import views
from .forms import (
    LoginForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
)

app_name = "users"

urlpatterns = [
    # Страница входа пользователя.
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html",
            form_class=LoginForm,
            # Штатный LoginView передаёт в шаблон site_name с именем хоста,
            # поэтому название проекта для подвала задаётся явно.
            extra_context={"site_name": settings.SITE_NAME},
        ),
        name="login",
    ),
    # Выход пользователя из системы.
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
    # Смена пароля авторизованным пользователем.
    path(
        "password-change/",
        auth_views.PasswordChangeView.as_view(
            form_class=PasswordChangeForm,
            template_name="registration/password_change_form.html",
            success_url=reverse_lazy("users:password_change_done"),
        ),
        name="password_change",
    ),
    # Подтверждение успешной смены пароля.
    path(
        "password-change/done/",
        auth_views.PasswordChangeDoneView.as_view(
            template_name="registration/password_change_done.html",
        ),
        name="password_change_done",
    ),
    # Запрос на восстановление пароля.
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            form_class=PasswordResetForm,
            template_name="registration/password_reset_form.html",
            email_template_name="registration/password_reset_email.html",
            subject_template_name="registration/password_reset_subject.txt",
            success_url=reverse_lazy("users:password_reset_done"),
        ),
        name="password_reset",
    ),
    # Подтверждение отправки письма.
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    # Форма установки нового пароля по ссылке из письма.
    path(
        "password-reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            form_class=SetPasswordForm,
            template_name="registration/password_reset_confirm.html",
            success_url=reverse_lazy("users:password_reset_complete"),
        ),
        name="password_reset_confirm",
    ),
    # Подтверждение успешного восстановления пароля.
    path(
        "password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="registration/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),
    # Регистрация нового пользователя.
    path(
        "register/",
        views.RegisterView.as_view(),
        name="register",
    ),
    # Страница успешной регистрации.
    path(
        "register-done/",
        views.RegisterDoneView.as_view(),
        name="register_done",
    ),
    # Просмотр и редактирование профиля пользователя.
    path(
        "profile/",
        views.ProfileUpdateView.as_view(),
        name="profile",
    ),
]
