# Система организации музыкальных групп (ПР3 ООП + ПР5 Django + ПР6 шаблоны + ПР7 SQLite + ПР9 ORM + ПР10 Admin + ПР11 Forms + ПР13 CBV + ПР14 Users + ПР15 Tests)

Консольное приложение для управления музыкальным коллективом:
учет групп, оценка кандидатов, планирование репетиций,
управление бронированиями.

## Целевая аудитория

Музыканты, лидеры и основатели музыкальных групп,
а также менеджеры начинающих музыкальных коллективов.

## Предметная область

Музыкальная индустрия, организация репетиционного процесса
и базовый менеджмент музыкальных коллективов.

## Основные классы (консольный слой ПР3, сохранён без изменений)

### Band — группа (`models/band.py`)

Представляет музыкальный коллектив.

Атрибуты: `id`, `name`, `foundation_date`,
`required_instrument`, `is_active`, `members`.

Методы:

- `is_suitable_for(min_capacity)` — проверка вместимости;
- `validate_capacity()` — `@staticmethod` проверки корректности;
- `from_data()` — `@classmethod` создания из JSON;
- `to_dict()` — преобразование в JSON;
- `__str__()` — строковое представление.

### Member — участник (`models/member.py`)

Представляет участника/кандидата.

Атрибуты: `id`, `band` (ссылка на объект `Band`, не `band_id`),
`instrument`, `experience_years`, `status`.

Методы и свойства:

- `band_id` — `@property`, возвращает `band.id`;
- `from_data(data, bands)` — `@classmethod`, связывает с `Band`;
- `to_dict()` — сохраняет `band_id` вместо объекта;
- `__str__()` — строковое представление.

### Rehearsal — репетиция (`models/rehearsal.py`)

Бронирование группы на дату.

Атрибуты: `id`, `band` (ссылка на `Band`),
`rehearsal_date`, `participants`, `is_cancelled`.

Методы:

- `cancel()` — отмена без удаления из коллекции;
- `band_id` — `@property`;
- `from_data(data, bands)` / `to_dict()` — связь через `band_id`;
- `__str__()` — с учетом статуса (активна/отменена).

### Room — помещение

Вспомогательный класс для проверки студии,
без отдельного JSON-хранилища.

Атрибуты: `id`, `name`, `capacity`.
Методы: `is_suitable_for(band_size, has_large_equipment)`,
`validate_capacity()` (`@staticmethod`), `__str__`.

## Взаимодействие объектов

- `Member.band -> Band`, `Rehearsal.band -> Band`
- Доступ: `rehearsal.band.name`, `member.band.name`.
- Коллекции: `List[Band]`, `List[Member]`, `List[Rehearsal]`.
- Активная репетиция блокирует дату;
  отмененная (`is_cancelled=True`) — не блокирует.
- JSON хранит только `band_id`; объекты восстанавливаются
  в `storage.py` через поиск `find_band_by_id`.

## Возможности

- Просмотр и поиск групп (`find_band`, `sort_bands`).
- Проверка вместимости через метод (`Band.is_suitable_for`).
- Фильтрация активных (`filter_bands_by_active`,
  генератор `iter_active_bands`).
- Бронирование (`create_rehearsal`) и отмена
  (`cancel_rehearsal` -> `Rehearsal.cancel()`).
- Статистика (`get_bands_stats`).
- Оценка кандидата (`evaluate_candidate`).
- Участники: добавление с привязкой к объекту `Band`,
  поиск, сортировка, удаление, подсчет.
- Стоимость репетиции, проверка помещения (через `Room`).
- Сценарий `create_new_rehearsal()` в `main.py`:
  ввод ID -> поиск `Band` -> ввод даты ->
  проверка `is_band_available` -> создание `Rehearsal`.

## Структура проекта

- `main.py` — меню (15 пунктов + выход),
  `create_new_rehearsal()`, работа с `List[Band/Member/Rehearsal]`
