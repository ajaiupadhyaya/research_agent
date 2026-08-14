from __future__ import annotations

import logging

from agent.llm import research_llm
from agent.prompts import load_prompt
from agent.state import AgentState

logger = logging.getLogger(__name__)


def research_node(state: AgentState) -> AgentState:
    state.setdefault("error", None)
    try:
        base = load_prompt("research")
        items = state.get("raw_items") or []
        lines: list[str] = []
        for i, it in enumerate(items[:40], 1):
            src = it.get("source", "?")
            title = it.get("title") or "(no title)"
            body = (it.get("content") or "")[:1500]
            lines.append(f"[{i}] {src} | {title}\n{body}")
        block = "\n\n".join(lines) if lines else "(no raw items; synthesize from topic context only)"
        prompt = f"{base}\n\nTopic: {state.get('topic', '')}\n\nSources:\n{block}"
        state["research_notes"] = research_llm(prompt)
    except Exception as exc:  # noqa: BLE001
        logger.exception("research_node failed")
        state["error"] = str(exc)
    return state
