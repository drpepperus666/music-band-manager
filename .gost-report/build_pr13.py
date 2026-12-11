"""Отчет ПР13: классы представлений CBV в проекте Bandly.

Проект: система организации музыкальных групп. Помещению Room
из методички соответствует группа Band, бронированию Booking
соответствует репетиция Rehearsal. Предмет отчета: перевод
представлений на классы TemplateView, ListView, DetailView,
CreateView и UpdateView, постраничный вывод, дополнительный
контекст, примесь DataMixin, сохранение параметров через querystring.
"""

from common import content, figure, finalize, make_report

r = make_report(13, "Классы представлений CBV")

TOC = [
    (1, "Введение"),
    (1, "1 Выполнение работы"),
    (2, "1.1 Тема и цель работы"),
    (2, "1.2 Выполненные материалы Яндекс Практикума"),
    (2, "1.3 Классы представлений"),
    (2, "1.4 Список репетиций на ListView"),
    (2, "1.5 Постраничный вывод"),
    (2, "1.6 Дополнительный контекст"),
    (2, "1.7 Карточки репетиции и группы на DetailView"),
    (2, "1.8 Формы создания и редактирования"),
    (2, "1.9 Главная страница на TemplateView"),
    (2, "1.10 Примесь DataMixin"),
    (2, "1.11 Заголовки вкладок в базовом шаблоне"),
    (2, "1.12 Проверка пользовательских сценариев"),
    (2, "1.13 Проверка и тесты"),
    (2, "1.14 Контрольная точка Git"),
    (2, "1.15 Выводы по результатам работы"),
    (1, "Заключение"),
    (1, "Список использованных источников"),
]
content(r, 13, TOC)

r.h1("Введение", center=True)
r.text(
    "Цель работы: перевести представления проекта Bandly с функций "
    "на классы, настроить постраничный вывод, передачу "
    "дополнительного контекста и общую примесь, сохранив поведение "
    "ПР11. Проект Bandly решает задачу организации музыкальных групп. "
    "Помещению Room из методички соответствует группа Band, "
    "бронированию Booking соответствует репетиция Rehearsal. "
    "Приложения называются bands, members, rehearsals и homepage, "
    "пакет конфигурации называется bandly. Маршруты прежние: "
    "репетиции живут по адресу /rehearsals/, группы по адресу /bands/, "
    "главная по адресу /. Исходное состояние: проект ПР11 с формами "
    "RehearsalFilterForm и RehearsalForm, менеджером RehearsalQuerySet, "
    "ручной пагинацией через Paginator и функциональными "
    "представлениями. В работе представления списка, карточки, "
    "создания и редактирования репетиций, карточки группы и главной "
    "страницы заменяются классами ListView, DetailView, CreateView, "
    "UpdateView и TemplateView, общая логика заголовков и пагинации "
    "выносится в примесь DataMixin."
)

r.h1("1 Выполнение работы")

r.h2("1.1 Тема и цель работы")
r.text(
    "Тема: классы представлений CBV. Цель: освоить классы представлений "
    "Django и применить их к репетициям и группам проекта: перевести "
    "функциональные представления на классы, включить постраничный "
    "вывод списка, передавать в шаблоны дополнительные данные и вынести "
    "повторяющиеся настройки в примесь. Ограничение: архитектура "
    "проекта, модели, формы, маршруты и правила предметной области "
    "ПР9 и ПР11 не меняются."
)

r.h2("1.2 Выполненные материалы Яндекс Практикума")
r.text(
    "Раздел «Представления: расширенные возможности» курса "
    "«Бэкенд-разработка» охватывает четыре темы, перечисленные "
    "в таблице 1. Учебные проекты Практикума в отчет не переносились, "
    "приемы применены к приложениям rehearsals, bands и homepage."
)
t1 = r.table(
    [
        ["Тема раздела", "Изученный материал", "Применение в проекте"],
        [
            "Постраничный вывод информации",
            "Пагинатор, объект страницы, атрибут paginate_by",
            "Список репетиций, по 5 на странице",
        ],
        [
            "CBV: классы вместо функций",
            "Метод as_view, атрибуты model и template_name",
            "Все шесть классов представлений",
        ],
        [
            "Отдельный объект, класс DetailView",
            "pk_url_kwarg, slug_field, get_queryset",
            "Карточка репетиции по rehearsal_id, карточка группы по slug",
        ],
        [
            "Статичные страницы, класс TemplateView",
            "Атрибут template_name",
            "Главная страница без логики выборки",
        ],
    ],
    "Материалы Яндекс Практикума",
)
r.text(f"Состав раздела приведен {r.ref.in_table(t1)}.")

