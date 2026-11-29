# booking-service

Учебный сервис бронирования, который будет развиваться на протяжении курса.
Сейчас это скелет Python-пакета с зависимостями под управлением Poetry (Python 3.13).

## Запуск

```bash
poetry install
poetry run litestar --app booking_service.main:app run --reload
```

API будет доступен на http://127.0.0.1:8000 (проверка: `curl localhost:8000/health`),
Swagger UI — на http://127.0.0.1:8000/schema/swagger. Пока данные хранятся в памяти
и пропадают при перезапуске.

## Локальный запуск

Нужны установленные и запущенные Docker и Docker Compose. Окружение состоит из PostgreSQL 16 и Redis 7.

1. Создайте файл с переменными окружения из примера (при необходимости поменяйте пароль и порты):

   ```bash
   cp .env.example .env
   ```

   Замените `JWT_SECRET_KEY` в `.env` на случайную строку (ключ подписи JWT-токенов):

   ```bash
   python3 -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. Поднимите сервисы в фоне:

   ```bash
   docker compose up -d
   ```

3. Проверьте, что всё работает: у `postgres` и `redis` должен быть статус `healthy`.

   ```bash
   docker compose ps
   docker compose exec postgres psql -U booking -d booking -c "select version();"
   docker compose exec redis redis-cli ping
   ```

   Последняя команда должна ответить `PONG`. Подключиться к базе с хоста можно так
   (пароль — `POSTGRES_PASSWORD` из `.env`):

   ```bash
   psql -h localhost -p 5432 -U booking -d booking
   ```

4. Примените миграции базы данных (строка подключения собирается из `.env`):

   ```bash
   poetry run alembic upgrade head
   ```

   Создайте роли и демо-пользователей: на них ссылаются `owner_id` объектов и
   `client_id` броней (скрипт можно запускать повторно):

   ```bash
   poetry run python -m booking_service.cli.seed_users
   ```

   Администратора через `POST /auth/register` не создать — для этого есть скрипт
   (пароль спросит интерактивно):

   ```bash
   poetry run python -m booking_service.cli.create_admin --email admin@example.com
   ```

   Откатить последнюю миграцию: `poetry run alembic downgrade -1`.
   Новая миграция после изменения моделей:
   `poetry run alembic revision --autogenerate -m "описание"`.

5. Остановите окружение:

   ```bash
   docker compose down
   ```

   Данные PostgreSQL хранятся в именованном томе `postgres_data` и переживают `docker compose down`.
   Чтобы удалить их полностью, используйте `docker compose down -v`.

Если порт 5432 или 6379 уже занят (например, локальным PostgreSQL), поменяйте `POSTGRES_PORT`
или `REDIS_PORT` в `.env` и используйте новый порт в командах подключения.
