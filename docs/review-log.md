# Журнал рев'ю

## ЛР3

Таблиці ротації на момент виконання роботи ще не було, тому для рев'ю взято обидва запасні pull request курсу.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Знайшов помилку зрізу `items[offset:limit]` замість `items[offset : offset + limit]`, відсутню валідацію від'ємних `limit`/`offset` на `422`, слабкий тест на обмеження ліміту та повторний виклик `storage.list_all()`.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Знайшов використання повної моделі `ItemCreate` замість часткового оновлення, створення нового запису замість `404` для відсутнього `id`, обчислення `datetime.now(UTC)` при імпорті в аргументі за замовчуванням та прямий доступ до приватного `storage._items`.
