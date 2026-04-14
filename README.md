=======================================================================
RESEARCH AGENT — FULL PROJECT BUILD PROMPT
Target environment: macOS M4 Mac Mini, 16GB RAM
Python 3.11+, Node.js 20+
=======================================================================

You are a senior full-stack engineer and ML systems architect. Your job
is to build a fully functional, locally-running autonomous research
agent from scratch. Read this entire prompt before writing a single
line of code. When you are done reading, confirm your understanding of
the full scope, then execute each phase in order.

-------------------------------------------------------------------
MISSION
-------------------------------------------------------------------
Build an autonomous research agent that:
1. Ingests real-world data (news, market data, social media, academic
   papers, government economic data) on a configurable schedule.
2. Runs a multi-agent reasoning loop (research → analyze → write →
   self-critique → revise) entirely on the local machine using Ollama,
   with optional Anthropic API calls for the writing/critique step.
3. Renders polished, Substack-style PDF publications with charts and
   data visualizations, organized by topic.
4. Exposes a Next.js portfolio site that reads a generated manifest
   file and renders categorized, browsable publications with inline
   PDF viewing.
5. Runs end-to-end on an M4 Mac Mini with 16GB RAM. The local model
   must fit within ~9GB of memory (use qwen2.5:14b-instruct-q4_K_M
   via Ollama). No GPU assumed beyond Apple Silicon MPS.

-------------------------------------------------------------------
TECH STACK — DO NOT DEVIATE WITHOUT COMMENTING WHY
-------------------------------------------------------------------
Backend / Agent:
  - Python 3.11
  - LangGraph 0.2.x (agent orchestration, stateful graph)
  - Ollama Python SDK (local LLM inference)
  - anthropic Python SDK (optional API fallback for writing agent)
  - SQLite via sqlite-utils (raw data store)
  - Pydantic v2 (data models/schemas throughout)
  - Jinja2 (HTML publication template rendering)
  - WeasyPrint (HTML → PDF conversion, no headless browser)
  - matplotlib + seaborn (static charts)
  - plotly (interactive charts; save PNG for PDF, HTML for site)
  - Prefect 3.x (scheduler / flow orchestration, local server)

Data Sources:
  - newsapi-python (NewsAPI.org — free tier)
  - feedparser (RSS feeds: Reuters, FT, Bloomberg)
  - praw (Reddit API)
  - arxiv (arxiv Python SDK)
  - yfinance (stock/ETF/index data, free)
  - fredapi (Federal Reserve FRED, free)
  - httpx (async HTTP for BLS, Census, direct fetches)

Portfolio Site:
  - Next.js 14 (App Router)
  - Tailwind CSS
  - react-pdf (inline PDF rendering in browser)
  - TypeScript throughout
  - Deployment: Vercel (via Git push)

-------------------------------------------------------------------
REPOSITORY STRUCTURE — CREATE EXACTLY THIS LAYOUT
-------------------------------------------------------------------

research-agent/
├── README.md
├── pyproject.toml            # Poetry or uv project file
├── .env.example              # All required env vars documented
├── .gitignore
│
├── agent/
│   ├── __init__.py
│   ├── graph.py              # LangGraph StateGraph definition
│   ├── state.py              # Pydantic AgentState model
│   ├── nodes/
│   │   ├── __init__.py
│   │   ├── research.py       # Research node
│   │   ├── analysis.py       # Analysis node
│   │   ├── writer.py         # Writing node
│   │   └── critic.py         # Self-critique node
│   └── prompts/
│       ├── research.txt
│       ├── analysis.txt
│       ├── writer.txt
│       └── critic.txt
│
├── ingest/
│   ├── __init__.py
│   ├── base.py               # Abstract DataFetcher base class
│   ├── news.py               # NewsAPI + RSS
│   ├── market.py             # yfinance + FRED
│   ├── social.py             # Reddit (praw)
│   └── academic.py           # arXiv
│
├── db/
│   ├── __init__.py
│   ├── store.py              # sqlite-utils wrapper
│   └── schema.sql            # Documented schema
│
├── render/
│   ├── __init__.py
│   ├── charts.py             # Chart generation functions
│   ├── pdf.py                # WeasyPrint renderer
│   ├── templates/
│   │   ├── publication.html  # Jinja2 main template
│   │   └── styles.css        # Publication CSS
│   └── assets/
│       └── logo.svg          # Placeholder portfolio logo
│
├── scheduler/
│   ├── __init__.py
│   └── flows.py              # Prefect flow definitions
│
├── outputs/                  # Git-tracked, agent writes here
│   ├── manifest.json         # Auto-generated index of all pubs
│   ├── fintech/
│   ├── macro/
│   ├── ml/
│   ├── statistics/
│   └── cs/
│
└── portfolio/                # Next.js site
    ├── package.json
    ├── tsconfig.json
    ├── tailwind.config.ts
    ├── next.config.ts
    ├── public/
    │   └── research/         # Symlinked or copied from ../outputs/
    └── src/
        ├── app/
        │   ├── layout.tsx
        │   ├── page.tsx           # Home / all topics
        │   └── [topic]/
        │       └── page.tsx       # Per-topic filtered view
        ├── components/
        │   ├── PublicationCard.tsx
        │   ├── PDFViewer.tsx
        │   └── TopicNav.tsx
        └── lib/
            └── manifest.ts        # Manifest reader utility

