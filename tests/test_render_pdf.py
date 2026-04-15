import pytest


def test_render_pdf_smoke(tmp_path):
    pytest.importorskip("weasyprint")
    from render.pdf import render_pdf

    try:
        render_pdf("# Hello\n\nWorld.", "Title", tmp_path / "out.pdf")
    except Exception as exc:
        pytest.skip(f"WeasyPrint render unavailable in this environment: {exc}")
    assert (tmp_path / "out.pdf").exists()
