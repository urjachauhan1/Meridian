.PHONY: dev test migrate seed build

dev:
	docker compose up --build

dev-backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest -v

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python scripts/seed.py

build:
	docker compose build

down:
	docker compose down

logs:
	docker compose logs -f
