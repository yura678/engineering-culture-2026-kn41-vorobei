# Черга на консультацію

[![CI](https://github.com/yura678/engineering-culture-2026-kn41-vorobei/actions/workflows/ci.yml/badge.svg)](https://github.com/yura678/engineering-culture-2026-kn41-vorobei/actions/workflows/ci.yml)

## Призначення

Веб-сервіс на FastAPI для ведення живої черги записів на консультацію. Учасники створюють і переглядають записи з темою запитання та описом, а координатор оновлює статуси (`new`, `in_progress`, `done`) і видаляє оброблені звернення. Службовий ендпойнт `GET /summary` формує текстове зведення за ключем у заголовку `X-Internal-Key`. Усі записи зберігаються в оперативній пам'яті процесу (`MAX_ITEMS = 1000`, довжина `description` до 2000 символів) і очищаються після перезапуску.

## Вимоги

- Docker 24 або новіший: для запуску готового образу з релізу або локальної збірки (`make build`).
- Python 3.12 або новіший і `make`: для локального запуску, тестів і лінтера з вихідного коду.
- Або браузер і GitHub Codespaces: Python, `make` і залежності вже налаштовані в `.devcontainer/`.

## Запуск

### З контейнерного образу релізу

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
```

Змінна `APP_ENV` обов'язкова починаючи з `v0.1.1`: без неї контейнер зупиняється на старті. На Mac з Apple Silicon додайте `--platform linux/amd64` одразу після `docker run`.

### Локально на чистому клоні

```bash
git clone https://github.com/yura678/engineering-culture-2026-kn41-vorobei.git
cd engineering-culture-2026-kn41-vorobei
cp .env.example .env
printf '\nAPP_ENV=local\n' >> .env
make run
```

Під час першого запуску `make run` створює `.venv` і встановлює залежності. На Windows без `make` створіть `.env` із рядком `APP_ENV=local` і виконайте:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m app
```

### Перевірка, що сервіс живий

З іншого вікна терміналу:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

Інтерактивна документація Swagger відкривається на `http://127.0.0.1:8000/docs`.

### Ендпойнти API

| Метод і шлях | Призначення |
| --- | --- |
| `GET /health` | Стан сервісу та поточна версія |
| `GET /metrics` | Лічильники запитів, кодів відповіді, `5xx` і серверний `duration_ms_p95` |
| `GET /items` | Список записів (`?status=new\|in_progress\|done`, `?q=текст`, `?sort=created_at\|-created_at`) |
| `POST /items` | Створити запис (`title`, необов'язкові `description` і `status`; `409` при заповненні черги) |
| `GET /items/{item_id}` | Отримати запис за `id` (`404`, якщо немає) |
| `PATCH /items/{item_id}` | Частково оновити `title`, `description` або `status` (`404`, якщо немає) |
| `DELETE /items/{item_id}` | Видалити запис (`204` без тіла або `404`, якщо немає) |
| `GET /summary` | Текстове зведення записів (вимагає `X-Internal-Key`, `503` без `INTERNAL_API_KEY`) |
| `GET /reports/summary` | Кількість записів за кожним статусом у JSON |
| `GET /reports/export.csv` | Експорт записів у CSV і збереження файлу всередині `exports/` (`?filename=items.csv`, `400` для некоректної назви) |

## Конфігурація

Змінні оточення читаються в `src/app/config.py` і `src/app/summary.py`. Для локальної роботи скопіюйте `.env.example` у `.env` (`.env` у `.gitignore` і в git не потрапляє). Порожнє значення означає використання значення за замовчуванням із коду.

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_ENV` | Середовище запуску (`local`, `production`); без неї сервер не стартує | *обов'язкова* |
| `APP_NAME` | Назва сервісу в OpenAPI та стартовому повідомленні | `Starter Service` |
| `APP_HOST` | Адреса, на якій слухає `uvicorn` | `127.0.0.1` |
| `APP_PORT` | Порт HTTP-сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень логування `uvicorn` | `info` |
| `APP_RELOAD` | Автоперезапуск при зміні коду (`1`/`true`/`yes`; `make run` задає `1`) | `0` |
| `INTERNAL_API_KEY` | Ключ доступу до `GET /summary` у заголовку `X-Internal-Key` | *порожнє* (`503`) |

## Тести

```bash
make test
make lint
```

Очікуваний результат `make test`: `92 passed` (`pytest` перевіряє `/health`, `/metrics`, JSON-логування, `tools/healthcheck.py`, `src/app/archive.py`, `src/app/reports.py`, пошук `q`, CRUD і ліміти черги, `GET /summary` та `legacy/pricing.py`). Очікуваний результат `make lint`: перевірки форматування `ruff format --check .` і правил `ruff check .` проходять без помилок (`All checks passed!`).

На Windows без `make`:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
```

## Документація

- Сайт документації (GitHub Pages): https://yura678.github.io/engineering-culture-2026-kn41-vorobei/
- Вихідні файли в репозиторії: [docs/](docs/)
  - [Runbook](docs/runbook.md)
  - [Надійність і SLO](docs/slo.md)
  - [Постмортем 2026-12-20](docs/postmortems/2026-12-20-items-500.md)
  - [Відкат релізу](docs/rollback.md)
  - [Безпека сервісу](docs/security.md)
  - [Архітектурні рішення (ADR 0001–0003)](docs/adr/0003-in-memory-storage-and-limits.md)
  - [Onboarding](docs/onboarding.md)
  - [CI та перевірки](docs/ci.md)
  - [Журнал рев'ю](docs/review-log.md)
  - [Рев'ю патча звітів CSV](docs/ai-review.md)
  - [Журнал роботи з асистентом](docs/ai-log/2026-12-20-items-search.md)
  - [Метрики репозиторію](docs/metrics.md)
  - [Ретро за семестр](docs/retro.md)
- Контекст для AI-агентів: [AGENTS.md](AGENTS.md), робоча угода репозиторію: [CONTRIBUTING.md](CONTRIBUTING.md), історія версій: [CHANGELOG.md](CHANGELOG.md), політика безпеки: [SECURITY.md](SECURITY.md).
