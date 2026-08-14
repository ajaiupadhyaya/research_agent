from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from agent.nodes.analysis import analysis_node
from agent.state import AgentState
from render.charts import ChartRenderer


def test_analysis_and_charts_pipeline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "outputs" / "macro" / "charts"
    out.mkdir(parents=True, exist_ok=True)

    fake_json = (
        '{"key_findings":["a"],"data_summary":"x","statistical_observations":"y",'
        '"chart_specs":[{"type":"line","title":"t","data_key":"series","x_label":"x","y_label":"y","caption":"c"}],"series":[{"x":0,"y":1},{"x":1,"y":2}]}'
    )

    state: AgentState = {
        "topic": "macro",
        "run_id": "run",
        "research_notes": "Fed holds rates; CPI cooled.",
    }

    with patch("agent.nodes.analysis.ollama_chat", return_value=fake_json):
        analysis_node(state)

    assert isinstance(state.get("analysis"), dict)
    a = state["analysis"]
    assert "key_findings" in a and "chart_specs" in a

    renderer = ChartRenderer()
    spec = a["chart_specs"][0]
    path = renderer.render_chart(spec, a, out)
    assert Path(path).exists()
    assert Path(path).suffix == ".png"

    print("All pipeline tests passed.")
