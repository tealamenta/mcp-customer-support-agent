.PHONY: install seed index test lint demo api docker-build docker-run clean

install:
	pip install -r requirements.txt

seed:
	python run.py seed

index:
	python run.py index

setup: seed index

test:
	pytest tests/ -v --cov=src --cov-report=term-missing

lint:
	ruff check src/

demo:
	python run.py demo

api:
	python run.py api

docker-build:
	docker build -t mcp-customer-support-agent .

docker-run:
	docker-compose up

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .coverage logs/* metrics/*
