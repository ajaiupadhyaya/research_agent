from __future__ import annotations

from langgraph.graph import END, StateGraph

from agent.nodes import analysis_node, critic_node, research_node, writer_node
from agent.state import AgentState


def _route_after_critic(state: AgentState) -> str:
    critique = (state.get("critique") or "").lower()
    # writer_runs: first pass = 1; allow up to 3 drafts total (initial + 2 rewrites).
    writer_runs = state.get("writer_runs", 0)
    if "needs_revision" in critique and writer_runs < 3:
        return "writer"
    return "end"


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("research", research_node)
    graph.add_node("analysis", analysis_node)
    graph.add_node("writer", writer_node)
    graph.add_node("critic", critic_node)

    graph.set_entry_point("research")
    graph.add_edge("research", "analysis")
    graph.add_edge("analysis", "writer")
    graph.add_edge("writer", "critic")
    graph.add_conditional_edges("critic", _route_after_critic, {"writer": "writer", "end": END})
    return graph.compile()
