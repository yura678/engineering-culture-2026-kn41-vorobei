"""Тести структурованого JSON-логування, /metrics і tools/healthcheck.py."""

from __future__ import annotations

import io
import json
import logging
import socket
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, configure_logging, metrics
from app.storage import storage
from tools.healthcheck import check as healthcheck_run

REQUIRED_FIELDS = (
    "ts",
    "level",
    "event",
    "request_id",
    "method",
    "path",
    "status",
    "duration_ms",
)


def _capture_json_logs(monkeypatch):
    stream = io.StringIO()
    app_logger = logging.getLogger("app")
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    monkeypatch.setattr(app_logger, "handlers", [handler])
    return stream


def _parse_lines(stream: io.StringIO) -> list[dict]:
    return [json.loads(line) for line in stream.getvalue().splitlines() if line.strip()]


def test_configure_logging_sets_info_level_and_json_handler():
    app_logger = configure_logging()

    assert app_logger.level == logging.INFO
    assert len(app_logger.handlers) == 1
    assert isinstance(app_logger.handlers[0].formatter, JsonFormatter)


def test_request_logs_have_required_fields_levels_and_request_id(monkeypatch):
    storage.clear()
    metrics.reset()
    stream = _capture_json_logs(monkeypatch)
    client = TestClient(app)

    resp_list = client.get("/items")
    resp_create = client.post("/items", json={"title": "Запис для тесту"})
    resp_missing = client.get("/items/99999")
    resp_invalid = client.post("/items", json={"title": ""})

    assert resp_list.status_code == 200
    assert resp_create.status_code == 201
    assert resp_missing.status_code == 404
    assert resp_invalid.status_code == 422

    records = _parse_lines(stream)
    req_logs = [row for row in records if row.get("event") == "request"]
    assert len(req_logs) == 4

    responses = [resp_list, resp_create, resp_missing, resp_invalid]
    expected_levels = ["info", "info", "warning", "warning"]
    seen_ids = set()
    for row, response, expected_level in zip(req_logs, responses, expected_levels, strict=True):
        for field in REQUIRED_FIELDS:
            assert field in row
        assert datetime.fromisoformat(row["ts"]).tzinfo is not None
        assert row["level"] == expected_level
        assert isinstance(row["status"], int)
        assert row["status"] == response.status_code
        assert isinstance(row["duration_ms"], (int, float))
        assert row["duration_ms"] >= 0
        assert response.headers.get("X-Request-ID") == row["request_id"]
        seen_ids.add(row["request_id"])

    assert len(seen_ids) == 4

    created_logs = [row for row in records if row.get("event") == "item.created"]
    assert len(created_logs) == 1
    assert created_logs[0]["item_id"] == resp_create.json()["id"]
    assert created_logs[0]["request_id"] == resp_create.headers["X-Request-ID"]


def test_middleware_logs_and_counts_unhandled_exception(monkeypatch):
    storage.clear()
    metrics.reset()
    stream = _capture_json_logs(monkeypatch)

    def _boom():
        raise RuntimeError("storage failure")

    monkeypatch.setattr(storage, "list_all", _boom)
    client = TestClient(app, raise_server_exceptions=True)

    with pytest.raises(RuntimeError, match="storage failure"):
        client.get("/items")

    records = _parse_lines(stream)
    req_logs = [row for row in records if row.get("event") == "request"]
    assert len(req_logs) == 1
    assert req_logs[0]["level"] == "error"
    assert req_logs[0]["status"] == 500
    assert req_logs[0]["error"] == "RuntimeError"

    snapshot = metrics.snapshot()
    assert snapshot["requests_total"] == 1
    assert snapshot["errors_total"] == 1
    assert snapshot["status_codes"] == {"500": 1}


def test_metrics_counts_all_requests_and_excludes_4xx_from_errors():
    storage.clear()
    metrics.reset()
    client = TestClient(app)

    empty = client.get("/metrics").json()
    assert empty == {
        "requests_total": 0,
        "errors_total": 0,
        "status_codes": {},
        "duration_ms_p95": 0.0,
    }

    assert client.get("/items").status_code == 200
    assert client.get("/items/99999").status_code == 404
    assert client.post("/items", json={"title": ""}).status_code == 422

    snapshot = client.get("/metrics").json()
    assert snapshot["requests_total"] == 4
    assert snapshot["errors_total"] == 0
    assert snapshot["status_codes"] == {"200": 2, "404": 1, "422": 1}
    assert isinstance(snapshot["duration_ms_p95"], (int, float))
    assert snapshot["duration_ms_p95"] >= 0


def test_healthcheck_live_unhealthy_and_unreachable():
    state = {"status": 200, "body": b'{"status":"ok"}'}

    class _Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            self.send_response(state["status"])
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(state["body"])

        def log_message(self, format, *args):
            return

    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{port}"
        assert healthcheck_run(base, timeout=2.0) == 0

        state["status"] = 500
        state["body"] = b'{"status":"error"}'
        assert healthcheck_run(base, timeout=2.0) == 1

        state["status"] = 200
        state["body"] = b"not-json"
        assert healthcheck_run(base, timeout=2.0) == 1
    finally:
        server.shutdown()
        server.server_close()

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        dead_port = sock.getsockname()[1]

    assert healthcheck_run(f"http://127.0.0.1:{dead_port}", timeout=1.0) == 1
