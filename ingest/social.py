from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import praw

from ingest.base import DataFetcher


class RedditFetcher(DataFetcher):
    source_name = "reddit"

    def fetch(self, topic_tag: str, limit: int = 20) -> list[dict[str, Any]]:
        client_id = os.getenv("REDDIT_CLIENT_ID")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        user_agent = os.getenv("REDDIT_USER_AGENT")
        if not (client_id and client_secret and user_agent):
            return []

        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        subreddit = reddit.subreddit("all")
        rows: list[dict[str, Any]] = []
        for submission in subreddit.search(topic_tag, limit=limit, sort="new"):
            rows.append(
                {
                    "source": self.source_name,
                    "title": submission.title,
                    "url": f"https://reddit.com{submission.permalink}",
                    "content": submission.selftext,
                    "fetched_at": datetime.now(timezone.utc).isoformat(),
                }
            )
        return rows
