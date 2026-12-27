.PHONY: help up down install ingest test lint format serve widget web clean

help:
	@echo "AI Front Desk - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install      Install all dependencies"
	@echo ""
	@echo "Development:"
	@echo "  make up           Start Postgres + pgvector"
	@echo "  make down         Stop Postgres"
	@echo "  make ingest       Ingest SparkleNest content"
	@echo ""
	@echo "Backend:"
	@echo "  make serve        Start FastAPI server"
	@echo "  make test         Run backend tests"
	@echo "  make lint         Lint backend code (ruff)"
	@echo "  make format       Format backend code (ruff)"
	@echo ""
	@echo "Frontend:"
	@echo "  make widget       Build React widget"
	@echo "  make web          Start Next.js demo site"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean        Remove __pycache__, .pytest_cache, etc."

up:
	docker compose up -d
	@echo "✓ Postgres + pgvector running on localhost:5432"

down:
	docker compose down

install:
	cd backend && python -m venv venv
	. backend/venv/bin/activate && pip install -r backend/requirements.txt
	cd widget && npm install
	cd web && npm install
	@echo "✓ All dependencies installed"

ingest:
	cd backend && . venv/bin/activate && python -m app ingest --client sparklenest --source ../clients/sparklenest/content
	@echo "✓ SparkleNest content ingested"

serve:
	cd backend && . venv/bin/activate && uvicorn app.main:app --reload
	@echo "Backend running at http://localhost:8000"

test:
	cd backend && . venv/bin/activate && pytest -v

lint:
	cd backend && . venv/bin/activate && ruff check .

format:
	cd backend && . venv/bin/activate && ruff format .

widget:
	cd widget && npm run build

web:
	cd web && npm run dev
	@echo "Demo site running at http://localhost:3000"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .venv -exec rm -rf {} + 2>/dev/null || true
	rm -rf backend/venv widget/node_modules widget/dist web/node_modules web/.next

# Shorthand for common workflows
dev-setup: up install
	@echo "✓ Development environment ready!"

dev-run: serve

docker-logs:
	docker compose logs -f postgres
