from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

from agent.nodes import analysis_node, critic_node, research_node, writer_node
from agent.nodes.publication import build_render_node
from agent.state import AgentState
from db.store import DataStore


def _route_after_critic(state: AgentState) -> str:
    if state.get("final_article"):
        return "render"
    return "writer"


def build_graph(db: DataStore):
    render_node = build_render_node(db)
    graph = StateGraph(AgentState)
    graph.add_node("research", research_node)
    graph.add_node("analysis", analysis_node)
    graph.add_node("writer", writer_node)
    graph.add_node("critic", critic_node)
    graph.add_node("render", render_node)

    graph.set_entry_point("research")
    graph.add_edge("research", "analysis")
    graph.add_edge("analysis", "writer")
    graph.add_edge("writer", "critic")
    graph.add_conditional_edges(
        "critic",
        _route_after_critic,
        {"writer": "writer", "render": "render"},
    )
    graph.add_edge("render", END)
    return graph.compile(checkpointer=MemorySaver())


def run_agent(topic: str, db: DataStore) -> AgentState:
    """Create a run, load pending items, execute the graph, finalize run metadata."""
    run_id = db.start_run(topic)
    pending = db.get_pending_items(topic)
    graph = build_graph(db)
    initial: AgentState = {
        "topic": topic,
        "run_id": run_id,
        "raw_items": pending,
        "revision_count": 0,
        "error": None,
    }
    try:
        result = graph.invoke(
            initial,
            config={"configurable": {"thread_id": run_id}},
        )
        if result.get("error"):
            db.finish_run(run_id, "failed", result["error"])
            return result
        ids = [str(r["id"]) for r in pending if r.get("id")]
        db.mark_processed(ids)
        db.finish_run(run_id, "complete")
        return result
    except Exception as exc:
        db.finish_run(run_id, "failed", str(exc))
        raise
