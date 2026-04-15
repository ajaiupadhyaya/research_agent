from db.store import DataStore


def test_insert_and_query_pending_items(tmp_path):
    store = DataStore(tmp_path / "test.db")
    item_id = store.insert_raw_item("unit", "macro", "Title", "https://example.com", "Body")
    pending = store.get_pending_items("macro")
    assert any(row["id"] == item_id for row in pending)


def test_mark_processed(tmp_path):
    store = DataStore(tmp_path / "test.db")
    item_id = store.insert_raw_item("unit", "macro", "Title", None, "Body")
    store.mark_processed([item_id])
    pending = store.get_pending_items("macro")
    assert all(row["id"] != item_id for row in pending)
