"""Інтеграційні тести HTTP-ендпойнтів черги на консультацію."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Запис не знайдено"


def test_create_item_with_empty_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_create_item_with_too_long_title_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "А" * 201})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_create_item_with_invalid_status_returns_422():
    storage.clear()

    response = client.post("/items", json={"title": "Питання щодо тестів", "status": "archived"})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_list_items_with_unsupported_sort_returns_422():
    storage.clear()

    response = client.get("/items", params={"sort": "title"})

    assert response.status_code == 422
