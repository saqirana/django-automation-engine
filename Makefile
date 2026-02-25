.PHONY: help install dev test lint format migrations migrate shell clean docker-up docker-down

help:
	@echo "Django Automation Engine - Available Commands"
	@echo ""
	@echo "Development:"
	@echo "  make install         Install dependencies"
	@echo "  make dev             Run development servers (requires manual setup)"
	@echo "  make migrations      Create new migrations"
	@echo "  make migrate         Apply database migrations"
	@echo "  make shell           Open Django shell"
	@echo "  make clean           Clean up temporary files"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test            Run tests"
	@echo "  make test-cov        Run tests with coverage report"
	@echo "  make lint            Run linting checks"
	@echo "  make format          Format code with Black"
	@echo "  make isort           Sort imports with isort"
	@echo "  make quality         Run all quality checks"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up       Start Docker services"
	@echo "  make docker-down     Stop Docker services"
	@echo "  make docker-logs     View Docker logs"
	@echo "  make docker-migrate  Run migrations in Docker"
	@echo "  make docker-shell    Open Django shell in Docker"
	@echo ""
	@echo "Utilities:"
	@echo "  make db-backup       Backup database"
	@echo "  make db-restore      Restore database from backup"

install:
	pip install -r requirements-dev.txt

dev:
	@echo "Starting development servers..."
	@echo "Run in separate terminals:"
	@echo "  - python manage.py runserver"
	@echo "  - celery -A django_automation_engine worker --loglevel=info"
	@echo "  - celery -A django_automation_engine beat --loglevel=info"

migrations:
	python manage.py makemigrations

migrate:
	python manage.py migrate

shell:
	python manage.py shell

test:
	pytest --verbose

test-cov:
	pytest --cov=apps --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

lint:
	flake8 apps core config --max-line-length=120
	pylint apps/ --disable=all --enable=E,F

format:
	black apps config core tests

isort:
	isort apps config core tests

quality: lint format isort test-cov
	@echo "All quality checks passed!"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".DS_Store" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info

docker-up:
	docker-compose up -d
	@echo "Services started. Access at:"
	@echo "  API Docs:  http://localhost:8000/api/v1/docs/"
	@echo "  Admin:     http://localhost:8000/admin/"

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-migrate:
	docker-compose exec web python manage.py migrate

docker-shell:
	docker-compose exec web python manage.py shell

db-backup:
	@mkdir -p backups
	docker-compose exec db pg_dump -U automation_user automation_engine > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "Database backed up successfully"

db-restore:
	@if [ -z "$(FILE)" ]; then \
		echo "Usage: make db-restore FILE=backups/backup_YYYYMMDD_HHMMSS.sql"; \
	else \
		cat $(FILE) | docker-compose exec -T db psql -U automation_user automation_engine; \
		echo "Database restored from $(FILE)"; \
	fi

.DEFAULT_GOAL := help