-------------------------------------------------------------------
PHASE 1 — PROJECT SCAFFOLDING
-------------------------------------------------------------------
Execute these steps in order:

1. Initialize the Python project with uv (preferred) or Poetry.
   Python version: 3.11. Create pyproject.toml with all dependencies
   listed in the tech stack above. Pin major versions.

2. Create .env.example with the following variables, all documented
   with a one-line comment explaining what each is for:
     NEWS_API_KEY=
     REDDIT_CLIENT_ID=
     REDDIT_CLIENT_SECRET=
     REDDIT_USER_AGENT=
     FRED_API_KEY=
     ANTHROPIC_API_KEY=          # Optional; for writing agent fallback
     OLLAMA_BASE_URL=http://localhost:11434
     OLLAMA_MODEL=qwen2.5:14b-instruct-q4_K_M
     PREFECT_API_URL=http://localhost:4200/api
     OUTPUT_DIR=./outputs
     SITE_DIR=./portfolio/public/research

3. Create .gitignore. Include: .env, __pycache__, .venv, node_modules,
   outputs/**/*.pdf (PDFs are large; track only manifest.json and
   chart PNGs), *.pyc, .DS_Store, .next.

4. Write README.md with: project overview, local setup instructions
   (install Ollama, pull model, install Python deps, install Node deps,
   configure .env, run Prefect server, trigger first run), and a
   description of the full pipeline.

-------------------------------------------------------------------
PHASE 2 — DATABASE LAYER
-------------------------------------------------------------------

File: db/schema.sql
Define these tables with full column documentation:

  raw_items — stores every fetched item before processing
    id TEXT PRIMARY KEY  (uuid4)
    source TEXT NOT NULL  (e.g. "newsapi", "reddit", "arxiv", "fred")
    topic_tag TEXT NOT NULL  (e.g. "fintech", "macro", "ml")
    title TEXT
    url TEXT
    content TEXT          (full text or summary, up to 10k chars)
    fetched_at TEXT       (ISO 8601)
    processed INTEGER DEFAULT 0  (0=pending, 1=used in a run)

  publications — stores metadata for each completed publication
    id TEXT PRIMARY KEY  (uuid4)
    topic TEXT NOT NULL
    slug TEXT NOT NULL UNIQUE
    title TEXT
    subtitle TEXT
    summary TEXT          (2-3 sentence abstract)
    pdf_path TEXT
    chart_paths TEXT      (JSON array of relative paths)
    created_at TEXT
    run_id TEXT           (links to the agent run that made it)

  agent_runs — audit log of every agent execution
    id TEXT PRIMARY KEY  (uuid4)
    topic TEXT
    status TEXT           (running, complete, failed)
    started_at TEXT
    finished_at TEXT
    error TEXT

