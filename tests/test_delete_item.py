from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_removes_item_and_returns_204():
    storage.clear()
    item_id = client.post("/items", json={"title": "Помилковий запис"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == []


def test_delete_repeated_or_missing_returns_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Запис на видалення"}).json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404
    assert client.delete("/items/999").status_code == 404
