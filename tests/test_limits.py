from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_create_item_rejects_too_long_description():
    storage.clear()
    response = client.post("/items", json={"title": "Питання", "description": "а" * 2001})
    assert response.status_code == 422


def test_create_item_accepts_max_length_description():
    storage.clear()
    response = client.post("/items", json={"title": "Питання", "description": "а" * 2000})
    assert response.status_code == 201
    assert len(response.json()["description"]) == 2000


def test_update_item_rejects_too_long_description():
    storage.clear()
    created = client.post("/items", json={"title": "Питання"}).json()
    response = client.patch(f"/items/{created['id']}", json={"description": "б" * 2001})
    assert response.status_code == 422


def test_create_item_rejects_when_storage_full(monkeypatch):
    storage.clear()
    monkeypatch.setattr(storage, "max_items", 2)

    first = client.post("/items", json={"title": "Перший"})
    second = client.post("/items", json={"title": "Другий"})
    third = client.post("/items", json={"title": "Третій"})

    assert first.status_code == 201
    assert second.status_code == 201
    assert third.status_code == 409
    assert "Черга заповнена" in third.json()["detail"]

    deleted = client.delete(f"/items/{first.json()['id']}")
    assert deleted.status_code == 204
    after_delete = client.post("/items", json={"title": "Після видалення"})
    assert after_delete.status_code == 201
