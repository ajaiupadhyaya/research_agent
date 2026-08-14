from __future__ import annotations

import logging

from agent.state import AgentState
from db.store import DataStore
from render.pdf import PublicationRenderer

logger = logging.getLogger(__name__)


def build_render_node(db: DataStore):
    renderer = PublicationRenderer()

    def render_node(state: AgentState) -> AgentState:
        state.setdefault("error", None)
        if state.get("error"):
            raise RuntimeError(state["error"])
        try:
            renderer.render(state, db)
        except Exception as exc:  # noqa: BLE001
            logger.exception("render_node failed")
            state["error"] = str(exc)
        return state

    return render_node
