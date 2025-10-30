# pet-project-fastapi-marketplace-blog

# Блог маркетплейса

---

## Технологии и стек

- Python 3.12
- FastAPI
- SQLAlchemy Async ORM
- Alembic (миграции)
- PostgreSQL
- Minio (хранение файлов)
- Redis (брокер для Celery)
- Celery (фоновые задачи)
- Poetry (управление зависимостями)
- Docker + Docker Compose
- Pytest (тестирование)
- Ruff (линтинг)

---

## Запуск проекта

### 1. Клонирование репозитория

```bash
git clone https://github.com/kucheriina/pet-project-fastapi-marketplace-blog.git
cd pet-project-fastapi-marketplace-blog
```

### 2. Копирование и настройка .env

Скопируйте файл .env.example в .env и при необходимости измените настройки (например, параметры подключения к базе):

```bash
cp .env.example .env
```

Аналогично для тестов:
```bash
cp .env.example .env.test
```

### 3. Запуск через Makefile

Запустите все сервисы:

```bash
make up
```

Для запуска с пересборкой:

```bash
make build
```

Приложение будет доступно по адресу:
http://localhost:8000


## Применение миграций

При старте приложения автоматически применяются миграции

Если нужно вручную создать и применить миграции, выполните:

```bash
make migrate
```

Аналогично для тестов:
```bash
make migrate-tests
```

## Тестирование

Запустить тесты можно командой:

```bash
make tests
```

## Линтинг

Проверка кода с помощью Ruff:

```bash
make ruff_check
```

## API

Все ответы и ошибки возвращаются в формате JSON.

### Статьи (articles)

#### Создать статью

POST /articles/create

Параметры (multipart/form-data):

    • `title` (string) — заголовок
    • `content` (string) — текст статьи
    • `category_id` (integer) — ID категории
    • `preview_url` (file) — изображение

#### Пример запроса:

```bash
curl -X POST \
  -F "title=Новая статья" \
  -F "content=Текст статьи" \
  -F "category_id=1" \
  -F "preview_url=@/path/to/image.png" \
  http://localhost:8000/articles/
```

Ответ:
```json
{
  "id": 1,
  "title": "Новая статья",
  "content": "Текст статьи",
  "category_id": 1,
  "preview_url": "http://localhost:9000/images/<file>",
  "created_at": "2025-06-28T12:00:00",
  "updated_at": "2025-06-28T12:00:00"
}
```

#### Получить список статей

GET /articles/

Параметры (query):

    • page_number (integer) — Номер страницы
    • page_size (integer) — Размер страницы
    • search (string) — Поиск по содержимому
    • category_id (integer) — Фильтрация по категории

#### Пример запроса:

```bash
curl -X GET "http://localhost:8000/articles/?page_number=1&page_size=5&search=Текст"
```

Ответ:
```json
{
  "total": 1,
  "page_number": 1,
  "page_size": 5,
  "items": [
    {
      "id": 1,
      "title": "Моя статья",
      "content": "Текст статьи",
      "preview_url": "http://minio/images/uuid.jpg",
      "category_id": 1
    }
  ]
}
```

#### Редактировать статью

PATCH /articles/{id}

Параметры (form-data):

    •	title (string, optional) — Новый заголовок
	•	content (string, optional) — Новое содержимое
	•	category_id (integer, optional) — ID категории
	•	preview_url (file, optional) — Новое изображение

#### Пример запроса:

```bash
curl -X PATCH -F "title=Обновленный заголовок" http://localhost:8000/articles/1
```

Ответ:
```json
{
  "id": 1,
  "title": "Обновленный заголовок",
  "content": "Текст статьи",
  "preview_url": "http://minio/images/uuid.jpg",
  "category_id": 1
}
```

#### Удалить статью

DELETE /articles/{id}

#### Пример запроса:

```bash
curl -X DELETE http://localhost:8000/articles/1
```

Ответ: HTTP 204 No Content

### Категории (categories)

#### Создать категорию

POST /categories/create

Параметры:

    • name (string) — Название категории

#### Пример запроса:

```bash
curl -X POST -H "Content-Type: application/json" -d '{"name":"Технологии"}' http://localhost:8000/categories/create
```

Ответ:
```json
{
  "id": 1,
  "name": "Технологии"
}
```

#### Получить список категорий

GET /categories/

Параметры:

    • id — ID бронирования в URL

#### Пример запроса:

