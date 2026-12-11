"""Страницы репетиций: CBV (ПР13), формы (ПР11), доступ (ПР14)."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

from bandly.utils import DataMixin
from bands.models import Band

from .forms import RehearsalFilterForm, RehearsalForm
from .models import Rehearsal

SORT_FIELDS = {
    "date": "rehearsal_date",
    "band": "band__name",
    "participants": "participants",
}


class RehearsalListView(DataMixin, LoginRequiredMixin, ListView):
    """Список доступных репетиций: фильтр, сортировка, пагинация.

    Обычный пользователь видит свои репетиции, менеджер с правом
    cancel_rehearsal видит репетиции всех пользователей.
    """

    # Модель, данные которой необходимо отображать.
    model = Rehearsal
    # Шаблон страницы со списком репетиций.
    template_name = "rehearsals/rehearsal_list.html"
    # Имя переменной со списком репетиций в шаблоне.
    context_object_name = "rehearsals"
    # Заголовок страницы формирует примесь DataMixin.
    # Число записей на странице задаёт примесь (paginate_by = 5).
    title_page = "Список репетиций"
    extra_context = {
        "page_description": "Просмотр и фильтрация активных репетиций",
    }

    def get_queryset(self):
        """Активные репетиции, доступные пользователю, с фильтрацией."""
        # Параметры фильтрации из GET-запроса.
        self.filter_form = RehearsalFilterForm(self.request.GET or None)
        # Проверяем форму один раз, результат сохраняем.
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        # Значения фильтров по умолчанию.
        self.booking_date = None
        self.band_id = None
        self.query = ""
        self.sort = "date"
        if self.filter_valid:
            self.booking_date = self.filter_form.cleaned_data.get("date")
            band = self.filter_form.cleaned_data.get("band")
            self.band_id = band.pk if band else None
            self.query = self.filter_form.cleaned_data.get("q") or ""
            self.sort = self.filter_form.cleaned_data.get("sort") or "date"
        # Выбираем только активные репетиции, доступные пользователю.
        rehearsals_data = Rehearsal.objects.active().for_user(
            self.request.user,
        )
        # Фильтрация только при корректных параметрах.
        if self.filter_valid:
            if self.booking_date:
                rehearsals_data = rehearsals_data.for_date(
                    self.booking_date,
                )
            if self.band_id:
                rehearsals_data = rehearsals_data.filter(
                    band_id=self.band_id,
                )
            if self.query:
                rehearsals_data = rehearsals_data.filter(
                    Q(band__name__icontains=self.query)
                    | Q(band__required_instrument__icontains=self.query),
                )
        # Поле сортировки из белого списка.
        sort_field = SORT_FIELDS.get(self.sort, "rehearsal_date")
        # Название группы, нужные поля, стабильный порядок.
        return (
            rehearsals_data.annotate(
                band_name=F("band__name"),
            )
            .values(
                "id",
                "rehearsal_date",
                "participants",
                "status",
                "band_name",
            )
            .order_by(sort_field, "id")
        )

    def get_context_data(self, **kwargs):
        """Форма фильтра, ошибка и общее число репетиций."""
        context = super().get_context_data(**kwargs)
        # Общее число записей с учётом фильтров (без среза страницы).
        context["total_rehearsals"] = self.get_queryset().count()
        context["form"] = self.filter_form
        if self.filter_form.is_bound and not self.filter_valid:
            context["error"] = (
                "Проверьте корректность параметров фильтрации."
            )
        else:
            context["error"] = None
        return context


class RehearsalDetailView(DataMixin, LoginRequiredMixin, DetailView):
    """Страница доступной репетиции, 404 если не найдена или чужая."""

    # Модель, объект которой необходимо получить.
    model = Rehearsal
    # Шаблон подробной информации о репетиции.
    template_name = "rehearsals/rehearsal_detail.html"
    # Имя переменной объекта в шаблоне.
    context_object_name = "rehearsal"
    # Имя параметра URL, содержащего первичный ключ.
    pk_url_kwarg = "rehearsal_id"

    def get_queryset(self):
        """Доступные репетиции с заранее загруженной группой."""
        return Rehearsal.objects.for_user(
            self.request.user,
        ).select_related("band")

    def get_context_data(self, **kwargs):
        """Заголовок вкладки с номером репетиции."""
        context = super().get_context_data(**kwargs)
        # Заголовок формируется динамически — с номером репетиции.
        return self.get_mixin_context(
            context,
            title=f"Репетиция № {self.object.pk}",
        )


class RehearsalCreateView(DataMixin, LoginRequiredMixin, CreateView):
    """Создание репетиции через RehearsalForm (ПР11, ПР14)."""

    # Модель, объект которой необходимо создать.
    model = Rehearsal
    # Форма создания репетиции (проверки внутри формы).
    form_class = RehearsalForm
    # Шаблон формы.
    template_name = "rehearsals/rehearsal_form.html"
    # Имя объекта в контексте шаблона.
    context_object_name = "rehearsal"
    # Адрес перенаправления после успешного создания.
    success_url = reverse_lazy("rehearsals:list")
    # Заголовок страницы формирует примесь DataMixin.
    title_page = "Создание репетиции"

    def form_valid(self, form):
        # Назначаем владельцем текущего авторизованного пользователя.
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_initial(self):
        """Начальное значение даты — сегодня (как в ПР11)."""
        return {"rehearsal_date": timezone.localdate()}


class RehearsalUpdateView(DataMixin, LoginRequiredMixin, UpdateView):
    """Редактирование своей активной репетиции через RehearsalForm."""

    # Модель редактируемого объекта.
    model = Rehearsal
    # Форма редактирования репетиции (проверки внутри формы).
    form_class = RehearsalForm
    # Шаблон формы.
    template_name = "rehearsals/rehearsal_form.html"
    # Имя объекта в контексте шаблона.
    context_object_name = "rehearsal"
    # Имя параметра URL с первичным ключом объекта.
    pk_url_kwarg = "rehearsal_id"
    # Адрес перенаправления после успешного изменения.
    success_url = reverse_lazy("rehearsals:list")
    # Заголовок страницы формирует примесь DataMixin.
    title_page = "Редактирование репетиции"

    def get_queryset(self):
        """Редактировать можно только свои активные репетиции."""
        # Право отмены даёт менеджеру просмотр и отмену чужих репетиций,
        # но не их редактирование.
        return Rehearsal.objects.active().filter(user=self.request.user)


@login_required
@require_POST
def rehearsal_cancel(request, rehearsal_id):
    """Отмена доступной активной репетиции (статус, без удаления)."""
    # Получаем только активную репетицию, доступную текущему пользователю.
    # Если запись не найдена, возвращаем ошибку 404.
    rehearsal = get_object_or_404(
        Rehearsal.objects.active().for_user(request.user),
        pk=rehearsal_id,
    )
    rehearsal.cancel()
    return redirect("rehearsals:list")


def statistics(request):
    """Статистика репетиций по статусам и по группам."""
    statistics_data = (
        Band.objects.annotate(
            rehearsals_count=Count(
                "rehearsals",
                filter=Q(
                    rehearsals__status=Rehearsal.Status.ACTIVE,
                ),
            ),
            band_name=F("name"),
            band_slug=F("slug"),
        )
        .values("band_name", "band_slug", "rehearsals_count")
        .order_by("-rehearsals_count")
    )
    totals = Rehearsal.objects.aggregate(
        total_rehearsals=Count("id"),
        active_count=Count(
            "id",
            filter=Q(status=Rehearsal.Status.ACTIVE),
        ),
        cancelled_count=Count(
            "id",
            filter=Q(status=Rehearsal.Status.CANCELLED),
        ),
        completed_count=Count(
            "id",
            filter=Q(status=Rehearsal.Status.COMPLETED),
        ),
    )
    avg_participants = (
        Rehearsal.objects.active().aggregate(
            avg_participants=Avg("participants"),
        )["avg_participants"]
    )
    return render(
        request,
        "rehearsals/statistics.html",
        {
            "statistics": statistics_data,
            "active_count": totals["active_count"],
            "avg_participants": avg_participants,
            "total_rehearsals": totals["total_rehearsals"],
            "cancelled_count": totals["cancelled_count"],
            "completed_count": totals["completed_count"],
        },
    )
