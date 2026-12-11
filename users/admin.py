"""Административная панель users: учётные записи Bandly (ПР14)."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from rehearsals.models import Rehearsal

from .models import User


class UserAdminCreationForm(AdminUserCreationForm):
    """Создание пользователя в административной панели."""

    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("username", "name", "email")


class UserAdminChangeForm(UserChangeForm):
    """Изменение данных пользователя в административной панели."""

    class Meta(UserChangeForm.Meta):
        model = User


class RehearsalInline(admin.TabularInline):
    """Репетиции пользователя на странице учётной записи."""

    model = Rehearsal
    fields = ("band", "rehearsal_date", "participants", "status")
    extra = 0
    can_delete = False


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Управление учётными записями с полем name."""

    list_display = (
        "id",
        "username",
        "name",
        "email",
        "is_staff",
        "is_active",
    )

    list_display_links = ("id", "name")

    search_fields = ("username", "name", "email")
    ordering = ("name",)
    list_per_page = 20

    # Формы привязаны к пользовательской модели users.User.
    add_form = UserAdminCreationForm
    form = UserAdminChangeForm

    inlines = (RehearsalInline,)

    fieldsets = UserAdmin.fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": ("name",),
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": ("name", "email"),
            },
        ),
    )
