"""Тесты модели Band приложения bands."""

from members.models import Member

from bands.models import Band


def test_band_creation(band):
    """Проверяет сохранение группы и значения полей."""
    assert band.pk is not None
    assert band.name == "Тестовая группа"
    assert band.required_instrument == "Гитара"
    assert band.is_active is True
    assert band.slug == f"testovaia-gruppa-{band.pk}"


def test_band_str(band):
    """Проверяет строковое представление группы."""
    assert str(band) == "Тестовая группа"


def test_band_absolute_url(band):
    """Проверяет адрес страницы группы по slug."""
    assert band.get_absolute_url() == f"/bands/{band.slug}/"


def test_band_members_relation(band):
    """Проверяет связь группы с участниками."""
    Member.objects.create(band=band, instrument="Гитара", experience_years=3)
    Member.objects.create(band=band, instrument="Барабаны", experience_years=1)
    assert band.members.count() == 2
    assert band.members.filter(instrument="Гитара").exists()


def test_bands_are_ordered_by_name(db):
    """Проверяет сортировку групп по названию."""
    first = Band.objects.create(
        name="A-группа",
        foundation_date="2020-01-01",
        required_instrument="Гитара",
    )
    second = Band.objects.create(
        name="Б-группа",
        foundation_date="2020-01-01",
        required_instrument="Гитара",
    )
    assert list(Band.objects.all()) == [first, second]


def test_band_image_is_optional(band):
    """Проверяет, что фото группы необязательно."""
    assert band.image.name in ("", None)