```bash
curl -X GET http://localhost:8000/categories/
```

Ответ:
```json
{
    "id": 1,
    "name": "Технологии"
  }
```

#### Пользователи (users)

### Регистрация пользователя

POST /users/register

Параметры (JSON):

    •	email (string) — Email пользователя
	•	phone_number (string) — Номер телефона
	•	full_name (string) — Полное имя
	•	password (string) — Пароль

#### Пример запроса:

```bash
curl -X POST -H "Content-Type: application/json" -d '{"email":"user@example.com","phone_number":"79001234567","full_name":"Иван Иванов","password":"password123"}' http://localhost:8000/users/register
```

Ответ:
```json
{
  "id": 1,
  "email": "user@example.com",
  "phone_number": "79001234567",
  "name": "Иван Иванов"
}
```

### Вход пользователя

POST /users/login

Параметры (form-data):

    •	username (string) — Email
	•	password (string) — Пароль

#### Пример запроса:

```bash
curl -X POST -d "username=user@example.com" -d "password=password123" http://localhost:8000/users/login
```

Ответ:
```json
{
  "message": "Login successful"
}
```

### Выход пользователя

POST /users/logout

#### Пример запроса:

```bash
curl -X POST http://localhost:8000/users/logout
```

Ответ:
```json
{
  "message": "Logged out successfully"
}
```

### Получить текущего пользователя

GET /users/me

#### Пример запроса:

```bash
curl -X GET http://localhost:8000/users/me
```

Ответ:
```json
{
  "id": 1,
  "email": "user@example.com",
  "phone_number": "79001234567",
  "name": "Иван Иванов"
}
```

### Подтвердить email

GET /users/verify

Параметры (query):

    •	token (string) — Токен подтверждения

#### Пример запроса:

```bash
curl -X GET "http://localhost:8000/users/verify?token=abcdef123456"
```

Ответ:
```json
{
  "message": "Email verified successfully"
}
```

### Редактировать данные текущего пользователя

PATCH /users/me

Параметры (JSON):

    •	email (string, optional) — Новый Email
	•	phone_number (string, optional) — Новый телефон
	•	full_name (string, optional) — Новое имя

#### Пример запроса:

```bash
curl -X PATCH -H "Content-Type: application/json" -d '{"full_name":"Иван Иванов"}' http://localhost:8000/users/me
```

Ответ:
```json
{
  "email": "user@example.com",
  "phone_number": "79001234567",
  "name": "Иван Иванов"
}
```

### Сменить пароль

PATCH /users/me/change_password

Параметры (JSON):

    •	old_password (string) — Старый пароль
	•	new_password (string) — Новый пароль

#### Пример запроса:

```bash
curl -X PATCH -H "Content-Type: application/json" -d '{"old_password":"password123","new_password":"newpassword456"}' http://localhost:8000/users/me/change_password
```

Ответ:
```json
{
  "message": "Пароль успешно изменен"
}
```

### Удалить текущего пользователя

DELETE /users/me

#### Пример запроса:

```bash
curl -X DELETE http://localhost:8000/users/me
```

Ответ:
```json
{
  "message": "Пользователь успешно удален"
}
```

### Получить пользователя по ID (только для админов)

GET /users/{user_id}

#### Пример запроса:

```bash
curl -X GET http://localhost:8000/users/1
```

Ответ:
```json
{
  "id": 1,
  "email": "user@example.com",
  "phone_number": "79001234567",
  "name": "Иван Иванов"
}
```

### Получить список пользователей (только для админов)

GET /users/

Параметры (query):

    •	page (integer) — Номер страницы (по умолчанию 1)

#### Пример запроса:

```bash
curl -X GET "http://localhost:8000/users/?page=1"
```

Ответ:
```json
[
  {
    "id": 1,
    "email": "user@example.com",
    "phone_number": "79001234567",
    "name": "Иван Иванов"
  }
]
```

## Структура проекта

    •	src/app/api/ — маршруты API
	•	src/app/models/ — модели SQLAlchemy
	•	src/app/schemas/ — Pydantic схемы
	•	src/app/services/ — сервисы (авторизация, логика)
	•	src/app/core/ — инициализация Minio, настройки
	•	src/app/middleware/ — middleware
	•	src/app/tasks/ — задачи Celery
	•	migrations/ — Alembic миграции
	•	Dockerfile и docker-compose.yml — контейнеризация
	•	.env.example — пример настроек окружения
