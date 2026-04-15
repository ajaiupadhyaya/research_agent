from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from render.charts import make_line_chart
from render.pdf import render_pdf


def slugify(text: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return clean or "publication"


def package_publication(
    topic: str,
    title: str,
    markdown_text: str,
    output_dir: str | Path,
    *,
    unique_suffix: str | None = None,
) -> dict:
    """Write publication artifacts under ``output_dir/topic/<slug>/``.

    ``unique_suffix`` (e.g. date + short run id) keeps each run from overwriting
    prior publications for the same topic/title pattern.
    """
    base = slugify(title)
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    if unique_suffix:
        slug = slugify(f"{base}-{date_part}-{unique_suffix}")
    else:
        slug = slugify(f"{base}-{date_part}")
    root = Path(output_dir) / topic / slug
    charts_dir = root / "charts"
    root.mkdir(parents=True, exist_ok=True)

    make_line_chart([1, 2, 3, 2, 5], f"{title} Trend", charts_dir / "trend.png")
    render_pdf(markdown_text, title, root / f"{slug}.pdf")
    (root / "content.md").write_text(markdown_text, encoding="utf-8")

    metadata = {
        "topic": topic,
        "slug": slug,
        "title": title,
        "summary": markdown_text[:220],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "pdf_path": str(Path(topic) / slug / f"{slug}.pdf"),
        "chart_paths": [str(Path(topic) / slug / "charts" / "trend.png")],
    }
    (root / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata
