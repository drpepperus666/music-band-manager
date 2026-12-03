from django.urls import path

from . import views

app_name = "rehearsals"

urlpatterns = [
    path("", views.RehearsalListView.as_view(), name="list"),
    path("create/", views.RehearsalCreateView.as_view(), name="create"),
    path("statistics/", views.statistics, name="statistics"),
    path(
        "<int:rehearsal_id>/edit/",
        views.RehearsalUpdateView.as_view(),
        name="update",
    ),
    path(
        "<int:rehearsal_id>/cancel/",
        views.rehearsal_cancel,
        name="cancel",
    ),
    path(
        "<int:rehearsal_id>/",
        views.RehearsalDetailView.as_view(),
        name="detail",
    ),
]
