from __future__ import annotations

import hashlib
from typing import Any


def dedup_key(item: dict[str, Any]) -> str:
    base = item.get("url") or f"{item.get('source')}|{item.get('title')}"
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def normalize_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    normalized: list[dict[str, Any]] = []
    for item in items:
        key = dedup_key(item)
        if key in seen:
            continue
        seen.add(key)
        normalized.append(
            {
                "source": item.get("source", "unknown"),
                "title": item.get("title"),
                "url": item.get("url"),
                "content": (item.get("content") or "")[:10_000],
                "fetched_at": item.get("fetched_at"),
            }
        )
    return normalized
