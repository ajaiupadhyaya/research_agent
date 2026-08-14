from __future__ import annotations

import json
import logging
import os

from agent.llm import anthropic_chat, ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState

logger = logging.getLogger(__name__)


def writer_node(state: AgentState) -> AgentState:
    state.setdefault("error", None)
    if state.get("error"):
        raise RuntimeError(state["error"])
    try:
        base = load_prompt("writer")
        analysis = state.get("analysis") or {}
        analysis_block = json.dumps(analysis, indent=2)
        rev = state.get("revision_notes") or ""
        extra = f"\n\nREVISION INSTRUCTIONS:\n{rev}\n" if rev else ""
        prompt = (
            f"{base}\n\nTopic: {state.get('topic', '')}\n"
            f"Research notes:\n{state.get('research_notes', '')}\n\n"
            f"Structured analysis (JSON):\n{analysis_block}{extra}"
        )
        if os.getenv("ANTHROPIC_API_KEY"):
            state["draft"] = anthropic_chat(prompt)
        else:
            state["draft"] = ollama_chat(prompt)
    except Exception as exc:  # noqa: BLE001
        logger.exception("writer_node failed")
        state["error"] = str(exc)
    return state