r.h2("1.3 Классы представлений")
r.text(
    "Методичка описывает проект Roomly с приложениями bookings, rooms "
    "и homepage и моделями Booking, Room и User. Проект Bandly "
    "использует другие имена при той же структуре: приложение bands "
    "вместо rooms, модель Band вместо Room, Rehearsal вместо Booking, "
    "пакет bandly вместо roomly. Имена маршрутов и переменные контекста "
    "сохранены, поэтому шаблоны менялись точечно. Распределение "
    "классов по страницам дано в таблице 2."
)
t2 = r.table(
    [
        ["Класс", "Файл", "Страница"],
        ["TemplateView", "homepage/views.py", "Главная страница"],
        ["ListView", "rehearsals/views.py", "Список репетиций"],
        ["DetailView", "rehearsals/views.py", "Карточка репетиции"],
        ["CreateView", "rehearsals/views.py", "Создание репетиции"],
        ["UpdateView", "rehearsals/views.py", "Редактирование репетиции"],
        ["DetailView", "bands/views.py", "Карточка группы"],
    ],
    "Классы представлений в проекте",
)
r.text(f"Назначение классов приведено {r.ref.in_table(t2)}.")
lst_routes = r.listing(
    "path(\"\", views.RehearsalListView.as_view(), name=\"list\"),\n"
    "path(\"create/\", views.RehearsalCreateView.as_view(), name=\"create\"),\n"
    "path(\n"
    "    \"<int:rehearsal_id>/edit/\",\n"
    "    views.RehearsalUpdateView.as_view(),\n"
    "    name=\"update\",\n"
    "),\n"
    "path(\n"
    "    \"<int:rehearsal_id>/\",\n"
    "    views.RehearsalDetailView.as_view(),\n"
    "    name=\"detail\",\n"
    "),",
    "Подключение классовых представлений в rehearsals/urls.py",
)
r.text(
    f"Подключение показано {r.ref.on_listing(lst_routes)}. Метод as_view "
    "превращает класс в обработчик запроса, имена маршрутов не менялись. "
    "Отмена репетиции и статистика остались функциональными: отмена "
    "выполняется только методом POST и меняет статус, а шаблон "
    "статистики не менялся."
)

r.h2("1.4 Список репетиций на ListView")
r.text(
    "Функциональное представление списка заменено классом "
    "RehearsalListView со строкой наследования DataMixin, ListView. "
    "Заданы атрибуты model, template_name и context_object_name: модель "
    "Rehearsal, шаблон rehearsals/rehearsal_list.html и переменная "
    "rehearsals. Выборка строится в get_queryset: только активные "
    "репетиции через Rehearsal.objects.active(), фильтры по дате, "
    "группе и поисковой строке из RehearsalFilterForm, сортировка "
    "по белому списку полей, аннотация band_name через F, проекция "
    "values с полями id, rehearsal_date, participants, status "
    "и band_name, стабильная досортировка по id."
)
fig_list = figure(r, "pr13_list.jpg", "Список репетиций с навигацией по страницам")
r.text(
    "Для проверки пагинации в базу рабочего дерева добавлены семь "
    "репетиций, всего в списке восемь записей. Шаблон списка выводит "
    "заголовок и описание из примеси, форму фильтра, счетчик записей "
    "и блок навигации. Первая страница списка показана "
    f"{r.ref.on_figure(fig_list)}."
)

