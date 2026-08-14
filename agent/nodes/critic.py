from __future__ import annotations

import logging

from agent.json_util import extract_json_object
from agent.llm import ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState

logger = logging.getLogger(__name__)


def critic_node(state: AgentState) -> AgentState:
    state.setdefault("error", None)
    if state.get("error"):
        raise RuntimeError(state["error"])
    try:
        base = load_prompt("critic")
        prompt = (
            f"{base}\n\nResearch notes (ground truth):\n{state.get('research_notes', '')}\n\n"
            f"Draft:\n{state.get('draft', '')}"
        )
        raw = ollama_chat(prompt)
        state["critique"] = raw
        try:
            parsed = extract_json_object(raw)
        except Exception as exc:  # noqa: BLE001
            logger.warning("critic JSON parse failed: %s; defaulting to revise", exc)
            parsed = {
                "score": 5,
                "unsupported_claims": [],
                "weak_sections": [],
                "suggestions": ["Tighten claims to match research notes.", "Improve structure."],
                "approved": False,
            }
        state["critique_parsed"] = parsed
        revision_count = int(state.get("revision_count") or 0)
        approved = bool(parsed.get("approved")) or parsed.get("score", 0) >= 7

        if approved or revision_count >= 2:
            state["final_article"] = state.get("draft", "")
            state["revision_notes"] = ""
        else:
            suggestions = parsed.get("suggestions") or []
            state["revision_count"] = revision_count + 1
            state["revision_notes"] = "\n".join(str(s) for s in suggestions)
    except Exception as exc:  # noqa: BLE001
        logger.exception("critic_node failed")
        state["error"] = str(exc)
    return state
