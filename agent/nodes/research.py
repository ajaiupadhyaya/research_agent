from __future__ import annotations

from agent.llm import ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState


def research_node(state: AgentState) -> AgentState:
    base_prompt = load_prompt("research")
    prompt = (
        f"{base_prompt}\n\nTopic: {state['topic']}\n"
        f"Source snippets:\n{state.get('raw_items', [])[:20]}"
    )
    state["research_notes"] = ollama_chat(prompt)
    return state
