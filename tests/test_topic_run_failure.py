from unittest.mock import patch

from db.store import DataStore
from scheduler.flows import topic_run_impl


@patch("scheduler.flows.build_graph")
@patch("scheduler.flows.ingest_topic")
def test_topic_run_marks_agent_run_failed_on_graph_error(mock_ingest, mock_build_graph, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    mock_ingest.return_value = 0
    mock_build_graph.return_value.invoke.side_effect = RuntimeError("graph down")

    with patch("scheduler.flows.sync_outputs"):
        with patch("scheduler.flows._refresh_manifest"):
            try:
                topic_run_impl(topic="macro", limit=5, store=DataStore(tmp_path / "t.db"))
            except RuntimeError:
                pass

    store = DataStore(tmp_path / "t.db")
    rows = list(store.db.query("SELECT status, error FROM agent_runs ORDER BY started_at DESC LIMIT 1"))
    assert rows
    assert rows[0]["status"] == "failed"
    assert rows[0]["error"] is not None