File: db/store.py
Implement a DataStore class using sqlite-utils with these methods:
  - __init__(db_path): open or create the database, apply schema
  - insert_raw_item(source, topic_tag, title, url, content): insert
    and return id
  - get_pending_items(topic_tag, limit=20): return unprocessed items
  - mark_processed(ids: list[str]): set processed=1
  - insert_publication(pub: dict): insert publication record
  - get_publications(topic=None): return list, optionally filtered
  - start_run(topic) → run_id
  - finish_run(run_id, status, error=None)
  - regenerate_manifest(): read all publications, write
    outputs/manifest.json with structure:
      {
        "generated_at": "ISO timestamp",
        "topics": ["fintech", "macro", "ml", "statistics", "cs"],
        "publications": [
          {
            "id": "...",
            "topic": "macro",
            "slug": "fed-rate-analysis-2024-11",
            "title": "...",
            "subtitle": "...",
            "summary": "...",
            "pdf_path": "macro/fed-rate-analysis-2024-11.pdf",
            "chart_paths": ["macro/charts/fed-rate-analysis-2024-11-fig1.png"],
            "created_at": "..."
          }
        ]
      }

-------------------------------------------------------------------
PHASE 3 — DATA INGESTION LAYER
-------------------------------------------------------------------

File: ingest/base.py
Define an abstract base class DataFetcher with:
  - abstract method fetch(topic: str, limit: int) → list[dict]
  - Each returned dict must conform to:
    {source, topic_tag, title, url, content, fetched_at}
  - A normalize(raw: dict) → dict method that enforces this schema
  - A store_results(items, db: DataStore) method

File: ingest/news.py — NewsAPI + RSS
  Implement NewsAPIFetcher:
    - Uses newsapi-python client
    - Maps topics to search queries:
        "fintech": ["fintech", "digital payments", "crypto regulation",
                    "neobank", "embedded finance"]
        "macro":   ["federal reserve", "inflation", "GDP", "interest rates",
                    "central bank policy"]
        "ml":      ["machine learning research", "LLM", "AI regulation",
                    "deep learning"]
        "statistics": ["statistical methods", "causal inference",
                       "Bayesian statistics"]
        "cs":      ["distributed systems", "systems programming",
                    "computer science research"]
    - Fetches top 10 articles per query term, deduplicates by URL
    - Strips HTML from content using html.parser
    - Falls back gracefully if API key is missing (logs warning, returns [])

  Implement RSSFetcher:
    - Uses feedparser
    - Feed list (hardcode these, they are free):
        Reuters: https://feeds.reuters.com/reuters/businessNews
        FT:      https://www.ft.com/rss/home
        HN:      https://hnrss.org/frontpage
        ArXiv ML: https://export.arxiv.org/rss/cs.LG
    - Classifies each item to a topic using keyword matching on title
    - Returns same schema as NewsAPIFetcher

File: ingest/market.py — yfinance + FRED
  Implement MarketDataFetcher:
    - yfinance: for topic="fintech" or "macro", fetch 30-day price
      history for a relevant basket of tickers:
        fintech: ["SQ", "PYPL", "COIN", "NU", "SOFI"]
        macro:   ["SPY", "TLT", "GLD", "DX-Y.NYB", "^VIX"]
      - Convert OHLCV DataFrames to a compact JSON summary string
        (last close, 30d return, volatility) and store as content
      - title: "{ticker} 30-day market summary"
      - url: f"https://finance.yahoo.com/quote/{ticker}"
    - FRED: fetch these series for topic="macro":
        GDP, UNRATE, CPIAUCSL, FEDFUNDS, T10YIE, DGS10
      - Pull last 24 observations (monthly or quarterly)
      - Serialize as JSON and store as content
      - title: "{series_id} — FRED economic series"
      - url: f"https://fred.stlouisfed.org/series/{series_id}"
    - Falls back gracefully if FRED key is missing

File: ingest/social.py — Reddit
  Implement RedditFetcher:
    - Uses praw in read-only mode
    - Subreddit map per topic:
        "fintech":   ["fintech", "personalfinance", "investing"]
        "macro":     ["economics", "financialindependence", "wallstreetbets"]
        "ml":        ["MachineLearning", "LocalLLaMA", "datascience"]
        "statistics":["statistics", "AskStatistics"]
        "cs":        ["programming", "compsci", "cpp"]
    - For each subreddit, fetch top 5 hot posts
    - Content = post title + selftext (first 2000 chars) + top 3
      comment bodies (first 500 chars each), concatenated
    - Falls back gracefully if credentials missing

