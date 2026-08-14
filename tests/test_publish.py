from render.pdf import _generate_slug


def test_generate_slug_appends_month_and_truncates():
    slug = _generate_slug("Fed Policy Watch", "2026-04-16T12:00:00+00:00")
    assert "2026-04" in slug
    assert len(slug) <= 60
