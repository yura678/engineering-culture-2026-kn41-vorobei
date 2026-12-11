# Пайплайн

Нотатки щодо трьох дефектів у `.github/workflows/ci.yml`, які прийшли з викликом ЛР4 (`73e291f`) і були діагностовані в pull request `#20`.

## Дефект 1. Пайплайн не запускається на pull request

**Що було не так.** У блоці `on:` файлу `.github/workflows/ci.yml` був лише тригер `push` у гілку `main`, без `pull_request:`. Через це жоден job пайплайна `CI` не стартував під час відкриття чи оновлення PR, а в налаштуваннях required status checks для `main` не було контекстів `lint` і `test` для вибору.

**Як побачив.** Після пушу гілки `feat/tests-and-ci` (`73e291f`, `6c727a4`) і відкриття PR `#20` у вкладці Actions відпрацювали `Перевірка курсу` (`#48829939727`) та `Мутанти курсу` (`#48829926067`, `#48832103506`), але не з'явилося жодного прогону workflow `CI`.

**Як полагодив.** Додав `pull_request:` у секцію `on:` файлу `.github/workflows/ci.yml` (коміт `470bf4d` у PR `#20`):

```yaml
on:
  push:
    branches: [main]
  pull_request:
```

## Дефект 2. Job `lint` не забирає код репозиторію перед запуском

**Що було не так.** У `jobs.lint.steps` не було першого кроку `actions/checkout@v7`. Робочий каталог ранера залишався порожнім, тому навіть налаштування Python із `cache: pip` не знаходило `pyproject.toml`, і виконання падало ще до команди `make lint`.

**Як побачив.** На першому запуску `CI` на PR `#20` — прогін `#23` (`48833183518`, коміт `470bf4d`) — job `lint` впав за 5 секунд на кроці `Поставити Python` з помилкою:

```text
No file in /home/runner/work/engineering-culture-2026-kn41-vorobei/engineering-culture-2026-kn41-vorobei matched to [**/requirements.txt or **/pyproject.toml] for pip. Make sure you have checked out the target repository, or consider removing the cache step if there are no dependencies to cache.
```

**Як полагодив.** Додав крок `actions/checkout@v7` першим у `jobs.lint.steps` (коміт `7752a0b` у PR `#20`):

```yaml
      - name: Забрати код
        uses: actions/checkout@v7
```

Після цього в прогоні `#24` (`48833419982`) job `lint` пройшов успішно за 29 секунд.

## Дефект 3. Job `test` приховує падіння тестів через `continue-on-error`

**Що було не так.** На кроці `Тести` (`run: make test`) у job `test` стояв параметр `continue-on-error: true`. Через це ненульовий код повернення `pytest` ігнорувався на рівні job, і перевірка `test` завжди завершувалась зеленою навіть зі зламаними тестами.

**Як побачив.** У коміті `685e4ed` навмисно зламав `test_empty_items_list_returns_zero_for_local` у `tests/legacy/test_pricing_edges.py` і прогнав `CI` `#24` (`48833419982`). У логах кроку `Тести` всередині job `test` було зафіксовано падіння (`1 failed, 54 passed in 0.42s`, `make: *** [Makefile:32: test] Error 1`, `Process completed with exit code 2`), job `build` впав, але сам job `test` отримав статус `success`.

**Як полагодив.** Повернув правильну перевірку в тесті (`684ad06`) і видалив рядок `continue-on-error: true` з кроку `Тести` у `.github/workflows/ci.yml` (коміт `d93d411` у PR `#20`). На наступному прогоні `CI` `#25` (`48833689228`) усі три job (`lint`, `test`, `build`) відпрацювали зелено зі збереженням артефакта `coverage-html`.
