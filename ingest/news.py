from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Any

import feedparser
from newsapi import NewsApiClient

from ingest.base import DataFetcher

logger = logging.getLogger(__name__)


class _HTMLStripper(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._chunks: list[str] = []

    def handle_data(self, data: str) -> None:
        self._chunks.append(data)

    def get_text(self) -> str:
        return re.sub(r"\s+", " ", "".join(self._chunks)).strip()


def _strip_html(html: str | None) -> str:
    if not html:
        return ""
    parser = _HTMLStripper()
    try:
        parser.feed(html)
        return parser.get_text()
    except Exception:  # noqa: BLE001
        return re.sub(r"<[^>]+>", "", html)


TOPIC_QUERIES: dict[str, list[str]] = {
    "fintech": ["fintech", "digital payments", "crypto regulation", "neobank", "embedded finance"],
    "macro": ["federal reserve", "inflation", "GDP", "interest rates", "central bank policy"],
    "ml": ["machine learning research", "LLM", "AI regulation", "deep learning"],
    "statistics": ["statistical methods", "causal inference", "Bayesian statistics"],
    "cs": ["distributed systems", "systems programming", "computer science research"],
}

RSS_FEEDS = [
    "https://feeds.reuters.com/reuters/businessNews",
    "https://www.ft.com/rss/home",
    "https://hnrss.org/frontpage",
    "https://export.arxiv.org/rss/cs.LG",
]


def _classify_topic_from_title(title: str) -> str | None:
    t = title.lower()
    keyword_map: list[tuple[str, str]] = [
        ("fintech", ["fintech", "bank", "payment", "crypto", "visa", "stripe"]),
        ("macro", ["fed", "inflation", "gdp", "economy", "rates", "jobs", "cpi"]),
        ("ml", ["machine learning", " llm", "ai ", "neural", "model"]),
        ("statistics", ["statistics", "bayesian", "causal", "inference"]),
        ("cs", ["compiler", "kernel", "database", "distributed", "systems"]),
    ]
    for topic, keys in keyword_map:
        if any(k in t for k in keys):
            return topic
    return None


class NewsAPIFetcher(DataFetcher):
    source_name = "newsapi"

    def fetch(self, topic: str, limit: int) -> list[dict[str, Any]]:
        import os

        key = os.getenv("NEWS_API_KEY")
        if not key:
            logger.warning("NEWS_API_KEY missing; skipping NewsAPI ingestion.")
            return []
        queries = TOPIC_QUERIES.get(topic, [topic])
        client = NewsApiClient(api_key=key)
        rows: list[dict[str, Any]] = []
        per_query = min(10, max(1, limit))
        for q in queries:
            try:
                response = client.get_everything(q=q, language="en", page_size=per_query)
            except Exception as exc:  # noqa: BLE001
                logger.warning("NewsAPI query failed for %r: %s", q, exc)
                continue
            for article in response.get("articles", []):
                body = article.get("content") or article.get("description") or ""
                rows.append(
                    {
                        "source": self.source_name,
                        "topic_tag": topic,
                        "title": article.get("title"),
                        "url": article.get("url"),
                        "content": _strip_html(body),
                        "fetched_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
        return rows


class RSSFetcher(DataFetcher):
    source_name = "rss"

    def fetch(self, topic: str, limit: int) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for feed_url in RSS_FEEDS:
            parsed = feedparser.parse(feed_url)
            for entry in getattr(parsed, "entries", []) or []:
                title = entry.get("title", "") or ""
                guessed = _classify_topic_from_title(title)
                if guessed != topic:
                    continue
                summary = entry.get("summary", "") or entry.get("description", "")
                rows.append(
                    {
                        "source": self.source_name,
                        "topic_tag": topic,
                        "title": title,
                        "url": entry.get("link"),
                        "content": _strip_html(summary),
                        "fetched_at": datetime.now(timezone.utc).isoformat(),
                    }
                )
                if len(rows) >= limit:
                    return rows
        return rows[:limit]