r.h2("1.5 Постраничный вывод")
r.text(
    "Ручной Paginator из функционального представления удален. "
    "Пагинация включена атрибутом paginate_by со значением 5 в примеси "
    "DataMixin: Django сам делит результат get_queryset на страницы и "
    "передает в шаблон page_obj, paginator и is_paginated. Ссылки "
    "навигации строит тег querystring, поэтому выбранные фильтры "
    "и сортировка не сбрасываются при переходе между страницами."
)
lst_qs = r.listing(
    "<a class=\"page-link\" "
    "href=\"{% querystring page=page_obj.next_page_number %}\">Далее</a>",
    "Ссылка навигации с сохранением параметров",
)
fig_pages = figure(
    r, "pr13_pagination.jpg", "Вторая страница списка с сохраненной сортировкой"
)
r.text(
    f"Шаблон ссылки показан {r.ref.on_listing(lst_qs)}. На второй "
    "странице с сортировкой по группе открылись три записи, а ссылки "
    "навигации сохранили параметр sort со значением band. Вторая "
    "страница показана "
    f"{r.ref.on_figure(fig_pages)}. Неверный номер страницы в адресе "
    "(номер страницы abc или 999) дает ответ 404 средствами пагинатора "
    "ListView (подраздел 1.12)."
)

r.h2("1.6 Дополнительный контекст")
r.text(
    "Статические данные передаются через атрибут extra_context: "
    "заголовок title из title_page и описание страницы "
    "page_description. Динамические данные добавляются в "
    "get_context_data после вызова super: форма фильтра form, текст "
    "ошибки error при неверных параметрах и счетчик total_rehearsals. "
    "Счетчик считается повторным вызовом get_queryset с наложенными "
    "фильтрами, поэтому не зависит от страницы. На снимке списка "
    "счетчик показывает восемь записей при пяти строках на странице."
)

r.h2("1.7 Карточки репетиции и группы на DetailView")
r.text(
    "Карточка репетиции переведена на RehearsalDetailView: модель "
    "Rehearsal, шаблон rehearsals/rehearsal_detail.html, переменная "
    "rehearsal, параметр адреса rehearsal_id задан атрибутом "
    "pk_url_kwarg, в get_queryset выполнен select_related по группе. "
    "Несуществующий идентификатор дает ответ 404 средствами DetailView "
    "без ручного get_object_or_404. Карточка группы переведена на "
    "BandDetailView: модель Band, поиск по slug через атрибуты "
    "slug_field и slug_url_kwarg. В get_context_data карточки группы "
    "добавляются число участников, доступность группы на сегодня и "
    "форма загрузки фото, а метод post сохраняет фото, как в ПР11."
)
fig_detail = figure(r, "pr13_detail.jpg", "Карточка репетиции")
fig_band = figure(r, "pr13_band_detail.jpg", "Карточка группы с формой загрузки фото")
r.text(
    f"Карточка репетиции показана {r.ref.on_figure(fig_detail)}, "
    f"карточка группы показана {r.ref.on_figure(fig_band)}."
)

r.h2("1.8 Формы создания и редактирования")
r.text(
    "Создание переведено на RehearsalCreateView, редактирование "
    "на RehearsalUpdateView. Оба класса используют форму RehearsalForm "
    "из ПР11 и общий шаблон rehearsals/rehearsal_form.html, после "
    "успеха перенаправляют на список через success_url. Проверки "
    "прошлой даты и занятости группы остались в форме, поэтому метод "
    "form_valid не переопределялся. У класса создания метод get_initial "
    "подставляет текущую дату. У класса редактирования get_queryset "
    "возвращает только активные репетиции, поэтому отмененная или "
    "несуществующая запись дает ответ 404."
)
fig_create = figure(r, "pr13_create.jpg", "Форма создания репетиции")
fig_past = figure(r, "pr13_create_error.jpg", "Ошибка прошедшей даты в форме создания")
fig_busy = figure(r, "pr13_create_busy.jpg", "Ошибка занятой группы в форме создания")
fig_edit = figure(r, "pr13_edit.jpg", "Форма редактирования репетиции")
r.text(
    f"Форма создания показана {r.ref.on_figure(fig_create)}, ошибка "
    f"прошлой даты показана {r.ref.on_figure(fig_past)}, ошибка "
    f"занятой группы показана {r.ref.on_figure(fig_busy)}, форма "
    f"редактирования показана {r.ref.on_figure(fig_edit)}."
)

