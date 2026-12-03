"""Главная страница (ПР6 шаблоны, ПР13 TemplateView)."""

from django.shortcuts import render
from django.views.generic import TemplateView


class HomePageView(TemplateView):
    """Главная страница из шаблона."""

    template_name = "homepage/index.html"


def page_not_found(request, exception):
    """Собственная страница ошибки 404 из шаблона."""
    return render(request, "homepage/404.html", status=404)


def server_error(request):
    """Собственная страница ошибки 500 из шаблона."""
    return render(request, "homepage/500.html", status=500)
