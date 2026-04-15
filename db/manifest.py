from __future__ import annotations

import json
from pathlib import Path


def generate_manifest(publications: list[dict], output_path: str | Path) -> dict:
    items = []
    for row in publications:
        chart_paths = row.get("chart_paths")
        if isinstance(chart_paths, str):
            chart_paths = json.loads(chart_paths or "[]")
        items.append(
            {
                "topic": row["topic"],
                "slug": row["slug"],
                "title": row.get("title") or row["slug"].replace("-", " ").title(),
                "summary": row.get("summary"),
                "created_at": row.get("created_at"),
                "pdf_path": row.get("pdf_path"),
                "chart_paths": chart_paths or [],
            }
        )

    items.sort(key=lambda i: (i["topic"], i["created_at"] or "", i["slug"]), reverse=True)
    manifest = {"publications": items}

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
