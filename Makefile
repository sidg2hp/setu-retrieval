.PHONY: check test serve
check:
	uv run ruff check src tests
	uv run pytest
test:
	uv run pytest
serve:
	uv run uvicorn setu.api:app --host 127.0.0.1 --port 8765 --no-access-log
