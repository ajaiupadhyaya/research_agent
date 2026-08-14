from __future__ import annotations

import logging
from typing import Any

from db.store import DataStore
from ingest.academic import ArxivFetcher
from ingest.base import DataFetcher
from ingest.market import MarketDataFetcher
from ingest.news import NewsAPIFetcher, RSSFetcher
from ingest.social import RedditFetcher

logger = logging.getLogger(__name__)


def _dedupe_url_key(item: dict[str, Any]) -> str:
    return (item.get("url") or "") or f"{item.get('source')}|{item.get('title')}"


def ingest_topic(store: DataStore, topic_tag: str, limit: int = 20) -> int:
    """Run all fetchers, dedupe by URL across sources, insert into ``store``."""
    fetchers: list[DataFetcher] = [
        NewsAPIFetcher(),
        RSSFetcher(),
        MarketDataFetcher(),
        RedditFetcher(),
        ArxivFetcher(),
    ]
    collected: list[dict[str, Any]] = []
    for fetcher in fetchers:
        try:
            batch = fetcher.fetch(topic=topic_tag, limit=limit)
            collected.extend(batch)
            logger.info("Fetcher %s returned %d rows for topic=%s", fetcher.source_name, len(batch), topic_tag)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Fetcher failed: %s (%s)", fetcher.source_name, exc)

    seen: set[str] = set()
    inserted = 0
    for item in collected:
        key = _dedupe_url_key(item)
        if key in seen:
            continue
        seen.add(key)
        store.insert_raw_item(
            source=item.get("source", "unknown"),
            topic_tag=topic_tag,
            title=item.get("title"),
            url=item.get("url"),
            content=item.get("content"),
        )
        inserted += 1
    return inserted