File: ingest/academic.py — arXiv
  Implement ArxivFetcher:
    - Uses arxiv Python SDK
    - Query map per topic:
        "ml":        ["cat:cs.LG", "cat:cs.AI", "cat:stat.ML"]
        "statistics":["cat:stat.ME", "cat:stat.AP"]
        "cs":        ["cat:cs.DC", "cat:cs.PL", "cat:cs.DB"]
        "fintech":   ["computational finance", "algorithmic trading"]
        "macro":     ["economic forecasting", "macroeconomics"]
    - Fetches 5 most recent papers per query
    - content = abstract (full text)
    - title = paper title
    - url = paper PDF URL

-------------------------------------------------------------------
PHASE 4 — AGENT CORE (LANGGRAPH)
-------------------------------------------------------------------

File: agent/state.py
Define AgentState as a TypedDict (LangGraph convention) with:
  topic: str
  run_id: str
  raw_items: list[dict]          # fetched from DB
  research_notes: str            # output of research node
  analysis: dict                 # structured output of analysis node
    Keys: {
      "key_findings": list[str],
      "data_summary": str,
      "statistical_observations": str,
      "chart_specs": list[dict]   # see chart spec format below
    }
  draft: str                     # markdown draft from writer node
  critique: str                  # critique from critic node
  final_article: str             # revised markdown
  revision_count: int            # max 2 revisions then exit
  pdf_path: str
  chart_paths: list[str]
  error: str | None

Chart spec format (each dict in chart_specs):
  {
    "type": "line" | "bar" | "scatter" | "histogram",
    "title": str,
    "data_key": str,   # key in analysis that holds the data
    "x_label": str,
    "y_label": str,
    "caption": str     # figure caption for the article
  }

File: agent/prompts/research.txt
Write a detailed system prompt for the research node. The research
node's job: given a list of raw items (news, data, social posts),
synthesize a coherent set of research notes. Instructions in the
prompt:
  - Identify the 3-5 most significant themes or developments
  - Note any quantitative data points with their source
  - Flag any conflicting signals or counterarguments
  - Keep notes to ~600 words, structured as numbered themes
  - Do not fabricate statistics; only use what is in the source material
  - Output ONLY the research notes, no preamble

File: agent/prompts/analysis.txt
System prompt for the analysis node. Job: transform research notes
into a structured analytical framework. Must output VALID JSON only
(no markdown fences, no preamble) conforming to the analysis dict
schema above. Instructions:
  - Extract 3-5 key findings as punchy one-sentence claims
  - Write a 150-word data summary describing what the numbers show
  - Write 100-word statistical observations (trends, anomalies,
    correlations worth noting)
  - Propose 1-3 chart specs that would best illustrate the findings,
    choosing from the allowed chart types

File: agent/prompts/writer.txt
System prompt for the writing node. Job: write a complete,
publication-ready article in Markdown. Style guide embedded in prompt:
  - Tone: rigorous but engaging — like a well-researched Substack post
    meets an academic working paper introduction. Not dry. Not hype.
  - Structure:
      # {Title} (punchy, specific, < 10 words)
      **{Subtitle}** (one sentence that summarizes the argument)
      ## The setup (1-2 paragraphs: why this topic matters right now)
      ## What the data shows (2-3 paragraphs: walk through findings,
         reference charts as [Figure N])
      ## The bigger picture (1-2 paragraphs: implications, second-order
         effects, what to watch)
      ## Key takeaways (3-5 bullet points)
  - Target length: 900-1200 words
  - Do not use generic phrases like "in conclusion" or "it is worth noting"
  - Every quantitative claim must come from the research notes
  - Reference figures as [Figure 1], [Figure 2] etc.

File: agent/prompts/critic.txt
System prompt for the critic node. Job: review the draft and produce
a structured critique. Output must be a JSON object:
  {
    "score": 1-10,
    "unsupported_claims": [list of quotes from draft that lack
                           evidence in the research notes],
    "weak_sections": [section names that need strengthening],
    "suggestions": [3-5 specific, actionable revision suggestions],
    "approved": true | false   // true if score >= 7
  }
  Output ONLY this JSON object. No preamble.

File: agent/nodes/research.py
Implement research_node(state: AgentState) → AgentState:
  - Load prompt from prompts/research.txt
  - Format raw_items into a numbered list: "[N] SOURCE | TITLE\n{content[:1500]}"
  - Call Ollama (or Anthropic if ANTHROPIC_API_KEY set and
    USE_API_FOR_RESEARCH=true in env) with the prompt + formatted items
  - Parse response as plain text, store in state["research_notes"]
  - Log token count estimate and elapsed time
  - Handle and surface errors into state["error"]

