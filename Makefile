# Запуск тестов
tests:
	docker-compose --profile test run --rm test pytest tests/ && docker-compose --profile test down -v

# Запуск тестов с пересборкой
tests-build:
	docker-compose --profile test build
	docker-compose --profile test run --rm test pytest tests/
	docker-compose --profile test down -v

# Запуск прода
up:
	docker-compose --profile prod up -d

# Остановка прода
down:
	docker-compose --profile prod down

# Запуск прода с пересборкой
build:
	docker-compose --profile prod up --build -d

# Применение миграций к прод-базе
migrate:
	docker-compose run --rm migrate alembic upgrade head

# Применение миграций к тест-базе
migrate-tests:
	docker-compose run --rm migrate_test alembic upgrade head


# Проверка кода с помощью Ruff
ruff_check:
	docker-compose exec web ruff check .
