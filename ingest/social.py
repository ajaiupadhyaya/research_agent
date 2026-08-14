from __future__ import annotations

import logging
import os
from datetime import datetime, timezone
from typing import Any

import praw

from ingest.base import DataFetcher

logger = logging.getLogger(__name__)

SUBREDDITS: dict[str, list[str]] = {
    "fintech": ["fintech", "personalfinance", "investing"],
    "macro": ["economics", "financialindependence", "wallstreetbets"],
    "ml": ["MachineLearning", "LocalLLaMA", "datascience"],
    "statistics": ["statistics", "AskStatistics"],
    "cs": ["programming", "compsci", "cpp"],
}


class RedditFetcher(DataFetcher):
    source_name = "reddit"

    def _post_content(self, submission: Any) -> str:
        parts: list[str] = [submission.title or ""]
        st = (submission.selftext or "")[:2000]
        if st:
            parts.append(st)
        submission.comments.replace_more(limit=0)
        for c in list(submission.comments[:3]):
            body = getattr(c, "body", None) or ""
            parts.append(body[:500])
        return "\n\n".join(parts)

    def fetch(self, topic: str, limit: int) -> list[dict[str, Any]]:
        client_id = os.getenv("REDDIT_CLIENT_ID")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        user_agent = os.getenv("REDDIT_USER_AGENT")
        if not (client_id and client_secret and user_agent):
            logger.warning("Reddit credentials missing; skipping Reddit ingestion.")
            return []

        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        subs = SUBREDDITS.get(topic, [topic])
        rows: list[dict[str, Any]] = []
        for sub_name in subs:
            try:
                subreddit = reddit.subreddit(sub_name)
                for submission in subreddit.hot(limit=5):
                    try:
                        rows.append(
                            {
                                "source": self.source_name,
                                "topic_tag": topic,
                                "title": submission.title,
                                "url": f"https://reddit.com{submission.permalink}",
                                "content": self._post_content(submission),
                                "fetched_at": datetime.now(timezone.utc).isoformat(),
                            }
                        )
                    except Exception as exc:  # noqa: BLE001
                        logger.warning("Reddit submission skipped: %s", exc)
                    if len(rows) >= limit:
                        return rows[:limit]
            except Exception as exc:  # noqa: BLE001
                logger.warning("Reddit subreddit %s failed: %s", sub_name, exc)
        return rows[:limit]
