"""Altair chart builders (spec §5: conclusion titles, one accent, sorted bars, no dual axis).

Only the layer that carries the data has a tooltip. Decorative layers (areas, value labels,
average rules, peak markers, map outlines) set ``tooltip=False``, because Streamlit's chart
theme otherwise shows a raw field/value tooltip such as "date 31 Aug, value 74".
"""

from __future__ import annotations

import textwrap

import altair as alt
import pandas as pd

from dashboard.views.components import palette
from dashboard.views.components.i18n import axis_number, tr

TITLE_WIDTH = 44  # characters per title line; longer conclusion titles wrap instead of truncating
SELECTION = "selected"  # name of the point selection on the top-provinces bar


def _title(text: str) -> alt.Title:
    """Conclusion title, wrapped onto several lines when it is long."""
    return alt.Title(textwrap.wrap(text, TITLE_WIDTH))


def grouped_bar(
    df: pd.DataFrame,
    *,
    x: str,
    x_order: list[str],
    offset: str,
    y: str,
    label: str,
    colors: dict[str, str],
    title: str,
    x_title: str,
    y_title: str,
    tooltip: list[alt.Tooltip],
) -> alt.LayerChart:
    """Vertical grouped bars with a value label above each bar.

    Args:
        df: One row per bar, already in display form (English labels, formatted ``label``).
        x: Category column on the x axis.
        x_order: Order of the x categories (e.g. chronological).
        offset: Column that splits each x category into side-by-side bars.
        y: Quantitative column.
        label: Text shown above each bar.
        colors: Fixed colour per ``offset`` value (order = legend order).
        title: Chart title (a conclusion sentence).
        x_title: X axis title.
        y_title: Y axis title, with unit.
        tooltip: Tooltip fields.
    """
    color = alt.Color(
        f"{offset}:N",
        scale=alt.Scale(domain=list(colors), range=list(colors.values())),
        legend=alt.Legend(title=None),
    )
    base = alt.Chart(df, title=_title(title)).encode(
        x=alt.X(f"{x}:N", title=x_title, sort=x_order, axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset(f"{offset}:N", sort=list(colors)),
        y=alt.Y(f"{y}:Q", title=y_title, axis=alt.Axis(format=axis_number())),
    )
    bars = base.mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        color=color, tooltip=tooltip
    )
    labels = base.mark_text(dy=-8, fontWeight="bold", baseline="bottom", tooltip=False).encode(
        text=f"{label}:N"
    )
    return (bars + labels).properties(height=360)


