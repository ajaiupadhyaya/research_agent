from agent.graph import _route_after_critic


def test_route_to_render_when_final_article_present():
    state = {"final_article": "# Hello\n\nBody"}
    assert _route_after_critic(state) == "render"


def test_route_to_writer_when_needs_revision():
    state = {"draft": "x", "critique": "{}"}
    assert _route_after_critic(state) == "writer"
