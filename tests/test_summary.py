from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_without_env_returns_503(monkeypatch):
    monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    assert client.get("/summary").status_code == 503


def test_summary_without_key_is_rejected(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "test-key")
    assert client.get("/summary").status_code == 401


def test_summary_with_wrong_key_is_rejected(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "test-key")
    response = client.get("/summary", headers={"X-Internal-Key": "wrong-key"})
    assert response.status_code == 401


def test_summary_lists_items(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "test-key")
    storage.clear()
    client.post("/items", json={"title": "Перший запис"})

    response = client.get("/summary", headers={"X-Internal-Key": "test-key"})

    assert response.status_code == 200
    assert "Записів: 1" in response.text
    assert "Перший запис" in response.text
