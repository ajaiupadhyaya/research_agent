from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_TOPICS = ["fintech", "macro", "ml", "statistics", "cs"]


def generate_manifest(publications: list[dict[str, Any]], output_path: str | Path) -> dict[str, Any]:
    """Build manifest.json matching the portfolio contract (topics + publication metadata)."""
    items: list[dict[str, Any]] = []
    for row in publications:
        chart_paths = row.get("chart_paths")
        if isinstance(chart_paths, str):
            chart_paths = json.loads(chart_paths or "[]")
        items.append(
            {
                "id": row.get("id"),
                "topic": row["topic"],
                "slug": row["slug"],
                "title": row.get("title") or row["slug"].replace("-", " ").title(),
                "subtitle": row.get("subtitle"),
                "summary": row.get("summary"),
                "pdf_path": row.get("pdf_path"),
                "chart_paths": chart_paths or [],
                "created_at": row.get("created_at"),
            }
        )

    items.sort(key=lambda i: (i.get("created_at") or "", i["slug"]), reverse=True)
    manifest: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "topics": list(DEFAULT_TOPICS),
        "publications": items,
    }

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