File: agent/nodes/analysis.py
Implement analysis_node(state: AgentState) → AgentState:
  - Load prompt from prompts/analysis.txt
  - Input: state["research_notes"]
  - Call Ollama. Parse response as JSON (strip any accidental markdown
    fences). Retry once if JSON parse fails with a "fix your JSON"
    follow-up message.
  - Store parsed dict in state["analysis"]
  - For each chart_spec, validate that type is one of the allowed
    types; drop invalid specs with a warning log

File: agent/nodes/writer.py
Implement writer_node(state: AgentState) → AgentState:
  - This is the highest-quality generation step. Use Anthropic API
    (claude-sonnet-4-20250514) if ANTHROPIC_API_KEY is set,
    otherwise fall back to Ollama.
  - Input: state["research_notes"] + state["analysis"] as formatted
    context
  - Store markdown output in state["draft"]

File: agent/nodes/critic.py
Implement critic_node(state: AgentState) → AgentState:
  - Input: state["draft"] + state["research_notes"]
  - Always use Ollama (critic does not need premium model)
  - Parse JSON critique. If "approved" is true or
    state["revision_count"] >= 2, set state["final_article"] =
    state["draft"] and return.
  - Otherwise: call writer_node again with critique appended to the
    context as "REVISION INSTRUCTIONS: {suggestions}", increment
    state["revision_count"], re-run critic.

File: agent/graph.py
Build the LangGraph StateGraph:
  - Nodes: research, analysis, writer, critic
  - Edges: START → research → analysis → writer → critic
  - Conditional edge from critic: if approved or revision_count >= 2
    → render_node (see Phase 5), else → writer
  - Add checkpointing using MemorySaver (in-memory is fine for now)
  - Expose a function run_agent(topic: str, db: DataStore) → AgentState
    that: creates a run in DB, loads pending items for topic, invokes
    the graph, calls db.finish_run() on completion or error

-------------------------------------------------------------------
PHASE 5 — RENDERING LAYER
-------------------------------------------------------------------

File: render/charts.py
Implement a ChartRenderer class with these methods:

  render_chart(spec: dict, analysis: dict, output_dir: str) → str:
    - Dispatches to render_line, render_bar, render_scatter,
      render_histogram based on spec["type"]
    - Returns the absolute file path of the saved PNG
    - All charts must use a consistent visual style:
        - Figure size: (10, 5)
        - Font: DejaVu Sans (matplotlib default, no external fonts)
        - Color palette: ["#2E4057", "#048A81", "#54C6EB", "#EF946C"]
        - Remove top and right spines (ax.spines[...].set_visible(False))
        - Grid: horizontal only, alpha=0.3, linestyle="--"
        - Title: 14pt, weight="semibold", pad=12
        - Caption text as fig.text() below the chart, 9pt, italic, gray
        - Save as PNG at 150 DPI, tight_layout

  render_line(spec, data, ax): time-series or ordered data
  render_bar(spec, data, ax): categorical comparisons
  render_scatter(spec, data, ax): two-variable relationships
  render_histogram(spec, data, ax): distributions

  For each chart type, handle the case where data is a JSON string
  (parse it), a list of dicts, or a list of numbers. Log a warning
  and skip gracefully if data cannot be rendered.

File: render/templates/publication.html
Create a complete Jinja2 HTML template that renders a polished
publication. This template will be converted to PDF by WeasyPrint,
so use only CSS that WeasyPrint supports (no flexbox gaps in some
older builds; use margins instead; no CSS Grid; use tables for
multi-column if needed).

The template receives this context:
  title, subtitle, topic, created_at, body_html (rendered markdown),
  chart_paths (list of absolute PNG paths), figures (list of
  {path, caption} dicts), summary

