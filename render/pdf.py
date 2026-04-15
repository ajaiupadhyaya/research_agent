from __future__ import annotations

from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader
from weasyprint import CSS, HTML


def render_pdf(markdown_text: str, title: str, output_pdf: str | Path) -> str:
    templates_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(templates_dir)))
    template = env.get_template("publication.html")
    html_body = markdown.markdown(markdown_text)
    html = template.render(title=title, content=html_body)
    css_path = templates_dir / "styles.css"

    out = Path(output_pdf)
    out.parent.mkdir(parents=True, exist_ok=True)
    HTML(string=html).write_pdf(str(out), stylesheets=[CSS(filename=str(css_path))])
    return str(out)
