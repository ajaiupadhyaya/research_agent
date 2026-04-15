from __future__ import annotations

from agent.llm import ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState


def critic_node(state: AgentState) -> AgentState:
    base_prompt = load_prompt("critic")
    prompt = f"{base_prompt}\n\nDraft:\n{state.get('draft', '')}"
    critique = ollama_chat(prompt)
    state["critique"] = critique
    return state
