from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

PALETTE = ["#2E4057", "#048A81", "#54C6EB", "#EF946C"]


def _style_axes(ax: Any) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.set_axisbelow(True)


def _coerce_data(data: Any) -> Any:
    if isinstance(data, str):
        try:
            return json.loads(data)
        except json.JSONDecodeError:
            return data
    return data


class ChartRenderer:
    def render_line(self, spec: dict[str, Any], data: Any, ax: Any) -> None:
        data = _coerce_data(data)
        xs: list[Any]
        ys: list[float]
        if isinstance(data, list) and data and isinstance(data[0], dict):
            xs = [d.get("x", i) for i, d in enumerate(data)]
            ys = [float(d.get("y", 0)) for d in data]
        elif isinstance(data, list) and all(isinstance(x, (int, float)) for x in data):
            xs = list(range(len(data)))
            ys = [float(x) for x in data]
        else:
            raise ValueError("Unsupported line chart data shape")
        ax.plot(xs, ys, color=PALETTE[0], linewidth=2)
        ax.set_xlabel(spec.get("x_label", ""))
        ax.set_ylabel(spec.get("y_label", ""))

    def render_bar(self, spec: dict[str, Any], data: Any, ax: Any) -> None:
        data = _coerce_data(data)
        if isinstance(data, list) and data and isinstance(data[0], dict):
            labels = [str(d.get("label", i)) for i, d in enumerate(data)]
            vals = [float(d.get("value", 0)) for d in data]
        elif isinstance(data, dict):
            labels = [str(k) for k in data.keys()]
            vals = [float(v) for v in data.values()]
        else:
            raise ValueError("Unsupported bar chart data shape")
        colors = [PALETTE[i % len(PALETTE)] for i in range(len(vals))]
        ax.bar(labels, vals, color=colors)
        ax.set_xlabel(spec.get("x_label", ""))
        ax.set_ylabel(spec.get("y_label", ""))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=30, ha="right")

    def render_scatter(self, spec: dict[str, Any], data: Any, ax: Any) -> None:
        data = _coerce_data(data)
        if not (isinstance(data, list) and data and isinstance(data[0], dict)):
            raise ValueError("Scatter expects list of {x,y}")
        xs = [float(d.get("x", 0)) for d in data]
        ys = [float(d.get("y", 0)) for d in data]
        ax.scatter(xs, ys, color=PALETTE[1], s=36, alpha=0.85)
        ax.set_xlabel(spec.get("x_label", ""))
        ax.set_ylabel(spec.get("y_label", ""))

    def render_histogram(self, spec: dict[str, Any], data: Any, ax: Any) -> None:
        data = _coerce_data(data)
        if isinstance(data, list) and all(isinstance(x, (int, float)) for x in data):
            vals = [float(x) for x in data]
        elif isinstance(data, list) and data and isinstance(data[0], dict):
            vals = [float(d.get("value", d.get("x", 0))) for d in data]
        else:
            raise ValueError("Unsupported histogram data shape")
        ax.hist(vals, bins=min(20, max(5, len(vals) // 2)), color=PALETTE[2], edgecolor="white")
        ax.set_xlabel(spec.get("x_label", ""))
        ax.set_ylabel(spec.get("y_label", ""))

    def render_chart(self, spec: dict[str, Any], analysis: dict[str, Any], output_dir: str | Path) -> str:
        sns.set_theme(style="whitegrid")
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        ctype = spec.get("type")
        data_key = spec.get("data_key") or ""
        data = analysis.get(data_key)
        if data is None:
            logger.warning("Missing data for chart key %s", data_key)
            raise ValueError("missing data")

        fig, ax = plt.subplots(figsize=(10, 5))
        try:
            if ctype == "line":
                self.render_line(spec, data, ax)
            elif ctype == "bar":
                self.render_bar(spec, data, ax)
            elif ctype == "scatter":
                self.render_scatter(spec, data, ax)
            elif ctype == "histogram":
                self.render_histogram(spec, data, ax)
            else:
                raise ValueError(f"bad type {ctype}")
        except Exception as exc:  # noqa: BLE001
            plt.close(fig)
            logger.warning("Chart render failed: %s", exc)
            raise

        title = spec.get("title") or "Figure"
        ax.set_title(title, fontsize=14, fontweight="semibold", pad=12)
        _style_axes(ax)
        caption = spec.get("caption") or ""
        fig.text(0.5, 0.02, caption, ha="center", fontsize=9, style="italic", color="#555555")
        fig.tight_layout()
        fname = spec.get("filename") or f"fig-{ctype}.png"
        out_path = out_dir / fname
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return str(out_path.resolve())


def write_plotly_html(spec: dict[str, Any], analysis: dict[str, Any], html_path: str | Path) -> None:
    """Optional interactive HTML for the portfolio (Plotly); PNG remains the PDF source of truth."""
    import plotly.graph_objects as go

    path = Path(html_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data_key = spec.get("data_key") or ""
    data = analysis.get(data_key)
    data = _coerce_data(data)
    xs: list[Any]
    ys: list[float]
    if isinstance(data, list) and data and isinstance(data[0], dict):
        xs = [d.get("x", i) for i, d in enumerate(data)]
        ys = [float(d.get("y", 0)) for d in data]
    elif isinstance(data, list) and all(isinstance(x, (int, float)) for x in data):
        xs = list(range(len(data)))
        ys = [float(x) for x in data]
    else:
        logger.warning("Plotly HTML skipped (unsupported data) for key %s", data_key)
        return
    fig = go.Figure(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=PALETTE[0])))
    fig.update_layout(
        title=spec.get("title") or "",
        xaxis_title=spec.get("x_label"),
        yaxis_title=spec.get("y_label"),
        template="plotly_white",
        margin=dict(l=40, r=20, t=50, b=40),
    )
    fig.write_html(str(path), include_plotlyjs="cdn")
