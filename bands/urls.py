from django.urls import path

from . import views

app_name = "bands"

urlpatterns = [
    path("", views.band_list, name="list"),
    path("available/", views.available_bands, name="available"),
    path("<slug:slug>/", views.BandDetailView.as_view(), name="detail"),
]
