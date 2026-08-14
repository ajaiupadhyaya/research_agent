from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any

from db.store import DataStore

logger = logging.getLogger(__name__)


class DataFetcher(ABC):
    """Base class for topic-scoped data fetchers."""

    source_name: str = "unknown"

    @abstractmethod
    def fetch(self, topic: str, limit: int) -> list[dict[str, Any]]:
        """Return raw rows; each should be normalizable to the shared schema."""

    def normalize(self, raw: dict[str, Any]) -> dict[str, Any]:
        """Enforce {source, topic_tag, title, url, content, fetched_at}."""
        fetched = raw.get("fetched_at") or datetime.now(timezone.utc).isoformat()
        return {
            "source": raw.get("source", self.source_name),
            "topic_tag": raw.get("topic_tag", ""),
            "title": raw.get("title"),
            "url": raw.get("url"),
            "content": (raw.get("content") or "")[:10_000],
            "fetched_at": fetched,
        }

    def store_results(self, items: list[dict[str, Any]], db: DataStore, topic_tag: str) -> int:
        """Insert normalized items for ``topic_tag``; returns count inserted."""
        n = 0
        for raw in items:
            row = self.normalize({**raw, "topic_tag": topic_tag})
            db.insert_raw_item(
                source=row["source"],
                topic_tag=topic_tag,
                title=row.get("title"),
                url=row.get("url"),
                content=row.get("content"),
            )
            n += 1
        return n
