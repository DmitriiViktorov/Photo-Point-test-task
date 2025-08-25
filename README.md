# Notification Service

Микросервис для отправки уведомлений пользователям через **Email → SMS → Telegram**  
с поддержкой фолбэков и повторных попыток. Если сообщение не удалось доставить через один канал — сервис пробует следующий.

---

## Назначение

Проект демонстрирует продакшен-подход к реализации сервиса уведомлений:
- постановка задач в очередь (Celery + Redis),
- надёжная доставка с повторными попытками,
- fallback по каналам,
- хранение истории в БД,
- асинхронные провайдеры (SMTP, Twilio, Telegram Bot API),
- окружение в Docker.

---

## Используемые технологии

- [FastAPI](https://fastapi.tiangolo.com/) — REST API
- [Celery](https://docs.celeryq.dev/) — обработка задач
- [Redis](https://redis.io/) — брокер задач
- [PostgreSQL](https://www.postgresql.org/) — база данных
- [SQLAlchemy (async)](https://docs.sqlalchemy.org/) — ORM
- [Docker Compose](https://docs.docker.com/compose/) — оркестрация
- [Flower](https://flower.readthedocs.io/) — мониторинг задач

---

## Установка и запуск

> Требуется только установленный **Docker** и **Docker Compose**.

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/DmitriiViktorov/Photo-Point-test-task.git
   cd Photo-Point-test-task

2. Скопируйте .env.example → .env и при необходимости измените значения (SMTP, Twilio, Telegram).
   Для тестового запуска можно оставить как есть — реальные креды не обязательны.

3. Запустите сервис:
   ```bash
    docker compose up --build

4. После запуска будут доступны:
   - API: http://localhost:8000/docs
   - Flower (мониторинг задач): http://localhost:5555

## Порты сервисов

Чтобы не конфликтовать с локальными установками PostgreSQL и Redis, сервисы внутри Docker проброшены на соседние порты:

| Сервис   | В контейнере | На хосте |
| -------- | ------------ | -------- |
| API      | 8000         | 8000     |
| Postgres | 5432         | 5433     |
| Redis    | 6379         | 6380     |
| Flower   | 5555         | 5555     |


## Эндпоинты

POST /notify

Отправка уведомления.
Пример запроса:
```json
{
  "user_id": "42",
  "message": "Добро пожаловать!",
  "channels": ["email", "sms", "telegram"],
  "recipient": {
    "email": "user@example.com",
    "phone": "+79001234567",
    "telegram_chat_id": "123456789"
  }
}
```

Пример ответа:
```json
{
  "notification_id": 1,
  "status": "queued"
}
```


## Пример использования

1. Сделать POST-запрос (через Swagger, curl или Postman).
2. В логах worker увидеть попытки доставки и ошибки/успех.
3. Проверить таблицы в базе:
   - notifications — статус уведомления,
   - delivery_attempts — история попыток доставки.