- `models/__init__.py` — экспорт `Band, Member, Rehearsal, Room`
- `models/band.py` — класс `Band` + функции коллекций
- `models/member.py` — класс `Member` + функции коллекций
- `models/rehearsal.py` — класс `Rehearsal` + бронирование
- `models/room.py` — класс `Room` (лайт)
- `storage.py` — JSON <-> объекты (`with`,
  `FileNotFoundError`, `JSONDecodeError`)
- `utils.py` — ввод (`input_int`, `input_float`,
  `input_date`, `input_string`)
- `data/` — `bands.json`, `members.json`, `rehearsals.json`
  (репетиции хранят `is_cancelled`; консольный слой ПР3)
- `tests/` — 47 тестов: `test_bands.py`, `test_members.py`,
  `test_rehearsals.py`, `test_storage.py`, `test_room.py`
- `pytest.ini`, `requirements.txt`, `.flake8`

## Формат данных

`data/bands.json` — список групп.

`data/members.json` — `band_id` для связи с группой.

`data/rehearsals.json` — связь через `band_id` + флаг:

```json
[
  {
    "id": 1,
    "band_id": 1,
    "rehearsal_date": "2026-09-15",
    "participants": 4,
    "is_cancelled": false
  }
]
```

## Требования

- Python 3.12+
- Django 5.2, pytest, pytest-django, flake8, autopep8

Установка:

```text
pip install -r requirements.txt
```

Активация окружения `venv`:

```text
# WSL:
source venv/bin/activate
```

## Запуск программы

Консольная версия (сохранена с ПР3):

```text
python main.py
# через WSL:
wsl ./venv/bin/python main.py
```

Веб-версия (Django, ПР5):

```text
wsl ./venv/bin/python manage.py migrate
wsl ./venv/bin/python manage.py runserver
```

После запуска открыть в браузере:

```text
http://127.0.0.1:8000/
```

## Страницы веб-интерфейса (ПР5–ПР14)
- `/` — главная страница: описание приложения и навигация
  (view-класс `HomePageView(TemplateView)`, шаблон `homepage/index.html`);
- `/bands/` — список групп через ORM (`order_by("name")`)
  + поиск по названию/инструменту (`Q`, `icontains`)
  (view-функция `band_list()`, шаблон `bands/band_list.html`);
- `/bands/<slug:slug>/` — страница группы через ORM
  (`BandDetailView(DetailView)` по `slug`, `members.count()`,
  доступность на текущую дату через `active().exists()`)
  (шаблон `bands/band_detail.html`);
- `/bands/available/?date=YYYY-MM-DD` — поиск свободных групп
  на дату, форма GET + `active()` и `exclude(pk__in=...)`
  (отменённые/завершённые не блокируют дату)
  (view-функция `available_bands()`,
  шаблон `bands/available.html`);
- `/users/` — вход, выход, регистрация, профиль, смена и восстановление
  пароля (ПР14, перечень адресов в разделе «Пользователи»);
- `/rehearsals/` — список доступных активных репетиций
  через `RehearsalListView(ListView)` (только для авторизованных,
  обычный пользователь видит свои, менеджер — все)
  (GET-фильтр `RehearsalFilterForm`: дата/группа/поиск/сортировка,
  `cleaned_data` только после `is_valid()`),
  `annotate` + `F` + `values`, белый список сортировки,
  пагинация `paginate_by = 5` из `DataMixin`, навигация с `{% querystring %}`;
  кнопки «Создать», «Редактировать», отмена через POST-форму
  (шаблон `rehearsals/rehearsal_list.html`); гость перенаправляется
  на `/users/login/?next=…`;
- `/rehearsals/create/` — создание репетиции (`RehearsalCreateView(CreateView)`,
  `RehearsalForm`, `initial` с текущей датой, проверка прошлого и занятости,
  `redirect` после сохранения; владельцем назначается текущий пользователь);
- `/rehearsals/<int:rehearsal_id>/edit/` — редактирование
  (`RehearsalUpdateView(UpdateView)`, только `active()` и свои репетиции,
  занятость без учёта себя, чужая — 404);
