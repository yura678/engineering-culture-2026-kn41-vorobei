# Черга на консультацію

[![CI](https://github.com/yura678/engineering-culture-2026-kn41-vorobei/actions/workflows/ci.yml/badge.svg)](https://github.com/yura678/engineering-culture-2026-kn41-vorobei/actions/workflows/ci.yml)

Невеликий веб-сервіс на FastAPI для ведення живої черги записів на консультацію. Учасники створюють запис із темою запитання та коротким описом, а консультант або координатор бачить загальний список черги й деталі кожного звернення. Дані зберігаються у пам'яті процесу, тому сервіс запускається без зовнішньої бази даних і підходить для локальної розробки та тестування API.

## Що потрібно перед запуском

- Docker — для запуску готового контейнерного образу з релізу або локальної збірки (`make build`).
- Python 3.12 або новіший і `make` — для локального запуску з вихідного коду.
- Або браузер і GitHub Codespaces — там Python, `make` і залежності вже налаштовані в `.devcontainer/`.

## Запуск з релізу

Запустити опублікований контейнерний образ із GitHub Container Registry однією командою:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
```

Після старту перевірка стану на `http://127.0.0.1:8000/health` повертає `{"status":"ok","version":"0.1.1"}`. Змінна `APP_ENV` обов'язкова починаючи з `v0.1.1` — без неї контейнер зупиняється на старті. На Mac з Apple Silicon додайте `--platform linux/amd64` одразу після `docker run`.

## Швидкий старт

### Локально

```bash
git clone https://github.com/yura678/engineering-culture-2026-kn41-vorobei.git
cd engineering-culture-2026-kn41-vorobei
cp .env.example .env
# Додайте в .env рядок APP_ENV=local
make run
```

Під час першого запуску `make run` сам створить віртуальне оточення `.venv` і встановить залежності. Сервіс відкриється на `http://127.0.0.1:8000`, а інтерактивна документація Swagger — на `http://127.0.0.1:8000/docs`.

Термінал із `make run` залишається зайнятим, доки працює сервер. Перевірити живість можна з іншого вікна:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь — `{"status":"ok","version":"0.1.1"}`. Якщо порт `8000` зайнятий, змініть `APP_PORT` у локальному `.env`.

На Windows без встановленого `make` той самий запуск виглядає так:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m app
```

### У GitHub Codespaces

На сторінці репозиторію відкрийте **Code → Codespaces → Create codespace on main**. Після запуску контейнера команди `make run`, `make test` і `make lint` працюють одразу з вбудованого терміналу.

## Тести та лінтер

```bash
make test
make lint
```

`make test` запускає `pytest` (перевіряє `/health`, створення й читання записів у черзі, а також тести до `legacy/pricing.py`), а `make lint` перевіряє форматування та правила коду через `ruff` (`ruff format --check .` і `ruff check .`). На Windows без `make` запускайте `.\.venv\Scripts\python.exe -m pytest`, `.\.venv\Scripts\python.exe -m ruff format --check .` та `.\.venv\Scripts\python.exe -m ruff check .`.

## Ендпойнти API

| Метод і шлях | Призначення |
| --- | --- |
| `GET /health` | Перевірка стану сервісу та поточної версії |
| `GET /items` | Отримати список записів у черзі (підтримує `?status=new|in_progress|done` та `?sort=created_at|-created_at`) |
| `POST /items` | Додати новий запис (`title`, необов'язкові `description` і `status`) |
| `GET /items/{item_id}` | Отримати один запис за його числовим `id` (або `404`, якщо запису немає) |
| `PATCH /items/{item_id}` | Частково оновити `title`, `description` або `status` запису (`404`, якщо не знайдено) |
| `DELETE /items/{item_id}` | Видалити запис із черги (`204` без тіла або `404`, якщо запису немає) |
| `GET /summary` | Текстове зведення записів для внутрішньої розсилки (вимагає заголовок `X-Internal-Key`, `503` якщо `INTERNAL_API_KEY` не задано) |

Статус запису (`status`) приймає одне з трьох значень: `new` (очікує в черзі), `in_progress` (на консультації), `done` (консультацію завершено). Якщо статус не передавати, підставляється `new`.

Приклад додавання запису в чергу:

```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title": "Питання щодо налаштування Git", "description": "Потрібно розібрати squash merge"}'
```

## Змінні оточення

Налаштування читаються з оточення в `src/app/config.py`. Для локальної роботи скопіюйте `.env.example` у `.env` і заповніть потрібні поля. Порожнє значення в `.env` означає, що сервіс візьме значення за замовчуванням із коду.

| Змінна | За замовчуванням | Що задає |
| --- | --- | --- |
| `APP_NAME` | `Starter Service` | Назва сервісу в заголовку OpenAPI та стартовому повідомленні |
| `APP_ENV` | *обов'язкова* | Назва середовища запуску (`local`, `production` тощо); без неї сервер не стартує |
| `APP_HOST` | `127.0.0.1` | Адреса, на якій слухає `uvicorn` |
| `APP_PORT` | `8000` | Порт HTTP-сервера |
| `APP_LOG_LEVEL` | `info` | Рівень логування `uvicorn` |
| `APP_RELOAD` | `0` | Автоперезапуск при зміні коду (`1`/`true`/`yes` вмикають; `make run` задає `1`) |
| `INTERNAL_API_KEY` | *порожнє* | Ключ доступу до `GET /summary` у заголовку `X-Internal-Key` (без нього ендпойнт повертає `503`) |

Файл `.env` додано до `.gitignore` — він не потрапляє у git. У `.env.example` зберігаються лише імена ключів без значень.

## Цілі Makefile

- `make install` — створити `.venv` і встановити залежності проєкту разом із dev-інструментами.
- `make run` — підняти сервіс локально з автоперезапуском (`APP_RELOAD=1`).
- `make test` — запустити `pytest`.
- `make lint` — перевірити форматування (`ruff format --check .`) та правила лінтера (`ruff check .`).
- `make build` — зібрати Docker-образ сервісу локально (`starter-service:dev`).
- `make clean` — видалити `.venv` та локальні кеші.

## Структура репозиторію

```text
.devcontainer/      конфігурація середовища для GitHub Codespaces
.github/workflows/  CI, реліз образу в GHCR та автоматична перевірка курсу
src/app/            код HTTP-сервісу (main.py, models.py, storage.py, config.py)
tests/              тести API та тести для legacy/pricing.py
legacy/             успадкований модуль pricing.py із тестами
backlog.md          перелік можливих доопрацювань із критеріями приймання
CHANGELOG.md        історія змін за Keep a Changelog 1.1.0
CONTRIBUTING.md     робоча угода для роботи в цьому репозиторії
.env.example        перелік змінних оточення без значень
requirements.txt    зафіксовані залежності для контейнерного образу
Makefile            команди для запуску, тестування, лінтингу й збірки образу
Dockerfile          контейнерний образ сервісу (python:3.12-slim, користувач app)
```

## Поточні обмеження

- Сховище `ItemStorage` тримає записи лише в оперативній пам'яті — після перезапуску процесу черга очищається.
- Авторизації та розмежування прав доступу для `/items` немає (лише службовий `GET /summary` перевіряє `X-Internal-Key`). Валідація обмежує `title` до 200 символів, `description` до 2000 символів і розмір черги до 1000 записів.
- Для повідомлень при старті й створенні запису використовується звичайний `print` замість структурованого логування.

## Дані в репозиторії

Репозиторій відкритий для публічного перегляду. У коді, документації, issue та тестових даних використовуються лише вигадані приклади — без справжніх імен, контактів, внутрішніх номерів чи інших персональних даних.
