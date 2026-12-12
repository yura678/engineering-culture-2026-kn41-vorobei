FROM python:3.12-slim

WORKDIR /app

# Конфігурація передається через змінні оточення, а не через .env в образі.
# APP_HOST=0.0.0.0 відкриває сервіс назовні контейнера, PYTHONPATH вказує на src/.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності встановлюються окремим шаром до копіювання коду для кешування збірки.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# В образ потрапляє лише вихідний код сервісу, без локальних конфігів і кешів.
COPY src/ ./src/

# Процес усередині контейнера працює від непривілейованого користувача, не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Оголошуємо порт і запускаємо ту саму точку входу, що й make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
