# Task Management System (FastAPI)

Контрольная работа №5 по дисциплине "Технологии разработки серверных приложений".

## Основные возможности
- REST API для управления задачами (CRUD).
- Имитация авторизации через заголовки `X-User-Id` и `X-User-Role`.
- Модульная архитектура с использованием `APIRouter` и внедрения зависимостей.
- WebSocket-чат с разделением по комнатам и ограничением длины сообщений.
- Интеграционные тесты для всех компонентов.
- Контейнеризация через Docker и Docker Compose.

## Установка и запуск (Локально)

1. Создайте виртуальное окружение:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Для Linux/macOS
   .venv\Scripts\activate     # Для Windows
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

3. Запустите приложение:
   ```bash
   uvicorn app.main:app --reload
   ```

4. Приложение будет доступно по адресу: [http://localhost:8000](http://localhost:8000)
   - Документация Swagger: [http://localhost:8000/docs](http://localhost:8000/docs)

## Тестирование

Запустите тесты с помощью `pytest`:
```bash
pytest
```

## Запуск через Docker

1. Соберите и запустите контейнеры:
   ```bash
   docker compose up --build
   ```

2. Проверьте работоспособность (healthcheck):
   ```bash
   curl http://localhost:8000/health
   ```

## Маршруты
- `GET /health` - Проверка состояния.
- `POST /tasks/` - Создание задачи (требует `X-User-Id`).
- `GET /tasks/` - Список задач текущего пользователя.
- `GET /rooms/{room_id}/users` - Список пользователей в WebSocket-комнате.
- `WS /ws/rooms/{room_id}?username=name` - WebSocket подключение.
- `GET /admin/stats` - Статистика для администраторов (требует `X-User-Role: admin`).
