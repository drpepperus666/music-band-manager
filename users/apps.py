"""Конфигурация приложения users (ПР14)."""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Приложение пользователей Bandly."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "users"
    verbose_name = "Пользователи"
