# Відкат 0.1.1 на 0.1.0

## Що сталось

О `00:11:25` запустили новий реліз `v0.1.1` тією самою командою, що й `v0.1.0` (без передачі `APP_ENV`):

```bash
docker run --rm -p 8000:8000 ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
```

Контейнер завершився о `00:11:28` з помилкою на етапі старту застосунку:

```text
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Причина стала зрозумілою приблизно за 5 секунд з останнього змістовного рядка traceback:

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

Процес `uvicorn` піднявся, але перевірка в `lifespan` (`src/app/config.py`) зупинила старт через порожню змінну `APP_ENV`. Автотести цього не показали, бо `TestClient` у тестах не запускає `lifespan`-контекст сервера.

## Що зробили

За правилом «спершу повернути робочу версію, потім розбиратись» одразу запустили попередній стабільний образ `v0.1.0` і перевірили `/health`:

```bash
docker run --rm -p 8000:8000 ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.0
curl http://127.0.0.1:8000/health
```

Відповідь `/health` о `00:11:53`:

```json
{"status":"ok","version":"0.1.0"}
```

Час від запуску `v0.1.1` (`00:11:25`) до зеленого `/health` на `v0.1.0` (`00:11:53`) — 28 секунд (менше 1 хв).

## Що далі

Після відновлення роботи перевірили правильний запуск того самого образу `v0.1.1` із переданою конфігурацією:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
curl http://127.0.0.1:8000/health
```

Сервіс піднявся з повідомленням `Стартує Starter Service, оточення production`, а `/health` повернув `{"status":"ok","version":"0.1.1"}`.

У `README.md` оновили команду в розділі «Запуск з релізу» на `v0.1.1` із `-e APP_ENV=production` і позначили `APP_ENV` як обов'язкову в таблиці змінних оточення.

## Що зробили б інакше

- Винесли б вимогу про обов'язкову `APP_ENV` окремим попередженням про зміну запуску (з готовою командою `docker run -e APP_ENV=...`) на початку release notes `0.1.1`.
- Додали б у job `build` пайплайна CI короткий smoke-тест зібраного контейнера: підняти образ і перевірити відповідь `/health`, щоб помилки старту ловилися до тегування.
- Узгодили б нумерацію версій для змін конфігурації, що ламають попередню команду запуску (або вимагали б міграційного кроку перед викаткою).
