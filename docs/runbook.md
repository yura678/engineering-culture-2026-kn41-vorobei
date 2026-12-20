# Runbook

## Як запустити

Контейнер із релізу (обов'язкова змінна `APP_ENV`):

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
```

Очікуваний вивід контейнера:

```text
{"ts": "2026-12-19T23:26:07.871573+00:00", "level": "info", "event": "service.start", "app_name": "Starter Service", "app_env": "production", "version": "0.1.1"}
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

Локально з вихідного коду (потрібен файл `.env` із рядком `APP_ENV=local`):

```bash
make run
```

Очікуваний вивід локально (з автоперезапуском `APP_RELOAD=1`):

```text
{"ts": "2026-12-19T23:26:07.871573+00:00", "level": "info", "event": "service.start", "app_name": "Starter Service", "app_env": "local", "version": "0.1.1"}
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

## Як перевірити, що сервіс живий

```bash
curl -sf http://127.0.0.1:8000/health
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -sf http://127.0.0.1:8000/metrics
```

Очікувана відповідь `/health`:

```json
{"status":"ok","version":"0.1.1"}
```

`tools/healthcheck.py` повертає код виходу `0`, коли `/health` відповів `200` зі `"status": "ok"`, і `1` при збої або таймауті. `/metrics` віддає `requests_total`, `errors_total`, `status_codes` і `duration_ms_p95` у пам'яті процесу.

## Де логи

Сервіс пише структуровані JSON-рядки в `stdout` через стандартний `logging` (`src/app/observability.py`, `src/app/main.py`). Власний access-лог `uvicorn` вимкнений (`access_log=False` у `src/app/__main__.py`), тому кожен HTTP-запит дає один рядок із полями `ts`, `level`, `event`, `request_id`, `method`, `path`, `status` і `duration_ms`. Клієнт отримує той самий ідентифікатор у заголовку `X-Request-ID`.

У контейнері читайте логи через Docker:

```bash
docker ps --filter ancestor=ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
docker logs -f <container_id>
```

Локально вивід іде в термінал `make run` або у файл (наприклад, `make run > service.log 2>&1`). Пошук помилок і трасування запиту:

```bash
grep '"status": 500' service.log
grep '"status": 404' service.log | head -3
grep '"request_id": "<id>"' service.log
```

## Як відкотити реліз

Повний порядок відкату описано в [docs/rollback.md](rollback.md). Перша команда, з якої починається повернення попередньої робочої версії `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.0
```

Після старту перевірте живість:

```bash
curl -sf http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.0"}
```
