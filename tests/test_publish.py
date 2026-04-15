from unittest.mock import patch

from render.publish import package_publication


@patch("render.publish.render_pdf")
@patch("render.publish.make_line_chart")
def test_package_publication_unique_suffixes_differ(mock_chart, mock_pdf, tmp_path):
    mock_chart.return_value = "charts/trend.png"
    mock_pdf.return_value = "out.pdf"
    m1 = package_publication("macro", "Weekly Brief", "# Hi", tmp_path, unique_suffix="aaaaaaaa")
    m2 = package_publication("macro", "Weekly Brief", "# Hi", tmp_path, unique_suffix="bbbbbbbb")
    assert m1["slug"] != m2["slug"]
    assert m1["topic"] == "macro"
