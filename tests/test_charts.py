"""Every chart layer either has a deliberate tooltip or none at all (no raw field/value tips)."""

import altair as alt
import pandas as pd
import pytest

from dashboard.views.components import charts, palette

WEEKS = pd.date_range("2026-06-01", periods=4, freq="7D")


def _layers(spec: dict) -> list[dict]:
    """All unit specs (those with a mark) inside a chart spec."""
    found = [spec] if "mark" in spec else []
    for key in ("layer", "spec", "hconcat", "vconcat", "concat"):
        value = spec.get(key)
        children = value if isinstance(value, list) else [value] if value else []
        for child in children:
            found += _layers(child)
    return found


def _has_tooltip_choice(layer: dict) -> bool:
    mark = layer["mark"]
    tooltip_off = isinstance(mark, dict) and mark.get("tooltip") is False
    return tooltip_off or "tooltip" in layer.get("encoding", {})


def _sample_charts() -> dict[str, alt.TopLevelMixin]:
    tip = [alt.Tooltip("v:Q")]
    trend = pd.DataFrame({"date": WEEKS, "value": [1, 3, 2, 1]})
    peak = trend.iloc[[1]].assign(label="Peak")
    return {
        "grouped_bar": charts.grouped_bar(
            pd.DataFrame({"p": ["a", "b"], "s": ["x", "y"], "v": [1, 2], "l": ["1", "2"]}),
            x="p", x_order=["a", "b"], offset="s", y="v", label="l",
            colors={"x": palette.ACCENT, "y": palette.SLATE},
            title="t", x_title="x", y_title="y", tooltip=tip,
        ),
        "ranked_bar": charts.ranked_bar(
            pd.DataFrame({"c": ["a", "b"], "v": [1, 2], "l": ["1", "2"]}),
            category="c", value="v", label="l", title="t", value_title="v",
            tooltip=tip, selectable=True,
        ),
        "trend_area": charts.trend_area(
            trend, average=1.75, peak=peak, title="t", y_title="y",
            value_format=",", date_title="d",
        ),
        "panel_line": charts.panel_line(
            trend.rename(columns={"date": "week_start"}).assign(panel="a"),
            title="a", y_max=3, y_title="y", focus=True,
        ),
        "hotspot_map": charts.hotspot_map(
            {"type": "FeatureCollection", "features": []},
            pd.DataFrame({"lat": [0.0], "lon": [110.0], "province": ["a"], "n_hotspot": [1]}),
            title="t",
        ),
    }  # fmt: skip


@pytest.mark.parametrize("name", list(_sample_charts()))
def test_no_default_tooltips(name: str) -> None:
    spec = _sample_charts()[name].to_dict()
    for layer in _layers(spec):
        assert _has_tooltip_choice(layer), (name, layer["mark"])
