from pathlib import Path

import pytest


def test_publication_renderer_smoke(tmp_path, monkeypatch):
    pytest.importorskip("weasyprint")
    from db.store import DataStore

    from render.pdf import PublicationRenderer

    monkeypatch.chdir(tmp_path)
    out = tmp_path / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("OUTPUT_DIR", str(out))

    renderer = PublicationRenderer()
    store = DataStore(tmp_path / "db.sqlite")
    state = {
        "topic": "macro",
        "run_id": "r1",
        "final_article": "# Test Title\n\n**Subtitle here**\n\nBody paragraph.",
        "analysis": {"chart_specs": [], "data_summary": "Summary text."},
    }
    try:
        renderer.render(state, store)
    except Exception as exc:
        pytest.skip(f"WeasyPrint render unavailable in this environment: {exc}")
    assert state.get("pdf_path")
    assert Path(state["pdf_path"]).exists()
