.PHONY: up down up_local_infra down_local_infra up_local_app


## Start all services in the background
up:
	docker compose up -d --build

## Stop and remove all services
down:
	docker compose down

up_local_infra:
	docker compose up -d ollama db
	@echo "Waiting for ollama to be ready..."
	@until docker compose exec ollama ollama list > /dev/null 2>&1; do sleep 1; done
	docker compose exec ollama ollama pull llama3.2

down_local_infra:
	docker compose down ollama db

up_local_app:
	cd app && \
	PG_DSN="postgresql://test:testpass@localhost:5440/test" \
	LLM_BASE_URL="http://localhost:11434/v1" \
	LLM_API_KEY="ollama" \
	LLM_MODEL="llama3.2" \
	uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

tests:
	uv run pytest
