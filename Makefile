.PHONY: dev backend frontend install install-backend install-frontend test test-backend lint build docker-up docker-down smoke

install: install-backend install-frontend

install-backend:
	cd backend && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

install-frontend:
	cd frontend && npm install

dev:
	@echo "Run these in two terminals (or use 'make docker-up'):"
	@echo "  make backend"
	@echo "  make frontend"

backend:
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000

frontend:
	cd frontend && npm run dev

test: test-backend

test-backend:
	cd backend && . .venv/bin/activate && python -m pytest tests/ -q

lint:
	cd frontend && npm run lint

build:
	cd frontend && npm run build

docker-up:
	docker compose up --build

docker-down:
	docker compose down

smoke:
	bash scripts/smoke_test.sh
