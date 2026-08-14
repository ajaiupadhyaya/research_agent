.PHONY: install test run-once start-prefect dev-site build-site full-cycle lint

install:
	uv sync && cd portfolio && npm install

test:
	uv run pytest tests/

run-once:
	uv run python run_once.py --topic macro

start-prefect:
	uv run prefect server start

dev-site:
	cd portfolio && npm run dev

build-site:
	cd portfolio && npm run build

full-cycle:
	uv run python -c "from scheduler.flows import full_cycle; full_cycle()"

lint:
	uv run ruff check .
