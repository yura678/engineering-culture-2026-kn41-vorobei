from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_patch_updates_only_provided_fields():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Налаштування Git", "description": "Питання про rebase"},
    ).json()
    item_id = created["id"]

    response = client.patch(f"/items/{item_id}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Налаштування Git"
    assert body["description"] == "Питання про rebase"


def test_patch_updates_title_and_description_without_touching_status():
    storage.clear()
    created = client.post(
        "/items",
        json={"title": "Стара тема", "description": "Старий опис", "status": "in_progress"},
    ).json()
    item_id = created["id"]

    response = client.patch(
        f"/items/{item_id}",
        json={"title": "Уточнена тема", "description": "Новий опис"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Уточнена тема"
    assert body["description"] == "Новий опис"
    assert body["status"] == "in_progress"


def test_patch_missing_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404


def test_patch_rejects_empty_title():
    storage.clear()
    item_id = client.post("/items", json={"title": "Тема запитання"}).json()["id"]

    response = client.patch(f"/items/{item_id}", json={"title": ""})

    assert response.status_code == 422
