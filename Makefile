#!/usr/bin/env bash

.PHONY: help backend frontend dev-setup clean test run-backend run-frontend

help:
	@echo "LaFund Dashboard - Available Commands"
	@echo "====================================="
	@echo "make dev-setup    - Set up dev containers and dependencies"
	@echo "make run-backend  - Start FastAPI backend"
	@echo "make run-frontend - Start React frontend"
	@echo "make test         - Run tests"
	@echo "make clean        - Remove build artifacts"
	@echo ""

dev-setup:
	@echo "Setting up development environment..."
	@echo "Backend dependencies already installed via dev container"
	@echo "Frontend: run 'cd frontend && npm install'"

run-backend:
	cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm start

test:
	cd backend && pytest

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	cd frontend && npm run build 2>/dev/null || true
	@echo "Clean complete"
