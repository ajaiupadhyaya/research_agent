from __future__ import annotations

from typing import TypedDict


class AgentState(TypedDict, total=False):
    topic: str
    run_id: str
    raw_items: list[dict]
    research_notes: str
    analysis: dict  # structured output: key_findings, data_summary, etc.
    draft: str
    critique: str  # raw text / JSON string from critic
    critique_parsed: dict  # optional parsed critique
    final_article: str
    revision_count: int
    revision_notes: str
    pdf_path: str
    chart_paths: list[str]
    publication_meta: dict  # title, subtitle, summary for DB
    error: str | None
