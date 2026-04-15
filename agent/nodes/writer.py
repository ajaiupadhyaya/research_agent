from __future__ import annotations

from agent.llm import ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState


def writer_node(state: AgentState) -> AgentState:
    state["writer_runs"] = state.get("writer_runs", 0) + 1
    base_prompt = load_prompt("writer")
    critique = state.get("critique", "")
    prompt = (
        f"{base_prompt}\n\nTopic: {state['topic']}\nAnalysis:\n{state.get('analysis', '')}\n"
        f"Prior critique (if any):\n{critique}"
    )
    state["draft"] = ollama_chat(prompt)
    return state
