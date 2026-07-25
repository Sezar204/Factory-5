.PHONY: help setup build test run lint format clean stop

help:
	@echo "Available commands:"
	@echo "  make setup    - Install dependencies"
	@echo "  make build    - Build all services"
	@echo "  make test     - Run all tests"
	@echo "  make run      - Run all services locally"
	@echo "  make lint     - Run linters"
	@echo "  make format   - Format code"
	@echo "  make clean    - Clean build artifacts"

setup:
	@echo "Setting up development environment..."
	@pip install -e ".[dev]"
	@pip install -e "services/template-service[dev]"
	@pnpm install

build:
	@echo "Building all services..."
	@pnpm run build
	@python -m build

test:
	@echo "Running tests..."
	@pnpm run test
	@pytest services/template-service/tests

run:
	@echo "Starting services..."
	@docker compose -f infra/docker/docker-compose.yml up -d
	@echo "Services started. Run 'make stop' to stop."

stop:
	@docker compose -f infra/docker/docker-compose.yml down

lint:
	@echo "Running linters..."
	@ruff check .
	@pnpm run lint

format:
	@echo "Formatting code..."
	@ruff format .
	@pnpm run format

clean:
	@echo "Cleaning..."
	@rm -rf dist/ build/ *.egg-info .pytest_cache .ruff_cache
	@pnpm run clean
