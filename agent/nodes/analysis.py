from __future__ import annotations

from agent.llm import ollama_chat
from agent.prompts import load_prompt
from agent.state import AgentState


def analysis_node(state: AgentState) -> AgentState:
    base_prompt = load_prompt("analysis")
    prompt = f"{base_prompt}\n\nTopic: {state['topic']}\nResearch notes:\n{state.get('research_notes', '')}"
    state["analysis"] = ollama_chat(prompt)
    return state
