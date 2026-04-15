from ingest.normalize import normalize_items


def test_normalize_deduplicates_by_url():
    items = [
        {"source": "a", "title": "x", "url": "https://a", "content": "1"},
        {"source": "b", "title": "y", "url": "https://a", "content": "2"},
    ]
    normalized = normalize_items(items)
    assert len(normalized) == 1
