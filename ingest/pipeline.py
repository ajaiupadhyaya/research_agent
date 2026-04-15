from __future__ import annotations

import logging

from db.store import DataStore
from ingest.academic import ArxivFetcher
from ingest.market import FredFetcher, MarketFetcher
from ingest.news import NewsFetcher, RSSFetcher
from ingest.normalize import normalize_items
from ingest.social import RedditFetcher

logger = logging.getLogger(__name__)


def ingest_topic(store: DataStore, topic_tag: str, limit: int = 20) -> int:
    fetchers = [NewsFetcher(), RSSFetcher(), RedditFetcher(), ArxivFetcher(), MarketFetcher(), FredFetcher()]
    collected = []
    for fetcher in fetchers:
        try:
            collected.extend(fetcher.fetch(topic_tag=topic_tag, limit=limit))
        except Exception as exc:  # noqa: BLE001
            logger.warning("Fetcher failed: %s (%s)", fetcher.source_name, exc)

    normalized = normalize_items(collected)
    for item in normalized:
        store.insert_raw_item(
            source=item["source"],
            topic_tag=topic_tag,
            title=item.get("title"),
            url=item.get("url"),
            content=item.get("content"),
        )
    return len(normalized)
