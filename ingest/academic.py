from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import arxiv

from ingest.base import DataFetcher


class ArxivFetcher(DataFetcher):
    source_name = "arxiv"

    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        search = arxiv.Search(
            query=topic_tag,
            max_results=limit,
            sort_by=arxiv.SortCriterion.SubmittedDate,
        )
        rows: list[dict[str, Any]] = []
        for result in search.results():
            rows.append(
                {
                    "source": self.source_name,
                    "title": result.title,
                    "url": result.entry_id,
                    "content": result.summary,
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        return rows
