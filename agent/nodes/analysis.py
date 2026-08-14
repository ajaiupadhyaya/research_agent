from __future__ import annotations

import logging

from agent.json_util import extract_json_object
from agent.llm import ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState

logger = logging.getLogger(__name__)

ALLOWED_CHART_TYPES = {"line", "bar", "scatter", "histogram"}


def analysis_node(state: AgentState) -> AgentState:
    state.setdefault("error", None)
    if state.get("error"):
        raise RuntimeError(state["error"])
    try:
        base = load_prompt("analysis")
        prompt = f"{base}\n\nTopic: {state.get('topic', '')}\nResearch notes:\n{state.get('research_notes', '')}"
        raw = ollama_chat(prompt)
        parsed: dict
        try:
            parsed = extract_json_object(raw)
        except Exception as first_err:  # noqa: BLE001
            fix = (
                "Your previous output was not valid JSON. Reply with ONLY a valid JSON object, no markdown.\n"
                f"Parse error: {first_err}\n\nPrevious:\n{raw[:4000]}"
            )
            raw2 = ollama_chat(fix)
            parsed = extract_json_object(raw2)

        specs = parsed.get("chart_specs") or []
        cleaned = []
        for spec in specs:
            if not isinstance(spec, dict):
                continue
            ctype = spec.get("type")
            if ctype not in ALLOWED_CHART_TYPES:
                logger.warning("Dropping chart spec with invalid type: %s", spec)
                continue
            cleaned.append(spec)
        parsed["chart_specs"] = cleaned
        state["analysis"] = parsed
    except Exception as exc:  # noqa: BLE001
        logger.exception("analysis_node failed")
        state["error"] = str(exc)
    return state
