"""Корневая маршрутизация Bandly (ПР5, ПР10 DDT, ПР11 media, ПР14 users)."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("bands/", include("bands.urls")),
    path("rehearsals/", include("rehearsals.urls")),
    path("users/", include("users.urls")),
]

if settings.DEBUG:
    urlpatterns += [
        path("__debug__/", include("debug_toolbar.urls")),
    ]
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

handler404 = "homepage.views.page_not_found"
handler500 = "homepage.views.server_error"
