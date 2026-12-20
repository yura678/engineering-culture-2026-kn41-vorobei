# Пошук звернень у черзі за темою консультації (#3)

## Завдання і промпт

Задача `#3`: додати параметр `q` до `GET /items` для пошуку підрядка в `title` без урахування регістру, сумісний із фільтром `status`, де порожній `q` не ламає запит і не фільтрує список, а пошук по `description` поза межами.

Промпт дослівно:

> У репозиторії e:\Projects\2026-2027\IK_ta_IKP\repo реалізуй задачу #3: додай параметр q до GET /items для пошуку підрядка в title без урахування регістру. Пошук має працювати разом із фільтром status, порожній q не повинен ламати запит і фільтрувати список, потрібен тест на різні регістри. Пошук по description не потрібен. Поверни короткий перелік змінених файлів і що зробив.

## Що видав асистент

- У `src/app/main.py` до `list_items` (`GET /items`) додано `q: str | None = None` і перевірку `if q:` із фільтрацією за входженням `q.casefold()` у `item.title.casefold()` (без `.strip()` і після фільтра `status`).
- У `tests/test_search.py` додано 4 тести: `test_search_matches_title_case_insensitively`, `test_search_does_not_match_description`, `test_search_combines_with_status_filter` і `test_empty_search_query_returns_unfiltered_list` (перевіряє лише `q=""`, без пробілів).
- Файли `README.md`, `incident.log`, наявні тести й `.github/workflows` асистент не чіпав; `ruff check .`, `ruff format --check .` і `pytest` (`92 passed in 3.59s`) пройшли.

## Що виправив руками

- У `src/app/main.py` замінив `if q:` і `q.casefold()` на `query = (q or "").strip()` з перевіркою `if query:` і `query.casefold()`, щоб запити з одних пробілів (`GET /items?q=%20%20`) повертали весь список.
- У `tests/test_search.py` додав у `test_empty_search_query_returns_unfiltered_list` перевірку `GET /items` із `params={"q": "  "}`.
- У `README.md` оновив рядок `GET /items` (додав `?q=текст`) і кількість тестів (`92 passed`), відповідно до Definition of Done у `CONTRIBUTING.md`.

## Де інструмент помилився

- `src/app/main.py` (фільтр `if q:` без `.strip()`): на запит `GET /items?q=%20%20` асистент віддавав `200 []` замість повного списку записів, а `tests/test_search.py` цього не ловив, бо перевіряв лише `q=""`. Виявив перевіркою через `TestClient` і виправив додаванням `.strip()` та нової перевірки в тесті.
- `README.md`: асистент не оновив документацію API та кількість тестів, хоча Definition of Done у `CONTRIBUTING.md` цього вимагає для змін API (у промпті я про `README.md` окремо не нагадав, тож це спільна прогалина).
- Окремо в отриманому патчі звітів CSV (`docs/ai-review.md`): у `src/app/reports.py:31` інструмент викликав неіснуючий метод `writer.write_row`, причому коментар рядком вище стверджував, що такий метод існує й сам екранує значення; у `tests/test_reports.py:18` тест очищав сховище і пробігав цикл нуль разів; у `src/app/reports.py:65` параметр `filename` потрапляв у `os.path.join` без перевірки виходу за межі `exports/`; на рядку `src/app/reports.py:35` з'явилися зайві класи заради одного формату CSV. Три проблеми в коді виправлено в `src/app/reports.py`, порожній тест замінено в `tests/test_reports.py`, де додатково покрито експорт CSV і перевірку назви файлу (включно з path traversal).
