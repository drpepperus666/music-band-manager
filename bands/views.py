"""Страницы групп: ORM (ПР9–ПР11), деталка на CBV (ПР13)."""

from datetime import date, datetime

from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.generic import DetailView

from bandly.utils import DataMixin
from bands.models import Band
from rehearsals.models import Rehearsal

from .forms import BandImageForm


def band_list(request):
    """Список групп из ORM с поиском по названию/инструменту."""
    query = request.GET.get("q", "").strip()
    bands_list = Band.objects.order_by("name")
    if query:
        bands_list = bands_list.filter(
            Q(name__icontains=query)
            | Q(required_instrument__icontains=query)
        )
    context = {
        "bands": bands_list,
        "query": query,
    }
    return render(request, "bands/band_list.html", context)


class BandDetailView(DataMixin, DetailView):
    """Страница группы: данные, фото, доступность на сегодня."""

    # Модель, объект которой необходимо получить.
    model = Band
    # Шаблон подробной информации о группе.
    template_name = "bands/band_detail.html"
    # Имя переменной объекта в шаблоне.
    context_object_name = "band"
    # Поле модели и параметр URL со строковым идентификатором.
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_context_data(self, **kwargs):
        """Участники, доступность, форма фото, заголовок вкладки."""
        context = super().get_context_data(**kwargs)
        band = self.object
        context["members_count"] = band.members.count()
        busy = band.rehearsals.active().filter(
            rehearsal_date=date.today(),
        ).exists()
        context["available"] = not busy
        if "photo_form" not in context:
            context["photo_form"] = BandImageForm(instance=band)
        # Заголовок формируется динамически — с названием группы.
        return self.get_mixin_context(
            context,
            title=f"Группа: {band.name}",
        )

    def post(self, request, *args, **kwargs):
        """Загрузка фото группы (логика ПР11 без изменений)."""
        self.object = self.get_object()
        photo_form = BandImageForm(
            request.POST,
            request.FILES,
            instance=self.object,
        )
        if photo_form.is_valid():
            photo_form.save()
            return redirect("bands:detail", slug=self.object.slug)
        context = self.get_context_data(photo_form=photo_form)
        return self.render_to_response(context)


def available_bands(request):
    """Поиск свободных групп на выбранную дату через ORM."""
    booking_date = request.GET.get("date", "").strip()
    bands_list = []
    error = None
    if booking_date:
        try:
            selected_date = datetime.strptime(
                booking_date,
                "%Y-%m-%d",
            ).date()
        except ValueError:
            error = "Укажите корректную дату."
        else:
            if selected_date < date.today():
                error = (
                    "Дата уже прошла. Выберите сегодняшнюю или будущую дату."
                )
            else:
                busy_ids = (
                    Rehearsal.objects.active()
                    .for_date(selected_date)
                    .values_list("band_id", flat=True)
                )
                bands_list = Band.objects.exclude(
                    pk__in=busy_ids,
                ).order_by("name")
    return render(
        request,
        "bands/available.html",
        {
            "bands": bands_list,
            "booking_date": booking_date,
            "error": error,
        },
    )
