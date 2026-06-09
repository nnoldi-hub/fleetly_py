.DEFAULT_GOAL := help

.PHONY: help dev stop logs migrate migrate-create test lint format clean

help: ## Afișează această listă de comenzi
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

dev: ## Pornește toate serviciile în mod development
	docker compose up --build

dev-bg: ## Pornește toate serviciile în background
	docker compose up --build -d

stop: ## Oprește toate serviciile
	docker compose down

stop-clean: ## Oprește și șterge volumele (resetare completă DB)
	docker compose down -v

logs: ## Afișează logurile tuturor serviciilor
	docker compose logs -f

logs-backend: ## Afișează logurile backend-ului
	docker compose logs -f backend

prod-up: ## Pornește în modul producție
	docker compose -f docker-compose.prod.yml up -d

prod-down: ## Oprește producție
	docker compose -f docker-compose.prod.yml down

prod-logs: ## Loguri producție
	docker compose -f docker-compose.prod.yml logs -f

prod-migrate: ## Rulează migrații în producție
	docker compose -f docker-compose.prod.yml exec backend alembic upgrade head

prod-backup: ## Backup manual PostgreSQL producție
	docker compose -f docker-compose.prod.yml exec backup /backup_postgres.sh

migrate: ## Rulează toate migrațiile Alembic
	docker compose exec backend alembic upgrade head

migrate-create: ## Creează o nouă migrație (folosire: make migrate-create MSG="descriere")
	docker compose exec backend alembic revision --autogenerate -m "$(MSG)"

migrate-down: ## Rollback ultima migrație
	docker compose exec backend alembic downgrade -1

test: ## Rulează testele backend
	docker compose exec backend pytest tests/ -v --cov=app --cov-report=term-missing

test-fast: ## Rulează testele fără coverage (mai rapid)
	docker compose exec backend pytest tests/ -v

test-e2e: ## Rulează testele E2E Playwright (frontend trebuie să ruleze pe localhost:3000)
	cd frontend && npx playwright test

test-security: ## Rulează doar testele de securitate
	docker compose exec backend pytest tests/test_security.py -v

create-test-db: ## Creează baza de date de test PostgreSQL
	docker compose exec postgres createdb -U fleetly fleetly_test 2>/dev/null || echo "DB deja există"

lint: ## Verifică codul (ruff + mypy)
	docker compose exec backend ruff check app/
	docker compose exec backend mypy app/

format: ## Formatează codul automat
	docker compose exec backend ruff format app/

shell-backend: ## Deschide shell în containerul backend
	docker compose exec backend bash

shell-db: ## Deschide psql în containerul PostgreSQL
	docker compose exec postgres psql -U fleetly -d fleetly

clean: ## Șterge fișierele cache Python
	find backend -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find backend -name "*.pyc" -delete 2>/dev/null || true
