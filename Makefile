.PHONY: install seed index setup test test-unit lint demo api docker-build docker-run clean

install:
	pip install -e ".[dev]"

seed:
	python run.py seed

index:
	python run.py index

setup: seed index

# Unit tests only (no chromadb / network needed)
test-unit:
	pytest tests/ -v -m "not integration" --cov=mcp_agent --cov-report=term-missing

# All tests, including the integration test (downloads the embedding model)
test:
	pytest tests/ -v --cov=mcp_agent --cov-report=term-missing

lint:
	ruff check .

demo:
	python run.py demo

api:
	python run.py api

docker-build:
	docker build -t mcp-customer-support-agent .

docker-run:
	docker compose up

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache .coverage logs/*.log metrics/*.json
