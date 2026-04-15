from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import feedparser
from newsapi import NewsApiClient

from ingest.base import DataFetcher


class NewsFetcher(DataFetcher):
    source_name = "newsapi"

    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        key = os.getenv("NEWS_API_KEY")
        if not key:
            return []
        client = NewsApiClient(api_key=key)
        response = client.get_everything(q=topic_tag, language="en", page_size=min(limit, 100))
        rows: list[dict[str, Any]] = []
        for article in response.get("articles", []):
            rows.append(
                {
                    "source": self.source_name,
                    "title": article.get("title"),
                    "url": article.get("url"),
                    "content": article.get("content") or article.get("description"),
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        return rows


class RSSFetcher(DataFetcher):
    source_name = "rss"
    feeds = [
        "https://www.reuters.com/world/rss",
        "https://www.ft.com/world?format=rss",
    ]

    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for feed_url in self.feeds:
            parsed = feedparser.parse(feed_url)
            for entry in parsed.entries[:limit]:
                title = entry.get("title", "")
                if topic_tag.lower() not in title.lower():
                    continue
                rows.append(
                    {
                        "source": self.source_name,
                        "title": title,
                        "url": entry.get("link"),
                        "content": entry.get("summary", ""),
                        "fetched_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
        return rows[:limit]
