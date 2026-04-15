from __future__ import annotations

from typing import TypedDict


class AgentState(TypedDict, total=False):
    topic: str
    run_id: str
    raw_items: list[dict]
    research_notes: str
    analysis: str
    draft: str
    critique: str
    revision_count: int  # legacy; routing uses writer_runs
    writer_runs: int  # increments each writer pass; max 3 total (initial + 2 rewrites)
    final_markdown: str
