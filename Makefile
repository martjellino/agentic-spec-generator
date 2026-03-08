.PHONY: run worker install clean

# Run the FastAPI server
run:
	uv run uvicorn main:app --reload

# Run the Celery worker (Windows solo pool)
worker:
	uv run celery -A celery_app worker --loglevel=info -P solo

# Install dependencies
install:
	uv pip install -r requirements.txt

# Clean __pycache__ and secondary files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf .uv
