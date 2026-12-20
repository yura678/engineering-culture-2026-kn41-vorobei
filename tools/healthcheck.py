#!/usr/bin/env python3
"""Перевірка доступності сервісу через ендпойнт /health.

Приймає базову адресу сервісу першим аргументом і самостійно додає `/health`.
Повертає 0, коли відповідь має код 200 і JSON із `"status": "ok"`, інакше 1.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request


def check(url: str, timeout: float = 5.0) -> int:
    """Надсилає GET на `<url>/health` і повертає код виходу."""
    target = f"{url.rstrip('/')}/health"
    request = urllib.request.Request(target, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            body = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as error:
        print(f"Healthcheck failed: HTTP {error.code} from {target}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"Healthcheck failed: {type(error).__name__} ({error}) for {target}", file=sys.stderr)
        return 1

    if status != 200:
        print(f"Healthcheck failed: HTTP {status} from {target}", file=sys.stderr)
        return 1

    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        print(f"Healthcheck failed: invalid JSON from {target}", file=sys.stderr)
        return 1

    if not isinstance(payload, dict) or payload.get("status") != "ok":
        print(f"Healthcheck failed: unexpected payload from {target}: {payload}", file=sys.stderr)
        return 1

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Перевірка /health сервісу")
    parser.add_argument("url", help="базова адреса сервісу, наприклад http://127.0.0.1:8000")
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="таймаут запиту в секундах (за замовчуванням 5.0)",
    )
    args = parser.parse_args()
    return check(args.url, timeout=args.timeout)


if __name__ == "__main__":
    sys.exit(main())