- `/rehearsals/<int:rehearsal_id>/cancel/` — отмена только POST
  (`@login_required`, `@require_POST`, `cancel()` → статус, без удаления;
  повторная отмена — 404, GET — 405, чужая — 404);
- `/rehearsals/<int:rehearsal_id>/` — страница репетиции
  (`RehearsalDetailView(DetailView)`, `select_related("band")`,
  только доступные репетиции, ссылка «Редактировать»);
- `/rehearsals/statistics/` — статистика по статусам
  и по группам (см. ПР10);
- `/bands/<slug:slug>/` — страница группы + загрузка фото
  (`BandImageForm`, `enctype="multipart/form-data"`,
  `request.FILES`, показ через `{{ band.image.url }}`);
- `/admin/` — админка (см. ПР10): добавлено поле фото группы.

Несуществующие объекты обрабатывает `get_object_or_404`
(ответ 404). Несуществующие адреса
обрабатывает `handler404` (`homepage.views.page_not_found`,
шаблон `homepage/404.html`).

## Django-шаблоны (ПР6)

HTML вынесен из Python-кода в шаблоны, функция `page()` удалена,
представления используют `render(request, template, context)`:

- базовый шаблон `templates/base.html`: структура документа,
  Bootstrap 5.3 через CDN, собственный CSS, логотип, навигация,
  блоки `title`/`content`, подвал с годом через `main.js`;
- навигация `templates/includes/navigation.html` подключена через
  `{% include %}`, ссылки через `{% url %}`
  (`homepage:index`, `bands:list`,
  `rehearsals:list`, `rehearsals:statistics`);
  ссылки на деталки — в карточках через `get_absolute_url`;
- пространства имен: `app_name` в `homepage/urls.py`,
  `bands/urls.py`, `rehearsals/urls.py`;
- карточка группы `bands/includes/band_card.html`,
  статус репетиции `rehearsals/includes/rehearsal_status.html`
  подключены через `{% include %}`;
- списки — цикл `{% for %}` с `{% empty %}`,
  состояния — `{% if %}` (`is_active`, `status`,
  `available`, наличие объекта);
- фильтры: `{{ bands|length }}`, `{{ page_obj.paginator.count }}`,
  `{{ band.name|default:"Без названия" }}`;
- статика `homepage/static/homepage/`: `css/style.css`
  (стили `.band-card`, `.rehearsal-status`, `.bandly-logo`),
  `js/main.js` (текущий год в подвале), `img/logo.png`;
  подключение через `{% load static %}` и `{% static %}`.

## Структура Django-проекта (ПР5–ПР14)

