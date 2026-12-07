"""When and where hotspots peaked (page 2): filters, top-10 cross-filter, model queries."""

from __future__ import annotations

from dataclasses import replace

import streamlit as st

from dashboard.controllers import data
from dashboard.controllers.filters import sidebar_filters
from dashboard.controllers.shell import page_header
from dashboard.models import hotspots
from dashboard.models.filters import apply_filters
from dashboard.views import when_where as view
from dashboard.views.components.charts import SELECTION
from karhutla import config

_VERSION_KEY = "when_where_top10_version"  # bumping it gives the chart a new, empty selection


def _chart_key() -> str:
    return f"when_where_top10_{st.session_state.get(_VERSION_KEY, 0)}"


def _clear_selection() -> None:
    st.session_state[_VERSION_KEY] = st.session_state.get(_VERSION_KEY, 0) + 1


def _selected_province() -> str | None:
    """Province picked on the top-10 bar in the previous run, if any."""
    event = st.session_state.get(_chart_key())
    points = (event or {}).get("selection", {}).get(SELECTION, [])
    return points[0].get("province") if points else None


def render() -> None:
    """Draw page 2 (questions 3–4)."""
    daily = data.daily_province()
    state = sidebar_filters(sorted(daily["province"].unique()))
    page_header("when_where")

    filtered = apply_filters(daily, state)
    selected = _selected_province()
    focus = filtered.loc[filtered["province"] == selected] if selected else filtered

    view.render_selection_note(selected, _clear_selection)
    view.render_kpis(hotspots.kpis(focus))
    if focus["n_hotspot"].sum() == 0:
        view.render_footer()
        return

    left, right, _ = st.columns([3, 2, 3])
    metric_label, granularity_label = view.control_labels()
    metric_options, granularity_options = view.metric_labels(), view.granularity_labels()
    metric = (
        left.segmented_control(
            metric_label,
            list(metric_options),
            format_func=metric_options.get,
            default="hotspots",
            key="when_where_metric",
        )
        or "hotspots"
    )
    granularity = (
        right.segmented_control(
            granularity_label,
            list(granularity_options),
            format_func=granularity_options.get,
            default="weekly",
            key="when_where_granularity",
        )
        or "weekly"
    )
    view.render_trend(hotspots.trend(focus, granularity, metric), metric, granularity)

    top = hotspots.top_provinces(filtered)
    grid_state = replace(
        state,
        date_range=(hotspots.week_overlap_start(state.date_range[0]), state.date_range[1]),
    )
    grid = hotspots.map_grid(apply_filters(data.grid_weekly(), grid_state, date_col="week_start"))
    map_col, bar_col = st.columns(2, gap="large")
    with map_col:
        view.render_map(data.province_geojson(), grid, top)
    with bar_col:
        view.render_top_provinces(top, int(filtered["n_hotspot"].sum()), _chart_key())

    heat_col, slope_col = st.columns(2, gap="large")
    with heat_col:
        view.render_heatmap(hotspots.province_week_matrix(filtered))
    with slope_col:
        shift = hotspots.rank_shift(
            data.province_month_rank(), config.SCENARIO_NO_STATIC, *config.RANK_SHIFT_MONTHS
        )
        province = config.RANK_SHIFT_CAVEAT_PROVINCE
        view.render_rank_shift(shift, province, hotspots.province_ranks(shift, province))
    view.render_footer()
