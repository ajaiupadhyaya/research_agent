import json

from db.store import DataStore


def test_insert_raw_and_pending_and_processed(tmp_path):
    store = DataStore(tmp_path / "test.db")
    item_id = store.insert_raw_item("unit", "macro", "Title", "https://example.com", "Body")
    pending = store.get_pending_items("macro")
    assert any(row["id"] == item_id for row in pending)
    store.mark_processed([item_id])
    pending2 = store.get_pending_items("macro")
    assert all(row["id"] != item_id for row in pending2)


def test_insert_publication_and_regenerate_manifest(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("OUTPUT_DIR", str(out))

    store = DataStore(tmp_path / "db.sqlite")
    store.insert_publication(
        {
            "topic": "macro",
            "slug": "test-slug",
            "title": "T",
            "subtitle": "S",
            "summary": "Sum",
            "pdf_path": "macro/test-slug.pdf",
            "chart_paths": [],
        }
    )
    m = store.regenerate_manifest()
    raw = (out / "manifest.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    assert data["publications"]
    assert m["publications"]