```text
.
├── manage.py
├── bandly/            # конфигурация Django-проекта
│   ├── settings.py    # ru-RU, Europe/Moscow, DIRS templates/
│   │                   # + toolbar, INTERNAL_IPS, band_context (ПР10)
│   │                   # + users (ПР14), AUTH_USER_MODEL, LOGIN_URL, почта
│   ├── urls.py        # include() приложений + handler404 + __debug__/
│   ├── utils.py         # DataMixin: title_page, paginate_by (ПР13)
│   ├── asgi.py
│   └── wsgi.py
├── templates/         # base.html + includes/navigation.html (ПР6)
│   ├── registration/  # вход, регистрация, профиль, пароли (ПР14)
│   └── includes/form_fields.html  # общий вывод полей формы (ПР14)
├── users/             # пользователи (ПР14)
│   ├── models.py      # User(AbstractUser): + name
│   ├── forms.py       # LoginForm, CustomUserCreationForm, UserProfileForm
│   ├── views.py       # RegisterView, RegisterDoneView, ProfileUpdateView
│   ├── urls.py        # login/logout/register/profile/password-*
│   ├── admin.py       # CustomUserAdmin + RehearsalInline
│   ├── context_processors.py  # is_manager
│   ├── tests/         # test_models, test_forms, test_urls, test_views (ПР15)
│   └── migrations/    # 0001
├── bands/             # группы (ПР9 модель, ПР10 admin/slug, ПР11 фото)
│   ├── models.py      # Band: + slug, get_absolute_url(), save(), image
│   ├── context_processors.py  # band_context (ПР10)
│   ├── forms.py       # BandImageForm (ПР11)
│   ├── tests/         # модели, форма фото, маршруты, представления (ПР15)
│   ├── admin.py       # BandAdmin + MemberInline/RehearsalInline
│   ├── views.py       # на ORM + status + slug-деталка + фото (ПР11), CBV (ПР13)
│   ├── urls.py        # list/detail(slug)/available
│   ├── migrations/    # 0001 (полная схема, пересобрана в ПР14)
│   └── templates/bands/
├── members/           # участники (ПР9 модель, ПР10 admin/GeneratedField)
│   ├── models.py      # Member: + is_experienced (GeneratedField)
│   ├── admin.py       # MemberAdmin
│   ├── tests/         # test_models: участники и связь с группой (ПР15)
│   └── migrations/    # 0001 (полная схема, пересобрана в ПР14)
├── rehearsals/        # репетиции (формы ПР11, статусы ПР10, доступ ПР14)
│   ├── models.py      # Rehearsal: status TextChoices, user, QuerySet/Manager
│   ├── forms.py       # RehearsalFilterForm + RehearsalForm (ПР11)
│   ├── admin.py       # RehearsalAdmin (действия, inline-поля, организатор)
│   ├── views.py       # CRUD через CBV + формы + ORM (ПР11, ПР13, ПР14)
│   ├── urls.py        # list/create/statistics/edit/cancel/detail
│   ├── tests/         # модели, менеджеры, формы, URL, представления, статистика (ПР15)
│   ├── migrations/    # 0001 + 0002_rehearsal_user (ПР14)
│   └── templates/rehearsals/  # + rehearsal_form.html (ПР11)
├── models/            # классы ПР3 (консольный слой, без изменений)
├── db/                # SQLite-слой ПР7 + import_sqlite_to_orm.py (ПР9/10)
├── sql/               # schema.sql, queries.sql (ПР7, исторический слой)
├── data/              # JSON ПР3 + bands.sqlite (ПР7, источник переноса)
├── conftest.py        # общие фикстуры pytest: пользователи, менеджер, группа, репетиции (ПР15)
├── pytest.ini         # настройки pytest-django: bandly.settings, поиск от корня (ПР15)
└── tests/             # 47 тестов ПР3 (консольный слой)
```

Примечание: флаг `is_cancelled` остался только в исторических слоях
(консольные классы `models/`, `sql/schema.sql`, `tests/`, `data/`);
в Django ORM его заменил `Rehearsal.status`.

Генерация HTML через функцию `page()` (ПР5) удалена в ПР6:
представления готовят контекст и вызывают `render()`,
разметка хранится в шаблонах.

## База данных SQLite (ПР7)

Файл `data/bands.sqlite` создается из JSON:

```text
wsl ./venv/bin/python -m db.import_json
```

Схема `sql/schema.sql`:

- `bands(id, name, foundation_date, required_instrument, is_active)`
  — `id INTEGER PRIMARY KEY`, флаги хранятся как `0/1`;
- `members(id, band_id, instrument, experience_years, status)` —
  `band_id FOREIGN KEY REFERENCES bands(id)`;
- `rehearsals(id, band_id, rehearsal_date, participants,
  is_cancelled)` — `band_id FOREIGN KEY REFERENCES bands(id)`,
  дата строкой `YYYY-MM-DD`, отмена флагом `0/1`.

Подключение `db/database.py`: `get_connection()` —
`sqlite3.connect`, `PRAGMA foreign_keys = ON`,
`row_factory = sqlite3.Row` (доступ к полям по именам
в Python и в шаблонах). Импорт `db/import_json.py`:
`executemany()`, параметры `?`, `commit()`/`rollback()`.

