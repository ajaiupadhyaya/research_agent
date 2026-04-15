PYTHON ?= python3.11
VENV ?= .venv
ACTIVATE = . $(VENV)/bin/activate

.PHONY: venv install test lint run-once full-cycle flow-dev frontend-install frontend-dev frontend-build frontend-lint frontend-typecheck sync-outputs

venv:
	$(PYTHON) -m venv $(VENV)

install:
	$(ACTIVATE) && pip install --upgrade pip && pip install -e .[dev]

test:
	$(ACTIVATE) && pytest -q

lint:
	$(ACTIVATE) && ruff check .

run-once:
	$(ACTIVATE) && python run_once.py --topic macro

# Runs ingest + agent + publish for all default topics, refreshes manifest, syncs to portfolio/public/research.
full-cycle:
	$(ACTIVATE) && python -c "from scheduler.flows import full_cycle; full_cycle()"

flow-dev:
	@echo "Alias for full-cycle (all topics). For Prefect UI: prefect server start"
	$(ACTIVATE) && python -c "from scheduler.flows import full_cycle; full_cycle()"

sync-outputs:
	$(ACTIVATE) && python -m scheduler.sync_outputs --mode symlink

frontend-install:
	cd portfolio && npm install

frontend-dev:
	cd portfolio && npm run dev

frontend-build:
	cd portfolio && npm run build

frontend-lint:
	cd portfolio && npm run lint

frontend-typecheck:
	cd portfolio && npm run typecheck
