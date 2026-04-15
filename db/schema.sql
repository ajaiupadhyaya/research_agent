-- raw_items stores source records before synthesis.
CREATE TABLE IF NOT EXISTS raw_items (
  id TEXT PRIMARY KEY,            -- uuid4
  source TEXT NOT NULL,           -- e.g. newsapi, reddit, arxiv, fred
  topic_tag TEXT NOT NULL,        -- e.g. fintech, macro, ml
  title TEXT,
  url TEXT,
  content TEXT,                   -- up to ~10k chars
  fetched_at TEXT,                -- ISO 8601
  processed INTEGER DEFAULT 0     -- 0=pending, 1=used
);

-- publications stores metadata per completed publication.
CREATE TABLE IF NOT EXISTS publications (
  id TEXT PRIMARY KEY,            -- uuid4
  topic TEXT NOT NULL,
  slug TEXT NOT NULL UNIQUE,
  title TEXT,
  subtitle TEXT,
  summary TEXT,
  pdf_path TEXT,
  chart_paths TEXT,               -- JSON array of relative paths
  created_at TEXT,
  run_id TEXT
);

-- agent_runs stores run lifecycle audit information.
CREATE TABLE IF NOT EXISTS agent_runs (
  id TEXT PRIMARY KEY,            -- uuid4
  topic TEXT,
  status TEXT,                    -- running, complete, failed
  started_at TEXT,
  finished_at TEXT,
  error TEXT
);
