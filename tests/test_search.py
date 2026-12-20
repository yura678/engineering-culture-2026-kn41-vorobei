from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_case_insensitively():
    storage.clear()
    client.post("/items", json={"title": "Консультація з Python"})
    client.post("/items", json={"title": "Питання щодо ТЕСТІВ"})
    client.post("/items", json={"title": "Перевірка оформлення"})

    assert [item["title"] for item in client.get("/items", params={"q": "тест"}).json()] == [
        "Питання щодо ТЕСТІВ"
    ]
    assert [item["title"] for item in client.get("/items", params={"q": "PYTHON"}).json()] == [
        "Консультація з Python"
    ]
    assert [item["title"] for item in client.get("/items", params={"q": "КоНсУлЬт"}).json()] == [
        "Консультація з Python"
    ]


def test_search_does_not_match_description():
    storage.clear()
    client.post("/items", json={"title": "Запис у чергу", "description": "Деталі про звіт"})

    assert client.get("/items", params={"q": "звіт"}).json() == []


def test_search_combines_with_status_filter():
    storage.clear()
    client.post("/items", json={"title": "Звіт про чергу", "status": "new"})
    client.post("/items", json={"title": "Звіт за тиждень", "status": "done"})
    client.post("/items", json={"title": "Інший запис", "status": "done"})

    response = client.get("/items", params={"q": "звіт", "status": "done"})

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Звіт за тиждень"]


def test_empty_search_query_returns_unfiltered_list():
    storage.clear()
    client.post("/items", json={"title": "Перший запис", "status": "new"})
    client.post("/items", json={"title": "Другий запис", "status": "done"})

    all_response = client.get("/items", params={"q": ""})
    assert all_response.status_code == 200
    assert [item["title"] for item in all_response.json()] == ["Перший запис", "Другий запис"]

    whitespace_response = client.get("/items", params={"q": "  "})
    assert whitespace_response.status_code == 200
    assert [item["title"] for item in whitespace_response.json()] == [
        "Перший запис",
        "Другий запис",
    ]

    filtered_response = client.get("/items", params={"q": "", "status": "done"})
    assert filtered_response.status_code == 200
    assert [item["title"] for item in filtered_response.json()] == ["Другий запис"]
