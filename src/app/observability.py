"""Структуроване JSON-логування та лічильники запитів у пам'яті процесу."""

from __future__ import annotations

import contextvars
import json
import logging
import sys
import threading
from collections import deque
from datetime import UTC, datetime

request_id_var: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "request_id", default=None
)


class JsonFormatter(logging.Formatter):
    """Перетворює запис logging на один рядок JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            payload.update(fields)
        return json.dumps(payload, ensure_ascii=False)


def configure_logging() -> logging.Logger:
    """Налаштовує іменований логер застосунку на вивід JSON у stdout."""
    app_logger = logging.getLogger("app")
    app_logger.setLevel(logging.INFO)
    app_logger.propagate = False
    app_logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    app_logger.addHandler(handler)
    return app_logger


def percentile(values: list[float], share: float) -> float:
    """Обчислює перцентиль (наприклад, 0.95) зі списку тривалостей у мс."""
    if not values:
        return 0.0
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(round(share * (len(ordered) - 1))))
    return round(ordered[index], 2)


class MetricsStore:
    """Лічильники запитів і вікно останніх тривалостей у пам'яті процесу."""

    def __init__(self, max_samples: int = 10_000) -> None:
        self._lock = threading.Lock()
        self._requests_total = 0
        self._errors_total = 0
        self._status_codes: dict[str, int] = {}
        self._durations: deque[float] = deque(maxlen=max_samples)

    def record(self, status: int, duration_ms: float) -> None:
        code_key = str(status)
        with self._lock:
            self._requests_total += 1
            if status >= 500:
                self._errors_total += 1
            self._status_codes[code_key] = self._status_codes.get(code_key, 0) + 1
            self._durations.append(duration_ms)

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            return {
                "requests_total": self._requests_total,
                "errors_total": self._errors_total,
                "status_codes": dict(sorted(self._status_codes.items())),
                "duration_ms_p95": percentile(list(self._durations), 0.95),
            }

    def reset(self) -> None:
        with self._lock:
            self._requests_total = 0
            self._errors_total = 0
            self._status_codes.clear()
            self._durations.clear()


logger = configure_logging()
metrics = MetricsStore()


def log_event(level: str, event: str, **fields: object) -> None:
    """Пише структуровану подію в лог із поточним request_id, якщо він заданий."""
    payload = dict(fields)
    if "request_id" not in payload:
        current_id = request_id_var.get()
        if current_id is not None:
            payload["request_id"] = current_id
    getattr(logger, level)(event, extra={"event": event, "fields": payload})
