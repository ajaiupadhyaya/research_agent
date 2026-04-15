from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class RawItem(BaseModel):
    id: str
    source: str
    topic_tag: str
    title: str | None = None
    url: str | None = None
    content: str | None = None
    fetched_at: datetime
    processed: bool = False


class PublicationRecord(BaseModel):
    id: str
    topic: str
    slug: str
    title: str | None = None
    subtitle: str | None = None
    summary: str | None = None
    pdf_path: str | None = None
    chart_paths: list[str] = Field(default_factory=list)
    created_at: datetime
    run_id: str | None = None


class AgentRunRecord(BaseModel):
    id: str
    topic: str | None = None
    status: Literal["running", "complete", "failed"]
    started_at: datetime
    finished_at: datetime | None = None
    error: str | None = None


class ManifestItem(BaseModel):
    topic: str
    slug: str
    title: str
    summary: str | None = None
    created_at: datetime
    pdf_path: str
    chart_paths: list[str] = Field(default_factory=list)
