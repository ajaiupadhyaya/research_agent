from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import Any

from prefect import flow

from agent.graph import run_agent
from agent.state import AgentState
from db.store import DataStore
from ingest.pipeline import ingest_topic
from scheduler.env import load_env
from scheduler.sync_outputs import sync_outputs


def _warn_if_not_in_venv() -> None:
    if sys.prefix == sys.base_prefix:
        print("Warning: not running inside a virtual environment.")


def _output_dir() -> Path:
    return Path(os.getenv("OUTPUT_DIR", "./outputs"))


def topic_run_impl(
    topic: str = "macro",
    limit: int = 20,
    *,
    store: DataStore | None = None,
) -> AgentState:
    """Ingest → LangGraph → PDF/DB/manifest. Used by Prefect flows and tests."""
    load_env()
    _warn_if_not_in_venv()
    store = store or DataStore()
    ingest_topic(store, topic, limit=limit)
    state = run_agent(topic, store)
    if not state.get("error"):
        sync_mode = os.getenv("OUTPUT_SYNC_MODE", "symlink")
        sync_outputs(mode=sync_mode)
    return state


@flow(name="ingest-topic")
def ingest_topic_flow(topic: str, limit_per_source: int = 15) -> int:
    load_env()
    _warn_if_not_in_venv()
    store = DataStore()
    return ingest_topic(store, topic, limit=limit_per_source * 5)


@flow(name="research-agent-run")
def research_agent_flow(topic: str, limit_per_source: int = 15) -> dict[str, Any]:
    state = topic_run_impl(topic=topic, limit=max(20, limit_per_source * 5))
    if state.get("error"):
        raise RuntimeError(state["error"])
    pdf = state.get("pdf_path") or "(unknown)"
    print(f"PDF written to: {pdf}")
    return state


@flow(name="full-research-cycle")
def full_research_cycle() -> dict[str, Any]:
    load_env()
    _warn_if_not_in_venv()
    t0 = time.perf_counter()
    topics = ["fintech", "macro", "ml", "statistics", "cs"]
    for topic in topics:
        research_agent_flow(topic, limit_per_source=15)
    elapsed = time.perf_counter() - t0
    manifest_path = _output_dir() / "manifest.json"
    print(f"Full cycle finished in {elapsed:.1f}s; manifest: {manifest_path.resolve()}")
    return {"manifest": str(manifest_path)}


@flow(name="topic-run")
def topic_run(topic: str = "macro", limit: int = 20) -> dict[str, Any]:
    state = topic_run_impl(topic=topic, limit=limit)
    if state.get("error"):
        raise RuntimeError(state["error"])
    return state


@flow(name="full-cycle")
def full_cycle(topics: list[str] | None = None) -> dict[str, Any]:
    load_env()
    _warn_if_not_in_venv()
    topics = topics or ["fintech", "macro", "ml", "statistics", "cs"]
    for topic in topics:
        st = topic_run_impl(topic=topic, limit=20)
        if st.get("error"):
            raise RuntimeError(st["error"])
    store = DataStore()
    manifest = store.regenerate_manifest()
    sync_mode = os.getenv("OUTPUT_SYNC_MODE", "symlink")
    sync_outputs(mode=sync_mode)
    return manifest


if __name__ == "__main__":
    full_research_cycle()
