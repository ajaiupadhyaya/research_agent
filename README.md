# Research Agent

Local-first autonomous research pipeline that ingests multi-source data, runs a multi-node reasoning graph on Ollama, renders publication PDFs with charts, and serves them through a Next.js portfolio.

## Pipeline

1. `ingest` fetches data from news, RSS, Reddit, arXiv, market, and macro sources.
2. `db` stores raw items and tracks processing/publications/runs in SQLite.
3. `agent` runs a LangGraph loop: research → analysis → writer → critic → revise (up to **two** rewrite passes after the first draft, i.e. up to three writer passes total when the critic requests `needs_revision`).
4. `render` creates chart images and a publication PDF.
5. `scheduler` orchestrates ingestion/topic/full-cycle runs, **regenerates `outputs/manifest.json`**, and syncs to the site (`OUTPUT_SYNC_MODE`: `symlink` or `copy`).
6. `portfolio` reads `manifest.json` and renders topic/publication pages.

## Environment

- Copy [`.env.example`](.env.example) to `.env`. **`scheduler` and `run_once` load `.env` automatically** via `scheduler/env.py` (no need to `export` vars by hand).
- `OUTPUT_SYNC_MODE` (default `symlink`): after each successful topic run, outputs are linked or copied into `SITE_DIR` (see `.env.example`).

## Local Setup (venv-first)

### 1) Install system prerequisites

- Python 3.11+
- Node.js **20+** (required for Next.js 14; use `nvm` or similar)
- Ollama
- WeasyPrint native deps on macOS:
  - `brew install cairo pango`

### 2) Pull local model

```bash
ollama pull qwen2.5:14b-instruct-q4_K_M
```

### 3) Create and activate virtual environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### 4) Install backend dependencies

```bash
pip install --upgrade pip
pip install -e .[dev]
```

### 5) Configure environment

```bash
cp .env.example .env
```

Fill API keys in `.env`. Missing keys are handled gracefully by skipping those sources.

### 6) Install frontend dependencies

```bash
cd portfolio
npm install
cd ..
```

Commit `portfolio/package-lock.json` after `npm install` for reproducible CI (recommended).

### 7) Run Prefect server (optional for orchestration UI)

```bash
prefect server start
```

### 8) First run (single topic)

```bash
source .venv/bin/activate
python run_once.py --topic macro
```

This ingests, runs the graph, writes a **new** publication folder (unique slug per run), refreshes `outputs/manifest.json`, and syncs to `portfolio/public/research` per `OUTPUT_SYNC_MODE`.

Then start the site:

```bash
cd portfolio && npm run dev
```

If `public/research` is empty, ensure sync ran (topic run does it automatically) or run:

```bash
python -m scheduler.sync_outputs --mode symlink
```

## Common Commands

| Command | Purpose |
|--------|---------|
| `make venv` | Create `.venv` |
| `make install` | Editable install + dev tools |
| `make test` | `pytest` |
| `make lint` | `ruff check` |
| `make run-once` | Example: `run_once.py --topic macro` |
| `make full-cycle` | All default topics + manifest + sync |
| `make flow-dev` | Same as `full-cycle` (see Makefile echo for Prefect UI) |
| `make sync-outputs` | Symlink/copy outputs to portfolio |
| `make frontend-dev` | Next dev server |
| `make frontend-lint` / `make frontend-typecheck` | Frontend checks |

## Output Layout

- `outputs/manifest.json` — publication index consumed by the frontend
- `outputs/<topic>/<slug>/content.md`
- `outputs/<topic>/<slug>/metadata.json`
- `outputs/<topic>/<slug>/charts/*.png`
- `outputs/<topic>/<slug>/<slug>.pdf`

Each run uses a **unique slug** (date + run id suffix) so prior publications are not overwritten.

## Packaging note

`pyproject.toml` lists wheel packages explicitly (`agent`, `db`, `ingest`, `render`, `scheduler`). Run `python run_once.py` from the repo root; it is not installed as a console script.