r.h2("1.9 Главная страница на TemplateView")
r.text(
    "Функция главной страницы заменена классом HomePageView в "
    "homepage/views.py: атрибут template_name указывает на "
    "homepage/index.html, метод render не вызывается вручную. Маршрут "
    "переведен на as_view без смены имени index, внешний вид страницы "
    "не изменился."
)
fig_index = figure(r, "pr13_index.jpg", "Главная страница проекта")
r.text(f"Главная страница показана {r.ref.on_figure(fig_index)}.")

r.h2("1.10 Примесь DataMixin")
r.text(
    "Повторяющиеся настройки вынесены в примесь DataMixin в файле "
    "bandly/utils.py по методичке 5.1.7.1: title_page, paginate_by, "
    "extra_context, перенос заголовка в extra_context в конструкторе "
    "и метод get_mixin_context для динамических заголовков. Примесь "
    "стоит первой в списке наследования каждого классового "
    "представления, поэтому ее атрибуты разрешаются раньше атрибутов "
    "ListView и DetailView."
)
lst_mixin = r.listing(
    "class DataMixin:\n"
    "    title_page = None\n"
    "    paginate_by = 5\n"
    "    extra_context = {}\n"
    "\n"
    "    def __init__(self, *args, **kwargs):\n"
    "        super().__init__(*args, **kwargs)\n"
    "        if self.title_page:\n"
    "            self.extra_context[\"title\"] = self.title_page\n"
    "\n"
    "    def get_mixin_context(self, context, **kwargs):\n"
    "        if self.title_page:\n"
    "            context[\"title\"] = self.title_page\n"
    "        context.update(kwargs)\n"
    "        return context",
    "Примесь DataMixin по методичке",
)
r.text(
    f"Текст примеси приведен {r.ref.on_listing(lst_mixin)}. Класс списка "
    "задает title_page и свой словарь extra_context с описанием, "
    "карточки репетиции и группы формируют заголовок динамически "
    "через get_mixin_context с номером репетиции и названием группы, "
    "формы создания и редактирования задают только title_page."
)

r.h2("1.11 Заголовки вкладок в базовом шаблоне")
r.text(
    "Тег title в templates/base.html берет значение переменной title "
    "и добавляет название проекта. Переопределения блока title удалены "
    "из шаблонов списка, карточки, формы и карточки группы, поэтому "
    "пустой тег title больше не остается."
)
lst_title = r.listing(
    "<title>{% block title %}{% if title %}{{ title }} – Bandly"
    "{% else %}Bandly{% endif %}{% endblock %}</title>",
    "Тег title базового шаблона",
)
fig_titles = figure(r, "pr13_titles.png", "Заголовки страниц, сформированные примесью")
r.text(
    f"Шаблон тега приведен {r.ref.on_listing(lst_title)}. "
    f"Заголовки показаны {r.ref.on_figure(fig_titles)}: для каждой "
    "страницы сверху снята шапка сайта, снизу подписаны адрес страницы "
    "и значение тега title, полученное из браузера."
)

