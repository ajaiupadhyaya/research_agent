from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import sqlite_utils

from db.manifest import generate_manifest
from db.schema import read_schema_sql


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _output_dir() -> Path:
    return Path(os.getenv("OUTPUT_DIR", "./outputs"))


class DataStore:
    def __init__(self, db_path: str | Path = "research_agent.db") -> None:
        self.db = sqlite_utils.Database(str(db_path))
        self.db.executescript(read_schema_sql())

    def insert_raw_item(
        self,
        source: str,
        topic_tag: str,
        title: str | None,
        url: str | None,
        content: str | None,
    ) -> str:
        item_id = str(uuid.uuid4())
        self.db["raw_items"].insert(
            {
                "id": item_id,
                "source": source,
                "topic_tag": topic_tag,
                "title": title,
                "url": url,
                "content": (content or "")[:10_000],
                "fetched_at": _utc_now(),
                "processed": 0,
            }
        )
        return item_id

    def get_pending_items(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        query = """
        SELECT * FROM raw_items
        WHERE topic_tag = :topic_tag AND processed = 0
        ORDER BY fetched_at DESC
        LIMIT :limit
        """
        return list(self.db.query(query, {"topic_tag": topic_tag, "limit": limit}))

    def mark_processed(self, ids: list[str]) -> None:
        if not ids:
            return
        placeholders = ",".join("?" for _ in ids)
        self.db.conn.execute(
            f"UPDATE raw_items SET processed = 1 WHERE id IN ({placeholders})",
            ids,
        )
        self.db.conn.commit()

    def insert_publication(self, pub: dict[str, Any]) -> str:
        publication_id = pub.get("id", str(uuid.uuid4()))
        payload = {
            "id": publication_id,
            "topic": pub["topic"],
            "slug": pub["slug"],
            "title": pub.get("title"),
            "subtitle": pub.get("subtitle"),
            "summary": pub.get("summary"),
            "pdf_path": pub.get("pdf_path"),
            "chart_paths": json.dumps(pub.get("chart_paths", [])),
            "created_at": pub.get("created_at", _utc_now()),
            "run_id": pub.get("run_id"),
        }
        self.db["publications"].insert(payload)
        return publication_id

    def get_publications(self, topic: str | None = None) -> list[dict[str, Any]]:
        if topic:
            return list(self.db.query("SELECT * FROM publications WHERE topic = :t ORDER BY created_at DESC", {"t": topic}))
        return list(self.db.query("SELECT * FROM publications ORDER BY created_at DESC"))

    def start_run(self, topic: str) -> str:
        return self.insert_agent_run(topic)

    def insert_agent_run(self, topic: str) -> str:
        run_id = str(uuid.uuid4())
        self.db["agent_runs"].insert(
            {"id": run_id, "topic": topic, "status": "running", "started_at": _utc_now()}
        )
        return run_id

    def finish_run(self, run_id: str, status: str, error: str | None = None) -> None:
        self.finish_agent_run(run_id, status, error)

    def finish_agent_run(self, run_id: str, status: str, error: str | None = None) -> None:
        self.db["agent_runs"].update(
            run_id,
            {"status": status, "finished_at": _utc_now(), "error": error},
        )

    def publications_for_manifest(self) -> list[dict[str, Any]]:
        query = "SELECT * FROM publications ORDER BY created_at DESC"
        return list(self.db.query(query))

    def regenerate_manifest(self) -> dict[str, Any]:
        return generate_manifest(self.publications_for_manifest(), _output_dir() / "manifest.json")
