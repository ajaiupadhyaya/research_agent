from agent.graph import _route_after_critic


def test_route_revision_while_under_max_writer_runs():
    state = {"critique": "needs_revision: tighten citations", "writer_runs": 1}
    assert _route_after_critic(state) == "writer"


def test_route_stops_after_three_writer_runs():
    state = {"critique": "needs_revision", "writer_runs": 3}
    assert _route_after_critic(state) == "end"


def test_route_ends_without_revision_token():
    state = {"critique": "looks good", "writer_runs": 1}
    assert _route_after_critic(state) == "end"
