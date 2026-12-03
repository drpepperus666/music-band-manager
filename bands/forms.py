"""Формы bands: загрузка фото группы (ПР11)."""

from django import forms
from django.core.files.uploadedfile import UploadedFile

from .models import Band

MAX_IMAGE_SIZE = 5 * 1024 * 1024


class BandImageForm(forms.ModelForm):
    """Загрузка фотографии группы."""

    class Meta:
        model = Band
        fields = ["image"]
        labels = {
            "image": "Фото группы",
        }
        help_texts = {
            "image": "Загрузите фотографию группы (до 5 МБ).",
        }
        widgets = {
            "image": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if isinstance(image, UploadedFile) and image.size > MAX_IMAGE_SIZE:
            raise forms.ValidationError(
                "Размер файла не должен превышать 5 МБ."
            )
        return image
