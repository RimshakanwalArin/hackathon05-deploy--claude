# Phase V Advanced Cloud Deployment
# Convenience Commands for Local Development

.PHONY: help setup up down logs health clean test lint format

help:
	@echo "Phase V Advanced Cloud Deployment - Development Commands"
	@echo ""
	@echo "Setup & Running:"
	@echo "  make setup        Install dependencies and setup environment"
	@echo "  make up           Start Docker Compose services"
	@echo "  make down         Stop Docker Compose services"
	@echo "  make health       Check health of services"
	@echo "  make logs         View Docker Compose logs"
	@echo "  make clean        Stop services and remove volumes"
	@echo ""
	@echo "Development:"
	@echo "  make lint         Run linters (Python, JavaScript)"
	@echo "  make format       Format code (black, isort, prettier)"
	@echo "  make test         Run unit and integration tests"
	@echo ""

setup:
	@echo "Setting up environment..."
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env"; fi
	@python -m venv venv
	@. venv/bin/activate && pip install -r requirements.txt
	@echo "✓ Environment setup complete"
	@echo "Activate virtual environment: source venv/bin/activate"

up:
	@echo "Starting Docker Compose services..."
	docker-compose up -d
	@echo "Waiting for services to be healthy..."
	@sleep 5
	@./docker/health-check.sh || true
	@echo "✓ Services started"

down:
	@echo "Stopping Docker Compose services..."
	docker-compose down

logs:
	docker-compose logs -f

health:
	./docker/health-check.sh

clean:
	@read -p "⚠️  Remove all containers and volumes? (y/N) " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker-compose down -v; \
		echo "✓ Cleanup complete"; \
	fi

test:
	@echo "Running tests..."
	pytest services/ -v

lint:
	@echo "Running linters..."
	flake8 services/ --max-line-length=100
	black --check services/
	isort --check-only services/

format:
	@echo "Formatting code..."
	black services/
	isort services/

.DEFAULT_GOAL := help