r.h2("1.12 Проверка пользовательских сценариев")
r.text(
    "Сценарии 6.1 методички проверены 12.12.2026 на коммите 1cce9fa "
    "в отдельном рабочем дереве (git worktree). Страницы открыты "
    "в браузере на сервере разработки, ответы на запросы сверены "
    "скриптом через тестовый клиент Django; изменения базы скриптом "
    "откатываются. Результаты сведены в таблицу 3."
)
t3 = r.table(
    [
        ["Сценарий", "Ожидаемый результат", "Факт"],
        ["1. Главная страница", "Шаблон index без ошибок", "Пройдено, ответ 200"],
        ["2. Список репетиций", "Активные записи через ListView", "Пройдено, восемь записей, пять на первой странице"],
        ["3. Постраничный вывод", "Не более 5 на странице, навигация", "Пройдено, на второй странице три записи"],
        ["4. Фильтр и сортировка", "Выборка по дате и группе, порядок строк", "Пройдено, sort=band меняет порядок строк"],
        ["5. Фильтры при переходе", "Параметры сохранены в ссылках страниц", "Пройдено, ссылки несут sort=band"],
        ["6. Карточка репетиции", "Детали через DetailView", "Пройдено, /rehearsals/3/ дает 200, /rehearsals/999/ дает 404"],
        ["7. Создание репетиции", "Новая запись, владелец равен авторизованному пользователю", "Создание пройдено тестом test_create_redirects_and_saves_active; назначение владельца не применялось, системы пользователей в ПР13 не было"],
        ["8. Прошедшая дата и занятая группа", "Ошибки формы без сохранения", "Пройдено, «Нельзя указать прошедшую дату.», «Эта группа уже занята на выбранную дату.»"],
        ["9. Заголовки страниц", "Заголовки от примеси", "Пройдено, заголовки «Список репетиций», «Репетиция № 3», «Создание репетиции», «Редактирование репетиции», «Группа: The Beatles», каждый с суффиксом Bandly"],
        ["10. Редактирование", "Сохранение изменений", "Пройдено, запрос даёт 302, дата и число участников изменились, прошедшая дата отклоняется"],
        ["11. Отмена репетиции", "Статус cancelled, запись скрыта из активных", "Пройдено, POST даёт 302 и статус cancelled, повторная отмена 404, GET 405"],
        ["Неверный номер страницы", "Ответ 404", "Пройдено, page=abc и page=999 дают 404"],
    ],
    "Пользовательские сценарии 6.1: все пройдены",
)
fig_scenarios = figure(r, "pr13_scenarios.png", "Ответы на запросы сценариев через тестовый клиент")
r.text(
    f"Результаты приведены {r.ref.in_table(t3)}, вывод скрипта "
    f"показан {r.ref.on_figure(fig_scenarios)}: 13 запросов из 13 "
    "дают ожидаемые коды."
)

r.h2("1.13 Проверка и тесты")
r.text(
    "Проверки выполнены 12.12.2026 в отдельном рабочем дереве "
    "на коммите 9ff5fd8 из корня проекта. Команда python manage.py "
    "check отвечает System check identified no issues (0 silenced). "
    "Команда python manage.py makemigrations --check --dry-run "
    "отвечает No changes detected. Команда pytest -q дает 47 passed "
    "(тесты консольного слоя ПР3). Штатный раннер python manage.py "
    "test дает Ran 17 tests, OK (тесты форм и представлений ПР11). "
    "Проверка flake8 . не выводит замечаний, код возврата 0."
)
t4 = r.table(
    [
        ["Проверка", "Ожидание", "Факт"],
        ["manage.py check", "Без замечаний", "Пройдено, no issues (0 silenced)"],
        ["makemigrations --check --dry-run", "Новых миграций нет", "Пройдено, No changes detected"],
        ["pytest -q", "Тесты консольного слоя проходят", "Пройдено, 47 passed"],
        ["manage.py test", "Тесты форм и представлений проходят", "Пройдено, Ran 17 tests, OK"],
        ["flake8 .", "Чисто", "Пройдено, код возврата 0"],
    ],
    "Проверки качества: все пройдены",
)
fig_term = figure(r, "pr13_terminal.png", "Вывод команд проверки в терминале")
r.text(
    f"Перечень проверок приведен {r.ref.in_table(t4)}, вывод "
    f"терминала показан {r.ref.on_figure(fig_term)}."
)

r.h2("1.14 Контрольная точка Git")
r.text(
    "Код ПР13 зафиксирован коммитом 1cce9fa с сообщением «PR13: "
    "классовые представления, пагинация, DataMixin»: представления "
    "и маршруты приложений homepage, bands и rehearsals, файл "
    "bandly/utils.py, шаблоны и README.md. Отчет в формате Markdown "
    "зафиксирован коммитом 9ff5fd8 с сообщением «PR13: отчет по "
    "структуре 7.4». Автор обоих коммитов drpepperus666, как и во всей "
    "истории репозитория. Настоящий отчет, рисунки и скрипт сборки "
    "добавляются следом отдельным коммитом."
)
fig_git = figure(r, "pr13_git.png", "Коммиты ПР13 и состав коммита с кодом")
r.text(f"История коммитов показана {r.ref.on_figure(fig_git)}.")

