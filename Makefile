# PRITHVI Developer Commands

.PHONY: up down test lint seed

up:
	@echo "Starting PRITHVI Docker infrastructure..."
	cd devops/docker && docker-compose up -d

down:
	@echo "Stopping PRITHVI Docker infrastructure..."
	cd devops/docker && docker-compose down

test:
	@echo "Running backend test suite..."
	pytest apps/backend/tests/

seed:
	@echo "Seeding PostGIS database..."
	python services/data-platform/etl.py

lint:
	@echo "Linting Python code..."
	flake8 apps/ packages/ services/
