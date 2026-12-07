"""Seven border provinces (page 3, question 7): filters, model queries, rendering."""

from __future__ import annotations

from dataclasses import replace

from dashboard.controllers import data
from dashboard.controllers.filters import sidebar_filters
from dashboard.controllers.shell import page_header
from dashboard.models import border, hotspots
from dashboard.models.filters import apply_filters
from dashboard.views import border_provinces as view
from karhutla import config


def render() -> None:
    """Draw page 3."""
    provinces = sorted(data.daily_province()["province"].unique())
    state = sidebar_filters(provinces, province_filter=False, daynight_filter=False)
    page_header("border_provinces")

    weekly_state = replace(
        state,
        date_range=(hotspots.week_overlap_start(state.date_range[0]), state.date_range[1]),
    )
    table = apply_filters(data.weekly_border_group(), weekly_state, date_col="week_start")
    totals = border.totals(table)
    view.render_kpis(totals)
    if totals.border + totals.other == 0:
        view.render_footer()
        return

    view.render_weekly_share(border.weekly_split(table))
    view.render_province_totals(border.province_totals(table))
    view.render_small_multiples(
        border.weekly_per_province(table), config.NON_BORDER_GROUP, totals.other_provinces
    )
    view.render_footer()