r.h2("1.15 Выводы по результатам работы")
r.text(
    "Перевод представлений на классы выполнен: главная страница "
    "работает на TemplateView, список репетиций на ListView "
    "с пагинацией по пять записей, карточки репетиции и группы "
    "на DetailView, создание и редактирование на CreateView и "
    "UpdateView. Заголовки, пагинация и дополнительный контекст "
    "настроены через примесь DataMixin, параметры фильтрации "
    "сохраняются в ссылках навигации тегом querystring. Все 11 "
    "сценариев 6.1 пройдены, check без замечаний, 47 и 17 тестов "
    "проходят, flake8 чист. Назначение владельца через request.user "
    "не применялось: поле владельца появилось в проекте только "
    "в ПР14."
)

r.h1("Заключение", center=True)
r.text(
    "Работа выполнена. Представления Bandly переведены на классовые, "
    "постраничный вывод включен атрибутом paginate_by в примеси "
    "DataMixin, дополнительный контекст передается через extra_context "
    "и get_context_data, заголовки вкладок формирует примесь. "
    "Формы, модели и маршруты ПР9 и ПР11 сохранены, проверки check, "
    "pytest, manage.py test и flake8 пройдены, код зафиксирован "
    "коммитом 1cce9fa."
)

r.bib.add(
    "djangocbv",
    type="web",
    authors=["Django Software Foundation"],
    title="Django documentation: Class-based views",
    url="https://docs.djangoproject.com/en/5.2/topics/class-based-views/",
    accessed="12.12.2026",
)
r.bib.add(
    "djangogeneric",
    type="web",
    authors=["Django Software Foundation"],
    title="Django documentation: Built-in class-based generic views",
    url="https://docs.djangoproject.com/en/5.2/ref/class-based-views/",
    accessed="12.12.2026",
)
r.bib.add(
    "djangopagination",
    type="web",
    authors=["Django Software Foundation"],
    title="Django documentation: Pagination",
    url="https://docs.djangoproject.com/en/5.2/topics/pagination/",
    accessed="12.12.2026",
)
r.bib.add(
    "djangomixins",
    type="web",
    authors=["Django Software Foundation"],
    title="Django documentation: Mixins",
    url="https://docs.djangoproject.com/en/5.2/topics/class-based-views/mixins/",
    accessed="12.12.2026",
)
r.bib.add(
    "djangotags",
    type="web",
    authors=["Django Software Foundation"],
    title="Django documentation: Built-in template tags and filters",
    url="https://docs.djangoproject.com/en/5.2/ref/templates/builtins/",
    accessed="12.12.2026",
)
r.bib.add(
    "pytest",
    type="web",
    authors=["pytest developers"],
    title="pytest documentation",
    url="https://docs.pytest.org/en/stable/",
    accessed="12.12.2026",
)
r.bib.add(
    "praktikum",
    type="web",
    authors=["Яндекс Практикум"],
    title="Каталог курсов: Бэкенд-разработка",
    url="https://practicum.yandex.ru/catalog/backend-razrabotka/",
    accessed="12.12.2026",
)
r.text(
    "Классы представлений и их жизненный цикл описаны по руководству "
    f"Class-based views {r.bib.cite('djangocbv')}, встроенные классы "
    "списков, карточек и форм по руководству Built-in class-based "
    f"generic views {r.bib.cite('djangogeneric')}, пагинация "
    f"по руководству Pagination {r.bib.cite('djangopagination')}, "
    f"примеси по руководству Mixins {r.bib.cite('djangomixins')}, тег "
    "querystring по справочнику Built-in template tags and filters "
    f"{r.bib.cite('djangotags')}, запуск тестов по документации pytest "
    f"{r.bib.cite('pytest')}, состав курса по каталогу "
    f"Бэкенд-разработки {r.bib.cite('praktikum')}."
)
r.bib.references()

finalize(r, 13, "Практическое занятие № 13. Классы представлений CBV")
