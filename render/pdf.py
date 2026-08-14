from __future__ import annotations

import logging
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import markdown
from jinja2 import Environment, FileSystemLoader

from agent.state import AgentState
from db.store import DataStore
from render.charts import ChartRenderer, write_plotly_html

logger = logging.getLogger(__name__)

try:
    from weasyprint import CSS, HTML

    _WEASYPRINT_ERROR: str | None = None
except ImportError as exc:  # pragma: no cover - optional in dev without cairo
    HTML = None  # type: ignore[assignment]
    CSS = None  # type: ignore[assignment]
    _WEASYPRINT_ERROR = (
        "WeasyPrint is not installed or system libraries are missing. "
        "On macOS: brew install cairo pango && pip install weasyprint. "
        f"Import error: {exc}"
    )


def _generate_slug(title: str, date: str) -> str:
    """Lowercase slug with YYYY-MM suffix from ``date``, max 60 chars."""
    ym = ""
    try:
        dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
        ym = dt.strftime("%Y-%m")
    except Exception:  # noqa: BLE001
        ym = datetime.now(timezone.utc).strftime("%Y-%m")
    base = title.lower()
    base = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    if not base:
        base = "publication"
    slug = f"{base}-{ym}"
    return slug[:60].strip("-")


def _split_title_subtitle(md: str) -> tuple[str, str]:
    lines = [ln.strip() for ln in md.splitlines() if ln.strip()]
    title = "Research Brief"
    subtitle = ""
    for ln in lines:
        if ln.startswith("# "):
            title = ln[2:].strip()
            break
    for ln in lines:
        if ln.startswith("**") and ln.endswith("**") and len(ln) > 4:
            subtitle = ln.strip("*").strip()
            break
    return title, subtitle


class PublicationRenderer:
    def __init__(self) -> None:
        self.charts = ChartRenderer()

    def _html_body(self, md_text: str) -> str:
        return markdown.markdown(
            md_text,
            extensions=["tables", "fenced_code", "nl2br"],
        )

    def _figures_from_markdown(self, md_text: str, chart_paths: list[str], chart_specs: list[dict]) -> list[dict[str, Any]]:
        _ = md_text  # reserved for matching [Figure N] captions to paths
        figures: list[dict[str, Any]] = []
        for i, path in enumerate(chart_paths):
            cap = chart_specs[i].get("caption") if i < len(chart_specs) else ""
            p = Path(path)
            figures.append(
                {
                    "path": path,
                    "uri": p.as_uri(),
                    "caption": cap or f"Figure {i + 1}.",
                }
            )
        return figures

    def render(self, state: AgentState, db: DataStore) -> AgentState:
        if _WEASYPRINT_ERROR:
            raise RuntimeError(_WEASYPRINT_ERROR)

        topic = state.get("topic") or "macro"
        run_id = state.get("run_id") or ""
        final_md = state.get("final_article") or state.get("draft") or "# Draft\n\nMissing content."
        analysis = state.get("analysis") or {}
        title, subtitle = _split_title_subtitle(final_md)
        created = datetime.now(timezone.utc).isoformat()
        slug = _generate_slug(title, created)

        out_root = Path(os.environ.get("OUTPUT_DIR", "./outputs"))
        topic_dir = out_root / topic
        charts_dir = topic_dir / "charts"
        charts_dir.mkdir(parents=True, exist_ok=True)

        chart_specs = list(analysis.get("chart_specs") or [])
        rel_chart_paths: list[str] = []
        abs_chart_paths: list[str] = []

        for i, spec in enumerate(chart_specs, start=1):
            spec = dict(spec)
            spec["filename"] = f"{slug}-fig{i}.png"
            try:
                abs_path = self.charts.render_chart(spec, analysis, charts_dir)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Skipping chart %d: %s", i, exc)
                continue
            abs_chart_paths.append(abs_path)
            rel_chart_paths.append(str(Path(topic) / "charts" / spec["filename"]))
            html_name = Path(spec["filename"]).with_suffix(".html")
            try:
                write_plotly_html(spec, analysis, charts_dir / html_name)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Plotly HTML skipped for chart %d: %s", i, exc)

        body_html = self._html_body(final_md)
        summary = (
            (analysis.get("data_summary") or "")[:400]
            if isinstance(analysis, dict)
            else ""
        )
        figures = self._figures_from_markdown(final_md, abs_chart_paths, chart_specs)

        templates_dir = Path(__file__).parent / "templates"
        env = Environment(loader=FileSystemLoader(str(templates_dir)))
        template = env.get_template("publication.html")
        html_str = template.render(
            title=title,
            subtitle=subtitle,
            topic=topic,
            created_at=created,
            body_html=body_html,
            chart_paths=abs_chart_paths,
            figures=figures,
            summary=summary,
        )

        pdf_path = topic_dir / f"{slug}.pdf"
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        css_path = templates_dir / "styles.css"
        HTML(string=html_str, base_url=str(templates_dir)).write_pdf(
            str(pdf_path),
            stylesheets=[CSS(filename=str(css_path))],
        )

        state["pdf_path"] = str(pdf_path.resolve())
        state["chart_paths"] = rel_chart_paths
        pub_id = str(uuid.uuid4())
        state["publication_meta"] = {
            "id": pub_id,
            "topic": topic,
            "slug": slug,
            "title": title,
            "subtitle": subtitle,
            "summary": summary or final_md[:280],
            "pdf_path": str(Path(topic) / f"{slug}.pdf"),
            "chart_paths": rel_chart_paths,
            "created_at": created,
            "run_id": run_id,
        }
        db.insert_publication({**state["publication_meta"], "run_id": run_id})
        db.regenerate_manifest()
        return state
