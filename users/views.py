"""Представления users: регистрация и профиль (ПР14)."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from .forms import CustomUserCreationForm, UserProfileForm
from .models import User


class RegisterView(CreateView):
    """Регистрация нового пользователя."""

    # Форма создания пользователя.
    form_class = CustomUserCreationForm

    # Шаблон страницы регистрации.
    template_name = "registration/register.html"

    # После успешной регистрации переходим на страницу подтверждения.
    success_url = reverse_lazy("users:register_done")


class RegisterDoneView(TemplateView):
    """Страница успешной регистрации."""

    template_name = "registration/register_done.html"


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Просмотр и редактирование профиля текущего пользователя."""

    # Модель пользователя.
    model = User

    # Форма редактирования профиля.
    form_class = UserProfileForm

    # Шаблон страницы профиля.
    template_name = "registration/profile.html"

    # После сохранения остаёмся на странице профиля.
    success_url = reverse_lazy("users:profile")

    # Возвращаем профиль текущего авторизованного пользователя.
    def get_object(self, queryset=None):
        return self.request.user

    def get_context_data(self, **kwargs):
        """Заголовок страницы профиля."""
        context = super().get_context_data(**kwargs)
        context["title"] = "Мой профиль"
        return context