Файл `sql/queries.sql` — 12 проверенных запросов (все виды
представлены минимум дважды): списки (`ORDER BY`),
фильтрация (`WHERE`, `LIKE`), соединения (`JOIN`, `LEFT JOIN`),
агрегаты (`COUNT`, `AVG`), группировки (`GROUP BY`),
фильтрация групп (`HAVING`), подзапрос свободных групп
(`NOT IN`). Значения передаются только параметрами `?`,
конкатенация строк и f-строки для SQL запрещены.

## Слой Django ORM (ПР9)

Представления больше не используют `sqlite3` напрямую:
данные идут по цепочке
представление → Django ORM → SQLite → объекты моделей.
Файлы `sql/` и `db/database.py` сохранены как реализация ПР7,
источником переноса служит `data/bands.sqlite`,
рабочая база Django — `db.sqlite3` (`DATABASES` не менялась).

Модели (`Meta.ordering`, русская `verbose_name`, `__str__`):

- `Band` (`bands/models.py`): `name`, `foundation_date`
  (`DateField`), `required_instrument`, `is_active`;
- `Member` (`members/models.py`): `band = ForeignKey(Band,
  CASCADE, related_name="members")`, `instrument`,
  `experience_years`, `status`;
- `Rehearsal` (`rehearsals/models.py`, с ПР10 — `status` вместо флага):
  `band = ForeignKey(Band, PROTECT, related_name="rehearsals")`,
  `rehearsal_date` (`DateField`), `participants`,
  `status` (`TextChoices`: `active/cancelled/completed`);
  метод `cancel()` (перевод в `cancelled` + `save(update_fields=...)`).

Порядок работы с нуля:

```text
python manage.py migrate
python manage.py createsuperuser
python db/import_sqlite_to_orm.py
python manage.py runserver
```

Миграции приложений уже лежат в репозитории, `makemigrations`
нужен только после изменения моделей. Скрипт переноса назначает
организатором перенесённых репетиций первого суперпользователя,
поэтому учётная запись администратора создаётся до запуска скрипта.

Скрипт `db/import_sqlite_to_orm.py` читает `data/bands.sqlite`
и переносит записи через `update_or_create` с сохранением `id`
(группы → участники → репетиции, одна транзакция
`transaction.atomic()`, строки дат — через `date.fromisoformat`,
флаги `0/1` — в `bool`). Проверка: 2 группы, 1 участник,
1 репетиция; `Rehearsal.objects.select_related("band")`
возвращает связанную группу.

Ключевые ORM-приемы во views (всего >15 выражений):
`all/order_by`, `get_object_or_404`, `filter` (в т.ч. по `band_id`
и `band__name`), `exclude(pk__in=...)`, `Q` + `icontains` (поиск),
белый список полей для `order_by` (сортировка), `annotate` + `F`
+ `values` / `values_list`, `select_related`, `count`,
`aggregate(Avg)`, `annotate(Count(..., filter=Q(...)))`,
`Paginator.get_page` + `{% querystring %}` (пагинация по 5
с сохранением фильтров).

## Административная панель и развитие ORM (ПР10)

Суперпользователь: `python manage.py createsuperuser`
(вход — `/admin/`). Тестовая группа «Bandly Operators»
(просмотр/создание/изменение групп без удаления) и пользователь
`operator` созданы для проверки разрешений.

- `BandAdmin`: столбцы (`rehearsals_count` через `annotate` +
  `Count(filter=Q(status=...))`, `site_link` через
  `get_absolute_url`), поиск, фильтр `is_active`, сортировка,
  `list_editable = ("is_active",)`, `readonly_fields = ("id",)`,
  inline участников и репетиций, `view_on_site`;
- `MemberAdmin`: столбцы (включая вычисляемое `is_experienced`),
  поиск по инструменту/статусу/группе, фильтр, `list_editable`
  для стажа, сортировка по стажу;
