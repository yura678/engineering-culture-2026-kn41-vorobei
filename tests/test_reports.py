import csv
import io

import pytest
from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.reports import build_csv
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})
    client.post("/items", json={"title": "Третій", "status": "done"})

    assert client.get("/reports/summary").json() == {"new": 2, "done": 1}


def test_build_csv_formats_items_with_commas_and_quotes():
    storage.clear()
    client.post("/items", json={"title": 'Заявка, "Git"'})
    client.post("/items", json={"title": "Перевірка PR"})

    output = build_csv(storage.list_all())
    rows = list(csv.reader(io.StringIO(output)))

    assert rows[0] == ["id", "title", "status", "created_at"]
    assert len(rows) == 3
    assert [row[1] for row in rows[1:]] == ['Заявка, "Git"', "Перевірка PR"]


def test_export_csv_returns_created_items_and_writes_inside_export_dir(tmp_path, monkeypatch):
    export_dir = tmp_path / "exports"
    monkeypatch.setattr(reports, "EXPORT_DIR", str(export_dir))
    storage.clear()
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = list(csv.reader(io.StringIO(response.text)))
    assert len(rows) == 2
    assert rows[1][1] == "Заявка, з комою"
    saved = export_dir / "items.csv"
    assert saved.is_file()
    assert saved.read_bytes() == response.content


@pytest.mark.parametrize(
    "filename",
    [
        "../probe-escape.csv",
        "..\\probe-escape.csv",
        "/tmp/escape.csv",
        "sub/escape.csv",
        "..",
        ".",
        "",
        "C:escape.csv",
        "x.html",
        " ",
        "...",
        "a" * 300 + ".csv",
    ],
)
def test_export_csv_rejects_invalid_filenames(filename, tmp_path, monkeypatch):
    export_dir = tmp_path / "exports"
    monkeypatch.setattr(reports, "EXPORT_DIR", str(export_dir))
    storage.clear()

    response = client.get("/reports/export.csv", params={"filename": filename})

    assert response.status_code == 400
    assert not any(tmp_path.rglob("*.csv"))
