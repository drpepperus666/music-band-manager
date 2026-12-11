"""Тесты представлений приложения homepage."""

from django.urls import reverse

INDEX_TEMPLATE = "homepage/index.html"
NOT_FOUND_TEMPLATE = "homepage/404.html"


def template_names(response):
    """Возвращает имена шаблонов, использованных для ответа."""
    return [template.name for template in response.templates]


def test_homepage_opens(client, db):
    """Проверяет успешное открытие главной страницы."""
    response = client.get("/")
    assert response.status_code == 200
    assert INDEX_TEMPLATE in template_names(response)


def test_homepage_uses_template_view(client, db):
    """Проверяет, что главная страница обрабатывается классом."""
    response = client.get(reverse("homepage:index"))
    assert response.resolver_match.func.__name__ == "view"


def test_homepage_shows_bands_count(client, db, band):
    """Проверяет передачу числа групп через контекстный процессор."""
    response = client.get("/")
    assert response.context["bands_count"] == 1
    assert "Групп на сцене" in response.content.decode()


def test_unknown_page_shows_custom_404(client, db):
    """Проверяет собственную страницу ошибки 404."""
    response = client.get("/no-such-page/")
    assert response.status_code == 404
    assert NOT_FOUND_TEMPLATE in template_names(response)
