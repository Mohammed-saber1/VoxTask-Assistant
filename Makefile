# ──────────────────────────────────────────────────────────────────────────
# Personal Assistant Voice Agent — Makefile
# ──────────────────────────────────────────────────────────────────────────

.PHONY: setup run test lint train clean

## Install all dependencies
setup:
	pip install -r requirements.txt

## Start the FastAPI development server
run:
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

## Run the test suite
test:
	python -m pytest tests/ -v --tb=short

## Lint the codebase with ruff
lint:
	python -m ruff check src/ api/ tests/ --select E,F,I

## Run the training pipeline (placeholder)
train:
	python -c "from src.pipelines.training_pipeline import run_training_pipeline; run_training_pipeline()"

## Remove cached / generated files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache htmlcov
