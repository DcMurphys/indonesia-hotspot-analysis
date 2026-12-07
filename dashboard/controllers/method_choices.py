"""Numbers depend on method choices (page 4, questions 5–6)."""

from __future__ import annotations

import streamlit as st

from dashboard.controllers import data
from dashboard.controllers.filters import sidebar_filters
from dashboard.controllers.shell import page_header
from dashboard.models import method
from dashboard.models.filters import apply_filters
from dashboard.views import method_choices as view


def render() -> None:
    """Draw page 4."""
    daily = data.daily_province()
    state = sidebar_filters(sorted(daily["province"].unique()))
    page_header("method_choices")

    any_confidence = apply_filters(daily, state, use_confidence=False)
    weekly = method.confidence_weekly(any_confidence)
    view.render_confidence(
        method.confidence_scenarios(any_confidence), weekly, method.pattern_correlation(weekly)
    )

    left, right = st.columns([3, 2], gap="large")
    with left:
        view.render_region(method.region_split(data.region_audit()))
    with right:
        view.render_static(method.static_summary(apply_filters(daily, state, use_static=False)))

    view.render_method_notes(method.method_facts(data.cleaning_metadata()))
    view.render_footer()
