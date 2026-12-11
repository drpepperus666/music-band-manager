"""Контекстный процессор users: признак менеджера (ПР14)."""


def navigation_context(request):
    """Переменные навигации, доступные во всех шаблонах."""
    return {
        "is_manager": request.user.is_authenticated
        and request.user.has_perm("rehearsals.cancel_rehearsal"),
    }
