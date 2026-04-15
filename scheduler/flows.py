from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

from prefect import flow

from agent.graph import build_graph
from db.manifest import generate_manifest
from db.store import DataStore
from scheduler.env import load_env
from ingest.pipeline import ingest_topic
from render.publish import package_publication
from scheduler.sync_outputs import sync_outputs


def _warn_if_not_in_venv() -> None:
    if sys.prefix == sys.base_prefix:
        print("Warning: not running inside a virtual environment.")


def _output_dir() -> Path:
    return Path(os.getenv("OUTPUT_DIR", "./outputs"))


def _refresh_manifest(store: DataStore) -> dict:
    return generate_manifest(
        store.publications_for_manifest(),
        _output_dir() / "manifest.json",
    )


def topic_run_impl(
    topic: str = "macro",
    limit: int = 20,
    *,
    store: DataStore | None = None,
) -> dict:
    """Core topic pipeline (ingest → graph → publish → manifest → sync). Used by tests and flows."""
    load_env()
    _warn_if_not_in_venv()
    store = store or DataStore()
    ingest_topic(store, topic, limit=limit)
    pending = store.get_pending_items(topic, limit=limit)
    run_id = store.insert_agent_run(topic)
    sync_mode = os.getenv("OUTPUT_SYNC_MODE", "symlink")

    try:
        graph = build_graph()
        result = graph.invoke(
            {
                "topic": topic,
                "run_id": run_id,
                "raw_items": pending,
                "writer_runs": 0,
            }
        )
        final_markdown = result.get("draft", f"# {topic.title()} Update\n\nNo draft generated.")
        title = f"{topic.title()} Weekly Brief"
        suffix = run_id.replace("-", "")[:8]
        metadata = package_publication(
            topic,
            title,
            final_markdown,
            _output_dir(),
            unique_suffix=suffix,
        )
        store.insert_publication({**metadata, "id": str(uuid.uuid4()), "run_id": run_id})
        store.mark_processed([item["id"] for item in pending if "id" in item])
        store.finish_agent_run(run_id, "complete")
        _refresh_manifest(store)
        sync_outputs(mode=sync_mode)
        return metadata
    except Exception as exc:
        store.finish_agent_run(run_id, "failed", error=str(exc))
        raise


@flow(name="ingest-only")
def ingest_only(topic: str = "macro", limit: int = 20) -> int:
    load_env()
    _warn_if_not_in_venv()
    store = DataStore()
    return ingest_topic(store, topic, limit=limit)


@flow(name="topic-run")
def topic_run(topic: str = "macro", limit: int = 20) -> dict:
    return topic_run_impl(topic=topic, limit=limit)


@flow(name="full-cycle")
def full_cycle(topics: list[str] | None = None) -> dict:
    load_env()
    _warn_if_not_in_venv()
    topics = topics or ["fintech", "macro", "ml", "statistics", "cs"]
    for topic in topics:
        topic_run(topic=topic)
    store = DataStore()
    manifest = _refresh_manifest(store)
    sync_mode = os.getenv("OUTPUT_SYNC_MODE", "symlink")
    sync_outputs(mode=sync_mode)
    return manifest


if __name__ == "__main__":
    full_cycle()
