from db.manifest import generate_manifest


def test_generate_manifest_sorts_and_writes(tmp_path):
    publications = [
        {
            "id": "1",
            "topic": "ml",
            "slug": "b",
            "title": "B",
            "subtitle": "",
            "summary": "",
            "created_at": "2026-01-01",
            "pdf_path": "ml/b.pdf",
            "chart_paths": "[]",
        },
        {
            "id": "2",
            "topic": "macro",
            "slug": "a",
            "title": "A",
            "subtitle": "",
            "summary": "",
            "created_at": "2026-01-02",
            "pdf_path": "macro/a.pdf",
            "chart_paths": "[]",
        },
    ]
    manifest = generate_manifest(publications, tmp_path / "manifest.json")
    assert "publications" in manifest
    assert "topics" in manifest
    assert "generated_at" in manifest
    assert (tmp_path / "manifest.json").exists()