Design requirements:
  - Page size: A4, margins: 2cm top/bottom, 2.5cm left/right
  - Header: full-width colored bar (#2E4057) with publication title
    in white, subtitle below in lighter weight, topic tag pill
  - Body: serif font (Georgia, fallback Times) for body text,
    sans-serif for headings (Arial, fallback Helvetica)
  - Headings: ## → <h2> in #2E4057; ### → <h3>
  - Each figure: centered img at max 90% page width, caption below
    in 9pt italic gray, "Figure N." prefix bolded
  - Footer: page number (WeasyPrint @page counter), topic, date
  - Key takeaways section: styled as a shaded sidebar box (#F5F5F5
    background, left border in #048A81)
  - Abstract/summary box at top of article below header

File: render/templates/styles.css
Extracted CSS for WeasyPrint. Keep all layout rules here.

File: render/pdf.py
Implement PublicationRenderer with:

  render(state: AgentState, db: DataStore) → AgentState:
    1. Convert state["final_article"] from Markdown to HTML using
       the markdown Python library (with tables and fenced_code
       extensions enabled)
    2. Extract figure references ([Figure N]) from markdown and
       build the figures list from state["chart_paths"]
    3. Generate all charts from state["analysis"]["chart_specs"]
       using ChartRenderer. Save to:
         outputs/{topic}/charts/{slug}-fig{N}.png
    4. Render Jinja2 template to full HTML string
    5. Run WeasyPrint: HTML(string=html_str).write_pdf(pdf_path)
       Save to: outputs/{topic}/{slug}.pdf
    6. Update state with pdf_path, chart_paths
    7. Call db.insert_publication() and db.regenerate_manifest()
    8. Return updated state

  _generate_slug(title: str, date: str) → str:
    Lowercase, replace spaces with hyphens, strip special chars,
    append YYYY-MM suffix from date. Max 60 chars.

-------------------------------------------------------------------
PHASE 6 — SCHEDULER (PREFECT)
-------------------------------------------------------------------

File: scheduler/flows.py
Implement these Prefect flows:

  @flow(name="ingest-topic")
  def ingest_topic_flow(topic: str, limit_per_source: int = 15):
    - Instantiate all fetchers (News, RSS, Market, Social, Academic)
    - Call fetch() on each, passing the topic
    - Deduplicate across fetchers by URL
    - Store all to DB via DataStore
    - Log counts per source
    - Return total items stored

  @flow(name="research-agent-run")
  def research_agent_flow(topic: str):
    - Call ingest_topic_flow(topic) as a subflow
    - Call run_agent(topic, db) from agent/graph.py
    - If state["error"] is set, raise and mark flow as failed
    - Log the PDF output path on success

  @flow(name="full-research-cycle")
  def full_research_cycle():
    - Run research_agent_flow for each topic in sequence:
        ["fintech", "macro", "ml", "statistics", "cs"]
    - Log total time
    - Print final manifest path

Add a __main__ block so `python scheduler/flows.py` triggers
full_research_cycle() immediately for testing.

Also create a run_once.py at project root that runs a single topic
end-to-end for development testing:
  python run_once.py --topic macro

-------------------------------------------------------------------
PHASE 7 — PORTFOLIO SITE (NEXT.JS)
-------------------------------------------------------------------

Initialize Next.js in portfolio/ with:
  npx create-next-app@latest . --typescript --tailwind --app \
    --no-src-dir --import-alias "@/*"
  (Then move files to src/ structure as defined above)

Install additional dependencies:
  npm install react-pdf @react-pdf/renderer

File: src/lib/manifest.ts
  - Define TypeScript types: Publication, Manifest
  - Export getManifest(): reads public/research/manifest.json
    (which is the outputs/manifest.json symlinked or copied here)
  - Export getTopics(): returns unique topic list from manifest
  - Export getPublicationsByTopic(topic: string): filtered list
  - Export getPublication(slug: string): single publication lookup

File: src/app/page.tsx — Home page
  - Server component, calls getManifest()
  - Shows: hero header ("Research & Analysis"), topic nav pills,
    grid of PublicationCard components (all topics, sorted by date)
  - Each card shows: title, subtitle, topic badge, date, summary
    (first 120 chars), "Read →" link to /[topic]/[slug]

File: src/app/[topic]/page.tsx — Topic page
  - Server component, receives topic param
  - Shows filtered publications for that topic
  - Same card grid layout

File: src/app/[topic]/[slug]/page.tsx — Publication detail page
  - Server component for metadata (title, description for SEO)
  - Client component for PDF viewer
  - Shows: title, subtitle, date, summary, then inline PDF via
    react-pdf pointing to /research/{topic}/{slug}.pdf
  - Fallback: direct <a> download link if PDF viewer fails to load

File: src/components/PublicationCard.tsx
  - Props: publication: Publication
  - Renders: topic badge (colored by topic using a fixed color map:
      fintech=#2E4057, macro=#048A81, ml=#54C6EB,
      statistics=#EF946C, cs=#8B5CF6),
    title, subtitle, date (formatted), summary excerpt, arrow link
  - Hover: slight shadow lift, border color transition
  - Use Tailwind utility classes throughout

File: src/components/TopicNav.tsx
  - Horizontal scrollable list of topic pills
  - Active topic highlighted
  - Links to /{topic}

File: src/components/PDFViewer.tsx
  - Client component ("use client")
  - Uses react-pdf Document + Page components
  - Pagination controls (prev/next page)
  - Responsive width: useRef to measure container width, pass to Page
  - Loading state: skeleton placeholder
  - Error state: download link fallback

File: next.config.ts
  - Configure webpack to handle PDF.js worker:
    config.resolve.alias.canvas = false
    config.resolve.alias.encoding = false
  - Add the outputs directory as a static file source, OR document
    that the user should symlink:
      ln -s ../../outputs portfolio/public/research

File: tailwind.config.ts
  - Extend theme with the topic color map
  - Configure content paths

-------------------------------------------------------------------
PHASE 8 — WIRING, TESTING, VALIDATION
-------------------------------------------------------------------

After all files are written, do the following in order:

1. Install Python dependencies:
   uv sync   (or poetry install)

2. Verify Ollama setup instructions in README:
   ollama pull qwen2.5:14b-instruct-q4_K_M
   (Do not actually run this — just verify the README instructs it)

3. Create outputs/ subdirectories and an empty manifest.json:
   outputs/manifest.json with {"generated_at":"","topics":[...],"publications":[]}

4. Write a test script tests/test_pipeline.py that:
   a. Creates an in-memory SQLite DB (db_path=":memory:")
   b. Inserts 3 fake raw_items for topic="macro" with realistic
      content (paste in 3 actual headlines + blurbs about Fed policy)
   c. Instantiates AgentState manually, skipping ingestion
   d. Runs just the analysis node with a mock LLM call (monkeypatch
      Ollama to return a hardcoded valid JSON analysis response)
   e. Asserts that state["analysis"] is a valid dict with all
      required keys
   f. Runs ChartRenderer with the mock analysis and asserts a PNG
      file is created at the expected path
   g. Prints "All pipeline tests passed." on success

5. Write tests/test_db.py:
   a. Test insert_raw_item, get_pending_items, mark_processed
   b. Test insert_publication and regenerate_manifest
   c. Assert manifest.json is valid JSON after regenerate

6. Create a Makefile at project root with these targets:
   make install       → uv sync && cd portfolio && npm install
   make test          → python -m pytest tests/
   make run-once      → python run_once.py --topic macro
   make start-prefect → prefect server start
   make dev-site      → cd portfolio && npm run dev
   make build-site    → cd portfolio && npm run build

-------------------------------------------------------------------
PHASE 9 — FINAL CHECKS
-------------------------------------------------------------------

Before declaring the build complete, verify:

[ ] pyproject.toml lists every import used across all Python files
[ ] .env.example documents every env var read via os.getenv()
[ ] Every fetcher returns [] gracefully when its API key is missing
[ ] AgentState has no uninitialized required fields
[ ] WeasyPrint import is guarded with a helpful error message if not
    installed (it requires system-level Cairo; README must note:
    brew install cairo pango)
[ ] All file writes use pathlib.Path and create parent dirs with
    parents=True, exist_ok=True
[ ] Chart PNGs are saved before WeasyPrint runs (WeasyPrint reads
    them from disk by absolute path)
[ ] manifest.json is valid JSON after every publication is added
[ ] The Next.js build succeeds with `npm run build` (no type errors)
[ ] README includes the full local setup sequence step-by-step

-------------------------------------------------------------------
EXECUTION ORDER SUMMARY
-------------------------------------------------------------------
Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 6 →
Phase 7 → Phase 8 → Phase 9

Complete each phase fully before moving to the next. After each
phase, print a summary of what was created. After Phase 9, print
the complete file tree of everything created.

Do not ask for clarification. Make reasonable decisions where the
spec is silent and document your choices with inline comments.
Begin now.
=======================================================================