- `RehearsalAdmin`: столбец инструмента группы (`ordering`
  по связанному полю), поиск `band__name`, фильтры дата/статус,
  `list_select_related = ("band",)`, `date_hierarchy`,
  `autocomplete_fields`, действия «Отменить»/«Вернуть в активные».
- Русская локализация: `AppConfig.verbose_name` («Группы»,
  «Участники», «Репетиции»), `verbose_name` моделей и полей,
  `help_text` у подсказок.

Развитие моделей:

- `Rehearsal.status` — `TextChoices` (`active/cancelled/completed`)
  вместо `is_cancelled`; перенос значений выполнялся миграциями
  данных ПР10, история миграций пересобрана в ПР14, поэтому статус
  и флаг `is_cancelled` входят в начальную миграцию `0001`;
  метод `cancel()` переводит в `cancelled`;
- `RehearsalQuerySet`/`RehearsalManager`: `active()`, `cancelled()`,
  `completed()`, `for_date()`; представления используют
  `Rehearsal.objects.active()`;
- `Member.is_experienced` — `GeneratedField` (`experience_years >= 3`,
  `db_persist=True`), пересчёт на стороне базы;
- `Band.slug` — `SlugField(unique)` из транслитерации названия + `pk`
  (`Unidecode` + `slugify`, миграция данных `0003_populate_slugs`,
  автосоздание в `save()`); деталка — `<slug:slug>/`,
  ссылки — `{{ band.get_absolute_url }}`;
- контекстный процессор `bands.context_processors.band_context`
  (`site_name`, `bands_count`) — счётчик групп в навигации;
- Django Debug Toolbar (`debug_toolbar`, `INTERNAL_IPS`,
  маршрут `__debug__/` при `DEBUG`): вкладка SQL подтверждает
  один запрос списка (`annotate` + `F` + `values`) и JOIN
  в деталке (`select_related`).
- `db.sqlite3` закоммичена осознанно: демо-данные, миграции
  и учётные записи админки нужны для защиты без перенастройки
  (новые `*.sqlite3` в `.gitignore`).

## Формы Django (ПР11)

- `RehearsalFilterForm` (`rehearsals/forms.py`, `forms.Form`):
  `date`/`band` (`ModelChoiceField`)/`q`/`sort` (`ChoiceField`),
  всё `required=False`; форма связана через
  `RehearsalFilterForm(request.GET or None)`, значения — только из
  `cleaned_data` после `is_valid()`; невалидный ввод — сообщение
  «Проверьте корректность параметров фильтрации» + ошибки полей,
  фильтрация не применяется;
- `RehearsalForm` (`forms.ModelForm`, `fields = ["band",
  "rehearsal_date", "participants"]`, `labels`/`help_texts`/виджеты
  Bootstrap): `clean_rehearsal_date()` запрещает прошлое
  (`timezone.localdate()`), `clean()` запрещает дубль активной
  репетиции (`exists()`, при редактировании — `exclude(pk=...)`);
  статус задаёт сервер (`default=active`), в форме его нет;
- представления: `rehearsal_create` (GET — пустая + `initial`,
  POST — проверка → `save()` → `redirect`), `rehearsal_update`
  (`instance=`), `rehearsal_cancel` (`@require_POST`,
  только active, `cancel()`, повтор — 404);
- шаблоны: общий `rehearsal_form.html` (create/update:
  `{% csrf_token %}`, цикл полей, `field.errors`,
  `form.non_field_errors`), кнопки в списке и деталке;
- фото группы: `Band.image` (`ImageField`, `upload_to="bands/"`,
  миграция `0005`, `Pillow`), `MEDIA_URL`/`MEDIA_ROOT` + `static()`
  при `DEBUG` (`media/` в `.gitignore`), `BandImageForm` на странице
  группы (`request.FILES`, показ `{{ band.image.url }}`), поле
  доступно и в админке.

## Пользователи и разграничение доступа (ПР14)