def ranked_bar(
    df: pd.DataFrame,
    *,
    category: str,
    value: str,
    label: str,
    title: str,
    value_title: str,
    tooltip: list[alt.Tooltip],
    selectable: bool = False,
) -> alt.LayerChart:
    """Horizontal bars sorted by value, with value labels and an optional point selection.

    The selection is named ``SELECTION`` and keyed on ``category`` so a controller can read it
    from ``st.altair_chart(..., on_select="rerun")``.
    """
    base = alt.Chart(df, title=_title(title)).encode(
        y=alt.Y(f"{category}:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),
        x=alt.X(f"{value}:Q", title=value_title, axis=alt.Axis(format=axis_number())),
    )
    bars = base.mark_bar(cornerRadiusTopRight=3, cornerRadiusBottomRight=3).encode(tooltip=tooltip)
    if selectable:
        select = alt.selection_point(name=SELECTION, fields=[category])
        bars = bars.add_params(select).encode(
            opacity=alt.condition(select, alt.value(1), alt.value(0.35))
        )
    labels = base.mark_text(align="left", dx=4, color=palette.MOCHA, tooltip=False).encode(
        text=f"{label}:N"
    )
    return (bars + labels).properties(height=alt.Step(28))


def trend_area(
    df: pd.DataFrame,
    *,
    average: float,
    peak: pd.DataFrame,
    title: str,
    y_title: str,
    value_format: str,
    date_title: str,
) -> alt.LayerChart:
    """Area + line over time, a dashed average rule, and a labelled peak point.

    Args:
        df: Columns ``date`` and ``value``.
        average: Mean of ``value`` (drawn as a dashed rule).
        peak: One row with ``date``, ``value`` and ``label`` for the annotation.
        title: Conclusion title.
        y_title: Y axis title with unit.
        value_format: d3 format for tooltips (e.g. ``,`` or ``,.0f``).
        date_title: Tooltip title for the date (``Day`` or ``Week starting``).
    """
    x = alt.X("date:T", title=None, axis=alt.Axis(format="%-d %b", tickCount="month"))
    base = alt.Chart(df, title=_title(title))
    area = base.mark_area(color=palette.ACCENT, opacity=0.18, tooltip=False).encode(
        x=x, y=alt.Y("value:Q")
    )
    line = base.mark_line(color=palette.ACCENT, strokeWidth=2.5).encode(
        x=x,
        y=alt.Y("value:Q", title=y_title, axis=alt.Axis(format=axis_number())),
        tooltip=[
            alt.Tooltip("date:T", title=date_title, format="%-d %b %Y"),
            alt.Tooltip("value:Q", title=y_title, format=value_format),
        ],
    )
    rule = (
        alt.Chart(pd.DataFrame({"average": [average], "text": ["Average"]}))
        .mark_rule(color=palette.SLATE, strokeDash=[5, 4], strokeWidth=1.5, tooltip=False)
        .encode(y="average:Q")
    )
    rule_text = (
        alt.Chart(
            pd.DataFrame(
                {"average": [average], "text": [tr("Period average", "Rata-rata periode")]}
            )
        )
        .mark_text(align="left", baseline="bottom", dx=4, dy=-2, color=palette.SLATE, tooltip=False)
        .encode(y="average:Q", x=alt.value(0), text="text:N")
    )
    point = (
        alt.Chart(peak)
        .mark_point(filled=True, size=70, color=palette.MOCHA, tooltip=False)
        .encode(x="date:T", y="value:Q")
    )
    point_text = (
        alt.Chart(peak)
        .mark_text(align="left", dx=8, dy=-4, fontWeight="bold", color=palette.MOCHA, tooltip=False)
        .encode(x="date:T", y="value:Q", text="label:N")
    )
    return (area + line + rule + rule_text + point + point_text).properties(height=320)


def hotspot_map(provinces_geojson: dict, cells: pd.DataFrame, *, title: str) -> alt.LayerChart:
    """Province outlines with circles sized by hotspots per grid cell.

    Args:
        provinces_geojson: GeoJSON FeatureCollection of province boundaries.
        cells: Columns ``lat``, ``lon``, ``province``, ``n_hotspot``.
        title: Conclusion title.
    """
    outlines = (
        alt.Chart(alt.Data(values=provinces_geojson["features"]))
        .mark_geoshape(fill=palette.WHITE, stroke=palette.GRID, strokeWidth=0.6, tooltip=False)
        .project(type="mercator")
    )
    circles = (
        alt.Chart(cells)
        .mark_circle(color=palette.ACCENT, opacity=0.6, stroke=None)
        .encode(
            longitude="lon:Q",
            latitude="lat:Q",
            size=alt.Size(
                "n_hotspot:Q",
                title=tr("Hotspots per cell", "Titik panas per kotak"),
                scale=alt.Scale(range=[2, 260]),
                legend=alt.Legend(orient="bottom", format=axis_number()),
            ),
            tooltip=[
                alt.Tooltip("province:N", title=tr("Province", "Provinsi")),
                alt.Tooltip("n_hotspot:Q", title=tr("Hotspots", "Titik panas"), format=","),
            ],
        )
        .project(type="mercator")
    )
    return (outlines + circles).properties(title=_title(title), height=380)


def heatmap(df: pd.DataFrame, *, row_order: list[str], title: str, value_title: str) -> alt.Chart:
    """Province × week heatmap on the sequential Rimberio scale (Cream/white → Mocha)."""
    return (
        alt.Chart(df, title=_title(title))
        .mark_rect(stroke=palette.CREAM, strokeWidth=0.5)
        .encode(
            x=alt.X(
                "week_start:O",
                timeUnit="yearmonthdate",
                title=tr("Week starting", "Minggu mulai"),
                axis=alt.Axis(format="%-d %b", labelAngle=-45, labelOverlap=True),
            ),
            y=alt.Y("province:N", sort=row_order, title=None, axis=alt.Axis(labelLimit=200)),
            color=alt.Color(
                "n_hotspot:Q",
                title=value_title,
                scale=alt.Scale(range=palette.SEQUENTIAL),
                legend=alt.Legend(orient="bottom", format=axis_number(), gradientLength=220),
            ),
            tooltip=[
                alt.Tooltip("province:N", title=tr("Province", "Provinsi")),
                alt.Tooltip(
                    "week_start:T", title=tr("Week starting", "Minggu mulai"), format="%-d %b %Y"
                ),
                alt.Tooltip("n_hotspot:Q", title=value_title, format=","),
            ],
        )
        .properties(height=alt.Step(22))
    )


def slope(
    df: pd.DataFrame,
    *,
    period_order: list[str],
    highlight: str | None,
    title: str,
) -> alt.LayerChart:
    """Rank shift between two periods: one line per province, labels at both ends.

    Args:
        df: Columns ``province``, ``period`` (display label), ``rank``, ``n_hotspot``,
            ``label_left`` and ``label_right``.
        period_order: The two period labels, left then right.
        highlight: Province drawn in the accent colour (others in Slate).
        title: Conclusion title.
    """
    max_rank = int(df["rank"].max())
    focus = alt.datum.province == (highlight or "")
    base = alt.Chart(df, title=_title(title)).encode(
        x=alt.X(
            "period:N",
            sort=period_order,
            title=None,
            axis=alt.Axis(labelAngle=0, orient="top", labelFontWeight="bold"),
            scale=alt.Scale(padding=110),
        ),
        y=alt.Y("rank:Q", scale=alt.Scale(domain=[max_rank + 0.5, 0.5]), axis=None),
        color=alt.condition(focus, alt.value(palette.ACCENT), alt.value(palette.SLATE)),
        tooltip=[
            alt.Tooltip("province:N", title=tr("Province", "Provinsi")),
            alt.Tooltip("period:N", title=tr("Month", "Bulan")),
            alt.Tooltip("rank:Q", title=tr("Rank", "Peringkat")),
            alt.Tooltip("n_hotspot:Q", title=tr("Hotspots", "Titik panas"), format=","),
        ],
    )
    lines = base.mark_line(point=True).encode(
        detail="province:N",
        strokeWidth=alt.condition(focus, alt.value(3), alt.value(1.2)),
        opacity=alt.condition(focus, alt.value(1), alt.value(0.55)),
    )
    left = (
        base.transform_filter(alt.datum.period == period_order[0])
        .mark_text(align="right", dx=-8, fontSize=11)
        .encode(text="label_left:N")
    )
    right = (
        base.transform_filter(alt.datum.period == period_order[1])
        .mark_text(align="left", dx=8, fontSize=11)
        .encode(text="label_right:N")
    )
    return (lines + left + right).properties(height=24 * max_rank)


def stacked_share(
    df: pd.DataFrame,
    *,
    colors: dict[str, str],
    title: str,
    y_title: str,
    value_title: str,
) -> alt.Chart:
    """Weekly 100% stacked columns (focus series at the bottom).

    Args:
        df: Columns ``week_start``, ``label`` (series name), ``n_hotspot``, ``share`` (0–100).
        colors: Fixed colour per ``label``; the first entry is stacked at the bottom.
        title: Conclusion title.
        y_title: Y axis title.
        value_title: Tooltip title for ``n_hotspot``.
    """
    order = {label: i for i, label in enumerate(colors)}
    return (
        alt.Chart(df.assign(order=df["label"].map(order)), title=_title(title))
        .mark_bar()
        .encode(
            x=alt.X(
                "week_start:O",
                timeUnit="yearmonthdate",
                title=tr("Week starting", "Minggu mulai"),
                axis=alt.Axis(format="%-d %b", labelAngle=-45, labelOverlap=True),
            ),
            y=alt.Y("n_hotspot:Q", stack="normalize", title=y_title, axis=alt.Axis(format="%")),
            color=alt.Color(
                "label:N",
                scale=alt.Scale(domain=list(colors), range=list(colors.values())),
                legend=alt.Legend(title=None),
            ),
            order=alt.Order("order:Q"),
            tooltip=[
                alt.Tooltip("label:N", title=tr("Group", "Kelompok")),
                alt.Tooltip(
                    "week_start:T", title=tr("Week starting", "Minggu mulai"), format="%-d %b %Y"
                ),
                alt.Tooltip("n_hotspot:Q", title=value_title, format=","),
                alt.Tooltip(
                    "share:Q", title=tr("Share of week (%)", "Porsi minggu itu (%)"), format=".1f"
                ),
            ],
        )
        .properties(height=320)
    )


def panel_line(
    df: pd.DataFrame,
    *,
    title: str | list[str],
    y_max: float,
    y_title: str,
    focus: bool,
    height: int = 170,
) -> alt.Chart:
    """One small-multiple panel: a weekly line on a fixed y range, sized to its column.

    Panels are drawn one per Streamlit column so they stretch to the available width; passing
    the same ``y_max`` to every panel keeps one shared y axis.

    Args:
        df: Columns ``week_start``, ``panel`` and ``value``.
        title: Panel heading (province name); a list gives one line per item.
        y_max: Upper end of the shared y axis.
        y_title: Tooltip label for the value (the group title states the unit).
        focus: Accent colour when true, Slate otherwise.
        height: Panel height in pixels.
    """
    return (
        alt.Chart(
            df,
            title=alt.Title(
                title, font=palette.BODY_FONT, fontSize=13, fontWeight="bold", offset=6
            ),
        )
        .mark_line(strokeWidth=2, color=palette.ACCENT if focus else palette.SLATE)
        .encode(
            x=alt.X("week_start:T", title=None, axis=alt.Axis(format="%b", tickCount="month")),
            y=alt.Y(
                "value:Q",
                title=None,
                scale=alt.Scale(domain=[0, y_max], nice=True),
                axis=alt.Axis(format=axis_number(), tickCount=4),
            ),
            tooltip=[
                alt.Tooltip("panel:N", title=tr("Province", "Provinsi")),
                alt.Tooltip(
                    "week_start:T", title=tr("Week starting", "Minggu mulai"), format="%-d %b %Y"
                ),
                alt.Tooltip("value:Q", title=y_title, format=",.0f"),
            ],
        )
        .properties(height=height)
    )


def multi_line(
    df: pd.DataFrame,
    *,
    colors: dict[str, str],
    title: str,
    y_title: str,
) -> alt.Chart:
    """Weekly lines for a few series on one shared axis (no dual axis).

    Args:
        df: Columns ``week_start``, ``label`` (series name) and ``value``.
        colors: Fixed colour per ``label`` (order = legend order).
        title: Conclusion title.
        y_title: Y axis title with unit.
    """
    return (
        alt.Chart(df, title=_title(title))
        .mark_line(strokeWidth=2.5, point=alt.OverlayMarkDef(size=18))
        .encode(
            x=alt.X("week_start:T", title=None, axis=alt.Axis(format="%-d %b", tickCount="month")),
            y=alt.Y("value:Q", title=y_title, axis=alt.Axis(format=axis_number())),
            color=alt.Color(
                "label:N",
                scale=alt.Scale(domain=list(colors), range=list(colors.values())),
                legend=alt.Legend(title=None),
            ),
            tooltip=[
                alt.Tooltip("label:N", title=tr("Confidence", "Tingkat keyakinan")),
                alt.Tooltip(
                    "week_start:T", title=tr("Week starting", "Minggu mulai"), format="%-d %b %Y"
                ),
                alt.Tooltip("value:Q", title=y_title, format=","),
            ],
        )
        .properties(height=300)
    )
