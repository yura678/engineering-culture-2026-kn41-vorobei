# Рев'ю патча звітів CSV

Номери рядків нижче вказані для початкового коміту патча до виправлень.

## Знахідка 1. Порожній тест експорту

Що не так. `tests/test_reports.py:18` (`test_export_contains_every_item`) очищає сховище викликом `storage.clear()` і далі перебирає `storage.list_all()`, який уже порожній.

Чим загрожує. Цикл із `assert item.title in output` виконується нуль разів, тому тест проходить зеленим навіть тоді, коли `build_csv` падає на будь-якому непорожньому списку записів.

Як перевірено. Запуск `.\.venv\Scripts\python.exe -m pytest tests/test_reports.py -q` на початковому модулі дав `2 passed in 0.63s`, а після `storage.clear()` у цьому самому сценарії `len(storage.list_all())` дорівнює `0`.

## Знахідка 2. Виклик неіснуючого методу `writer.write_row`

Що не так. `src/app/reports.py:31` викликає `writer.write_row(_as_row(item))`, тоді як `csv.writer` зі стандартної бібліотеки має метод `writerow` без підкреслення (коментар на рядку 30 описує неіснуючий метод).

Чим загрожує. Кожен запит `GET /reports/export.csv` при наявності хоча б одного запису в черзі завершується помилкою `500` і винятком `AttributeError`.

Як перевірено. Перевірка `hasattr(csv.writer(io.StringIO()), "write_row")` повернула `False`; у тимчасовому каталозі `POST /items` із назвою `"Запит щодо Git"` і подальший `GET /reports/export.csv` через `TestClient` дали статус `500` і виняток `AttributeError: '_csv.writer' object has no attribute 'write_row'`.

## Знахідка 3. Запис файлу за межі теки експорту (path traversal)

Що не так. `src/app/reports.py:65` передає query-параметр `filename` напряму в `os.path.join(EXPORT_DIR, filename)` і відкриває файл на запис без жодної перевірки шляху чи назви.

Чим загрожує. Будь-який клієнт через `filename=../...` або абсолютний шлях може створити або перезаписати файл за межами `exports/` у межах прав процесу.

Як перевірено. У тимчасовій робочій теці на порожньому сховищі запит `GET /reports/export.csv?filename=../escape-check.csv` через `TestClient` повернув `200`, а файл `escape-check.csv` з'явився в корені робочої теки замість `exports/escape-check.csv`.

## Знахідка 4. Зайва абстракція для єдиного формату CSV

Що не так. `src/app/reports.py:35` оголошує абстрактний базовий клас `ReportFormatter`, підклас `CsvReportFormatter` (рядок 40) і фабрику `ReportFormatterFactory` (рядок 45) для одного виклику `build_csv`.

Чим загрожує. Зміна формату CSV зачіпає лише `build_csv`, але будь-яка зміна сигнатури `render` (наприклад, додавання фільтра чи переліку колонок) змушує правити два класи (`ReportFormatter`, `CsvReportFormatter`) і місце виклику, що ускладнює читання й підтримку модуля без жодної вимоги на кілька форматів.

Як перевірено. Перегляд `src/app/reports.py` показує єдиний ключ `"csv"` у `_registry` і єдиний виклик `ReportFormatterFactory.create("csv").render(...)` у функції `export_csv`.