Модель пользователя `users.User` наследуется от `AbstractUser`
и добавляет поле `name` («Имя для отображения»). Настройка
`AUTH_USER_MODEL = "users.User"` задана до первой миграции,
поэтому история миграций `bands`, `members` и `rehearsals`
пересобрана: `0001` каждого приложения содержит полную схему,
`rehearsals/0002` добавляет связь с организатором.

- связь с владельцем: `Rehearsal.user`
  (`ForeignKey(settings.AUTH_USER_MODEL, PROTECT,
  related_name="rehearsals")`);
- `RehearsalQuerySet.for_user(user)`: пользователю с правом
  `rehearsals.cancel_rehearsal` отдаёт все репетиции, остальным —
  только собственные; право объявлено в `Meta.permissions`;
  редактирование остаётся доступным только владельцу;
- адреса `/users/` (пространство имён `users`):
  - `login/`, `logout/` — `LoginView` с формой `LoginForm`
    (`AuthenticationForm`, русский текст ошибки; через `extra_context`
    возвращается название проекта в подвале, так как штатный
    `LoginView` передаёт `site_name` с именем хоста), `LogoutView`
    только POST-кнопкой «Выйти» в навигации;
  - `register/`, `register-done/` — `RegisterView(CreateView)`
    с формой `CustomUserCreationForm` (логин, имя, обязательная
    почта, пароли) и страница подтверждения;
  - `profile/` — `ProfileUpdateView(LoginRequiredMixin, UpdateView)`
    с формой `UserProfileForm` (имя и почта; логин выводится
    полем только для чтения);
  - `password-change/`, `password-change/done/`,
    `password-reset/`, `password-reset/done/`,
    `password-reset/<uidb64>/<token>/`,
    `password-reset/complete/` — штатные представления Django
    с шаблонами `templates/registration/`;
- настройки: `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`,
  почтовый бэкенд `filebased.EmailBackend` (письма сохраняются
  в каталог `sent_emails/`, он исключён из Git);
- доступ: классы репетиций наследуют `LoginRequiredMixin`,
  отмена защищена `login_required` и `require_POST`; гость получает
  перенаправление на вход, чужая репетиция — 404, владельцем новой
  репетиции становится текущий пользователь (`form_valid`);
- навигация зависит от состояния авторизации: гость видит
  «Войти», авторизованный — имя, «Сменить пароль» и «Выйти»;
  член группы «Менеджеры репетиций» видит бейдж «Менеджер»
  (флаг `is_manager` из контекстного процессора
  `users.context_processors.navigation_context`);
- административная панель: `CustomUserAdmin(UserAdmin)` со своими
  формами для модели `users.User`, столбцами `name` и `email`,
  inline-списком репетиций пользователя; в `RehearsalAdmin`
  добавлен столбец и поиск по организатору.

Демо-учётные записи в `db.sqlite3` (пароль `Bandly-Demo-2026`):
`manager` (группа «Менеджеры репетиций», видит и отменяет любые
репетиции), `musician` и `sting` (обычные пользователи со своими
репетициями). Учётные записи `admin` и `operator` созданы
в ранних работах, их пароли не менялись.

## Запуск тестов (ПР15)

Тесты Django-приложения работают на `pytest` с плагином
`pytest-django`: `pytest.ini` задаёт модуль настроек
`bandly.settings`, шаблоны имён `test_*.py` и `*_tests.py`,
поиск от корня проекта и флаг `-v`.

```text
pytest -v
# через WSL:
wsl ./venv/bin/python -m pytest -v
```

Полный набор: 221 тест, из них 174 написаны в ПР15.

- `homepage/tests/` (5): маршруты, главная страница и страница 404;
- `bands/tests/` (23): модель и `get_absolute_url`, форма загрузки
  фото, маршруты, список с поиском, карточка, свободные группы;
