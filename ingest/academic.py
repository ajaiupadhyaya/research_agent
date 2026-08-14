from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import arxiv

from ingest.base import DataFetcher

logger = logging.getLogger(__name__)

ARXIV_QUERIES: dict[str, list[str]] = {
    "ml": ["cat:cs.LG", "cat:cs.AI", "cat:stat.ML"],
    "statistics": ["cat:stat.ME", "cat:stat.AP"],
    "cs": ["cat:cs.DC", "cat:cs.PL", "cat:cs.DB"],
    "fintech": ["computational finance", "algorithmic trading"],
    "macro": ["economic forecasting", "macroeconomics"],
}


class ArxivFetcher(DataFetcher):
    source_name = "arxiv"

    def fetch(self, topic: str, limit: int) -> list[dict[str, Any]]:
        queries = ARXIV_QUERIES.get(topic, [topic])
        rows: list[dict[str, Any]] = []
        per_q = max(1, min(5, limit))
        for q in queries:
            try:
                search = arxiv.Search(
                    query=q,
                    max_results=per_q,
                    sort_by=arxiv.SortCriterion.SubmittedDate,
                )
                for result in search.results():
                    pdf_url = getattr(result, "pdf_url", None) or result.entry_id
                    rows.append(
                        {
                            "source": self.source_name,
                            "topic_tag": topic,
                            "title": result.title.replace("\n", " ").strip(),
                            "url": pdf_url,
                            "content": result.summary.replace("\n", " ").strip(),
                            "fetched_at": datetime.now(timezone.utc).isoformat(),
                        }
                    )
                    if len(rows) >= limit:
                        return rows[:limit]
            except Exception as exc:  # noqa: BLE001
                logger.warning("arXiv query failed for %r: %s", q, exc)
        return rows[:limit]
