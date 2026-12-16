# Runbook

## Як запустити

Контейнер із релізу (обов'язкова змінна `APP_ENV`):

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
```

Очікуваний вивід контейнера:

```text
Стартує Starter Service, оточення production
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

Локально з вихідного коду (потрібен файл `.env` із рядком `APP_ENV=local`):

```bash
make run
```

Очікуваний вивід локально (з автоперезапуском `APP_RELOAD=1`):

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
Стартує Starter Service, оточення local
```

## Як перевірити, що сервіс живий

```bash
curl -sf http://127.0.0.1:8000/health
```

Очікувана відповідь:

```json
{"status":"ok","version":"0.1.1"}
```

## Де логи

У контейнері `uvicorn` і повідомлення `print` (`src/app/main.py:13, 44`) пишуться у stdout/stderr контейнера:

```bash
docker ps --filter ancestor=ghcr.io/yura678/engineering-culture-2026-kn41-vorobei:v0.1.1
docker logs -f <container_id>
```

Локально логи виводяться прямо в термінал, де запущено `make run`. Рівень логів `uvicorn` задається змінною `APP_LOG_LEVEL` (за замовчуванням `info`).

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