- `members/tests/` (4): модель участника, связь с группой;
- `rehearsals/tests/` (81): модель и метод `cancel`, менеджер
  (`active`, `cancelled`, `completed`, `for_date`, `for_user`,
  параметризация по статусам), формы (прошедшая дата, занятость,
  границы участников), маршруты, представления (список, фильтры,
  сортировка, пагинация, карточка, создание, правка, отмена,
  доступ гостя, владельца и менеджера, запрет правки чужих записей
  менеджером), статистика;
- `users/tests/` (61): модель и хеш пароля, формы регистрации,
  входа, профиля и паролей, маршруты, регистрация, вход, выход,
  название проекта в подвале страницы входа, профиль, смена
  и восстановление пароля;
- `tests/` (47): консольный слой ПР3 (`is_suitable_for`, `cancel`,
  `from_data/to_dict`, коллекции, `storage` roundtrip).

Общие фикстуры лежат в корневом `conftest.py`: `user`,
`another_user`, `manager` (группа «Менеджеры репетиций» с правом
`cancel_rehearsal`), `band`, `rehearsal`, `cancelled_rehearsal`,
`completed_rehearsal`, `another_rehearsal`, `authenticated_client`,
`another_client`, `manager_client`. Тестовая база создаётся
плагином на каждый тест (фикстура `db`), рабочая `db.sqlite3`
не используется и не меняется.

Выборочный запуск:

```text
# одно приложение
pytest users/tests
# один модуль и одна функция
pytest rehearsals/tests/test_managers.py
pytest users/tests/test_views.py::test_login_with_next_parameter_returns_to_page
# по подстроке имени
pytest -k "cancel"
# список найденных тестов
pytest --collect-only
# повторить только упавшие
pytest --lf
```

## Проверка качества кода

```text
flake8 .
# через WSL:
wsl ./venv/bin/python -m flake8 .
```

## Git

```text
git status
git add .
git commit -m "PR7: add SQLite database and SQL queries"
```

## Текущее состояние и план развития (ПР5–ПР15)

Реализовано (ПР5–ПР15):

- Django-проект `bandly`, приложения
  (`homepage`, `bands`, `members`, `rehearsals`, `users`);
- маршрутизация URL двух уровней (`include()`),
  именованные маршруты и пространства имен;
- view-функции через `render()` и страницы-шаблоны
  (главная, списки, детальные, 404);
- базовый шаблон `base.html` (`extends`/`block`),
  включаемые шаблоны (`include`: навигация, карточка группы,
  статус репетиции);
- контекст, циклы `{% for %}` с `{% empty %}`, условия `{% if %}`;
- фильтры `length`, `default`;
- собственные статические файлы (CSS, JS, логотип) + Bootstrap 5.3;
- динамические URL `<slug:slug>` (группы), `<int:rehearsal_id>`;
- обработка 404 (`get_object_or_404` + `handler404`);
- консольное приложение ПР3 сохранено без изменений;
- слой SQLite ПР7 сохранён как исторический (`sql/`, `db/database.py`);
- слой Django ORM (ПР9): модели, миграции, перенос данных,
  фильтры/сортировка/пагинация в представлениях;
- административная панель (ПР10): три `ModelAdmin`, inline,
  действия, локализация; статусы `TextChoices` + менеджер;
  `GeneratedField`, `slug` + `get_absolute_url`, контекстный
  процессор, Debug Toolbar;
- формы Django (ПР11): фильтр через `Form`, создание/редактирование
  через `ModelForm`, отмена через POST, фото через `ImageField`;
- классовые представления (ПР13): `ListView`, `DetailView`,
  `CreateView`, `UpdateView`, `TemplateView`, пагинация через
  `paginate_by` в примеси `DataMixin`, тег `{% querystring %}`;
- пользователи (ПР14): модель на `AbstractUser`, регистрация,
  вход, выход, профиль, смена и восстановление пароля, доступ
  по владельцу, группа и собственное разрешение менеджера;
- тестирование (ПР15): `pytest` и `pytest-django`, тесты
  по приложениям, общие фикстуры в `conftest.py`, параметризация.

Планируется (далее):

- API;
- контейнеризация;
- CI/CD.
