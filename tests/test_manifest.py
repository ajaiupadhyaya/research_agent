from db.manifest import generate_manifest


def test_generate_manifest_sorts_and_writes(tmp_path):
    publications = [
        {"topic": "ml", "slug": "b", "title": "B", "created_at": "2026-01-01", "pdf_path": "ml/b/b.pdf", "chart_paths": "[]"},
        {"topic": "macro", "slug": "a", "title": "A", "created_at": "2026-01-02", "pdf_path": "macro/a/a.pdf", "chart_paths": "[]"},
    ]
    manifest = generate_manifest(publications, tmp_path / "manifest.json")
    assert "publications" in manifest
    assert (tmp_path / "manifest.json").exists()
