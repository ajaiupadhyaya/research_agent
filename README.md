# Research Agent

Autonomous, local-first research pipeline for macOS (Apple Silicon). It ingests multi-source data on a schedule, runs a **LangGraph** loop (research → analysis → writer → critic → optional revisions → PDF render) on **Ollama** (`qwen2.5:14b-instruct-q4_K_M` recommended) with optional **Anthropic** for the writer when `ANTHROPIC_API_KEY` is set, stores everything in **SQLite**, writes **WeasyPrint** PDFs and charts under `outputs/`, and serves a **Next.js 14** portfolio that reads `manifest.json` with inline PDF viewing (`react-pdf`).

## Repository layout

```
research_agent/
├── agent/           # LangGraph graph, nodes, prompts
├── db/              # SQLite schema + DataStore + manifest helper
├── ingest/          # NewsAPI, RSS, yfinance/FRED, Reddit, arXiv
├── render/          # Charts, Jinja2 + WeasyPrint PDFs
├── scheduler/       # Prefect flows + output sync
├── outputs/         # Generated PDFs (gitignored), charts, manifest.json (tracked seed)
├── portfolio/       # Next.js App Router site (public/research mirrors outputs)
├── tests/
├── pyproject.toml   # uv / hatch
├── uv.lock
├── run_once.py      # Single-topic dev run
└── Makefile
```

## Prerequisites

- **Python 3.11+**
- **[uv](https://github.com/astral-sh/uv)** (recommended) or pip + venv
- **Node.js 20+**
- **Ollama** and a ~9GB-class model, e.g.  
  `ollama pull qwen2.5:14b-instruct-q4_K_M`
- **WeasyPrint** system libraries on macOS:  
  `brew install cairo pango gdk-pixbuf libffi`

## Setup (step by step)

1. **Clone** and enter the repo root.

2. **Install Python dependencies** (creates `.venv` via uv):

   ```bash
   uv sync
   ```

3. **Install system libs for WeasyPrint** (see above) so PDF export works.

4. **Install the portfolio**:

   ```bash
   cd portfolio && npm install && cd ..
   ```

5. **Configure environment**:

   ```bash
   cp .env.example .env
   ```

   Fill in API keys you need. Missing keys only disable that source (ingestion falls back gracefully).

6. **Optional: Prefect UI**

   ```bash
   uv run prefect server start
   ```

7. **Sync outputs to the site** (symlink `OUTPUT_DIR` → `SITE_DIR` by default):

   After the first successful run, or manually:

   ```bash
   uv run python -m scheduler.sync_outputs --mode symlink
   ```

   On machines where symlinks are awkward, use `--mode copy` or set `OUTPUT_SYNC_MODE=copy`.

## Run the pipeline

- **One topic (development)**:

  ```bash
  uv run python run_once.py --topic macro
  ```

  This loads `.env`, ingests data, runs the graph, writes `outputs/<topic>/<slug>.pdf`, updates SQLite, regenerates `outputs/manifest.json`, and syncs to `portfolio/public/research`.

- **All default topics** (via Prefect flow):

  ```bash
  uv run python scheduler/flows.py
  ```

  or `make full-cycle`.

- **Portfolio dev server**:

  ```bash
  cd portfolio && npm run dev
  ```

- **Production build**:

  ```bash
  make build-site
  ```

## Pipeline behavior

1. **Ingest** — `ingest/pipeline.py` runs NewsAPI, RSS, market (yfinance + FRED for macro), Reddit, and arXiv fetchers; deduplicates by URL; inserts into `raw_items`.
2. **Agent** — Pending rows for the topic feed the **research** node (Ollama, optional Anthropic for research via `USE_API_FOR_RESEARCH`). **Analysis** returns strict JSON (chart specs included). **Writer** prefers Anthropic when configured. **Critic** returns JSON; revisions loop until approval or `revision_count >= 2`, then **render** runs.
3. **Render** — `ChartRenderer` saves PNGs to `outputs/<topic>/charts/<slug>-figN.png`. **PublicationRenderer** builds HTML (Jinja2 + Markdown) and WeasyPrint PDF at `outputs/<topic>/<slug>.pdf`, inserts a `publications` row, and regenerates `manifest.json`.
4. **Sync** — Copies or symlinks `outputs` into `portfolio/public/research` for Next.js static serving.

## Next.js config

This project uses `portfolio/next.config.mjs` (webpack aliases for `react-pdf`). Next 14.2 does not load `next.config.ts` in all setups; the `.mjs` file is the supported form here.

## Testing

```bash
uv run pytest tests/
```

## Makefile shortcuts

| Target          | Command |
|----------------|---------|
| `make install` | `uv sync` + `npm install` in `portfolio/` |
| `make test`    | `uv run pytest tests/` |
| `make run-once`| `uv run python run_once.py --topic macro` |
| `make start-prefect` | `uv run prefect server start` |
| `make dev-site`| Next dev server |
| `make build-site` | `next build` |
