"""Регресійні тести для src/app/archive.py (ротація вікна останніх звернень)."""

import sys
from concurrent.futures import ThreadPoolExecutor

from app.archive import WINDOW_SECONDS, RecentWindow


def test_window_returns_average_every_third_call():
    recent = RecentWindow()

    assert recent.observe(2) is None
    assert recent.observe(4) is None
    assert recent.observe(6) == 4.0


def test_window_rotation_does_not_raise_zero_division():
    recent = RecentWindow()
    recent.observe(10)
    recent.observe(20)
    recent.observe(30)
    recent._started -= WINDOW_SECONDS + 1

    results = [recent.observe(i) for i in range(1, 10)]

    assert results == [None, None, 2.0, None, None, 3.5, None, None, 5.0]


def test_window_resets_only_once_per_interval():
    recent = RecentWindow()
    recent.observe(100)
    recent.observe(200)
    recent.observe(300)
    recent._started -= WINDOW_SECONDS + 1

    assert recent.observe(3) is None
    assert recent.observe(6) is None
    assert recent.observe(9) == 6.0


def test_window_subsequent_rotation_clears_old_values():
    recent = RecentWindow()
    recent.observe(10)
    recent.observe(20)
    recent.observe(30)

    recent._started -= WINDOW_SECONDS + 1
    assert recent.observe(4) is None
    assert recent.observe(8) is None
    assert recent.observe(12) == 8.0

    recent._started -= WINDOW_SECONDS + 1
    assert recent.observe(30) is None
    assert recent.observe(60) is None
    assert recent.observe(90) == 60.0


def test_window_is_thread_safe_under_concurrent_rotations(monkeypatch):
    monkeypatch.setattr("app.archive.WINDOW_SECONDS", 0)
    recent = RecentWindow()

    def worker() -> None:
        for _ in range(20_000):
            recent.observe(1)

    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(worker) for _ in range(4)]
        for future in futures:
            future.result()
    finally:
        sys.setswitchinterval(interval)

    assert recent._calls == 80_000
