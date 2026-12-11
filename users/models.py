"""Модель пользователя Bandly (ПР14)."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Учётная запись пользователя с именем для отображения."""

    # Дополнительное поле с именем пользователя.
    name = models.CharField(
        max_length=150,
        verbose_name="Имя для отображения",
    )

    # Поля email и username, пароль и другие механизмы
    # аутентификации наследуются от AbstractUser.
    REQUIRED_FIELDS = ["email", "name"]

    def __str__(self):
        # Возвращаем имя пользователя для отображения в интерфейсе.
        return self.name or self.username

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
