"""Формы users: вход, регистрация и профиль (ПР14)."""

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm as AuthPasswordChangeForm,
    PasswordResetForm as AuthPasswordResetForm,
    SetPasswordForm as AuthSetPasswordForm,
    UserCreationForm,
)

from .models import User


class LoginForm(AuthenticationForm):
    """Форма входа, унаследованная от AuthenticationForm."""

    error_messages = {
        "invalid_login": "Неверное имя пользователя или пароль.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Имя пользователя"
        self.fields["password"].label = "Пароль"
        self.fields["username"].widget.attrs["class"] = "form-control"
        self.fields["password"].widget.attrs["class"] = "form-control"


class StyledFormMixin:
    """Оформление полей встроенных форм Django под стиль сайта."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class PasswordChangeForm(StyledFormMixin, AuthPasswordChangeForm):
    """Смена пароля авторизованным пользователем."""


class PasswordResetForm(StyledFormMixin, AuthPasswordResetForm):
    """Запрос письма для восстановления пароля."""


class SetPasswordForm(StyledFormMixin, AuthSetPasswordForm):
    """Установка нового пароля по ссылке из письма."""


class CustomUserCreationForm(UserCreationForm):
    """Форма регистрации нового пользователя."""

    # Поле электронной почты делаем обязательным,
    # поскольку оно понадобится для восстановления пароля.
    username = forms.CharField(
        label="Логин",
        widget=forms.TextInput(
            attrs={"class": "form-control", "autocomplete": "off"}
        ),
    )
    name = forms.CharField(
        label="Имя для отображения",
        widget=forms.TextInput(
            attrs={"class": "form-control", "autocomplete": "off"}
        ),
    )
    email = forms.EmailField(
        required=True,
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = User
        fields = ("username", "name", "email")

    # Определяем порядок отображения полей формы.
    field_order = ["username", "name", "email", "password1", "password2"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Поля пароля добавлены базовым классом UserCreationForm.
        self.fields["password1"].widget.attrs["class"] = "form-control"
        self.fields["password2"].widget.attrs["class"] = "form-control"

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Пользователь с таким адресом электронной почты "
                "уже зарегистрирован."
            )
        return email


class UserProfileForm(forms.ModelForm):
    """Форма редактирования данных профиля."""

    class Meta:
        model = User
        fields = ("name", "email")
        labels = {
            "name": "Имя для отображения",
            "email": "Электронная почта",
        }
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "form-control", "autocomplete": "off"}
            ),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }
