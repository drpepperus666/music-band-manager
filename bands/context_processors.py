"""Контекстный процессор bands: общие данные для шаблонов (ПР10)."""

from django.conf import settings

from .models import Band


def band_context(request):
    """Название сайта и актуальное число групп."""
    bands_count = Band.objects.count()
    return {
        "site_name": settings.SITE_NAME,
        "bands_count": bands_count,
    }
