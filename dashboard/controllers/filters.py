"""Sidebar filters for pages 2–4, kept in ``st.session_state`` across pages.

Streamlit drops a widget's state when a page without that widget runs (page 1 has no
sidebar filters). Each value is therefore mirrored in a persistent key and written back into
the widget key before the widget is drawn.
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from dashboard.models.filters import DEFAULTS, FilterState
from dashboard.views.components.i18n import tr
from dashboard.views.components.labels import labeller
from karhutla import config

_FIELDS: dict[str, Any] = {
    "dates": DEFAULTS.date_range,
    "provinces": list(DEFAULTS.provinces),
    "conf": list(DEFAULTS.conf_classes),
    "daynight": list(DEFAULTS.daynight),
    "static": DEFAULTS.include_static,
}


def _widget_key(name: str) -> str:
    return f"filter_{name}"


def _store_key(name: str) -> str:
    return f"_filter_store_{name}"


def _restore() -> None:
    """Copy stored values (or defaults) into the widget keys before the widgets are drawn."""
    for name, default in _FIELDS.items():
        st.session_state[_widget_key(name)] = st.session_state.get(_store_key(name), default)


def _save(name: str) -> None:
    st.session_state[_store_key(name)] = st.session_state[_widget_key(name)]


def _reset() -> None:
    for name, default in _FIELDS.items():
        st.session_state[_store_key(name)] = default
        st.session_state[_widget_key(name)] = default


def sidebar_filters(
    provinces: list[str], *, province_filter: bool = True, daynight_filter: bool = True
) -> FilterState:
    """Draw the sidebar filters and return the current selection.

    Args:
        provinces: Province names for the multiselect.
        province_filter: Show the province filter (page 3 ignores provinces).
        daynight_filter: Show the day/night filter (page 3's table has no day/night split).

    Returns:
        The selection as a ``FilterState``.
    """
    _restore()
    with st.sidebar:
        st.header(tr("Filters", "Saring data"))
        st.date_input(
            tr("Date range", "Rentang tanggal"),
            min_value=config.PERIOD_START,
            max_value=config.PERIOD_END,
            format="DD/MM/YYYY",
            key=_widget_key("dates"),
            on_change=_save,
            args=("dates",),
        )
        if province_filter:
            st.multiselect(
                tr("Provinces", "Provinsi"),
                provinces,
                placeholder=tr("All provinces", "Semua provinsi"),
                key=_widget_key("provinces"),
                on_change=_save,
                args=("provinces",),
            )
        st.multiselect(
            tr("Confidence", "Tingkat keyakinan satelit"),
            list(config.CONF_CLASSES),
            format_func=labeller("conf_class"),
            key=_widget_key("conf"),
            on_change=_save,
            args=("conf",),
        )
        if daynight_filter:
            st.multiselect(
                tr("Day / night", "Siang / malam"),
                list(config.DAYNIGHT_VALUES),
                format_func=labeller("daynight"),
                key=_widget_key("daynight"),
                on_change=_save,
                args=("daynight",),
            )
        st.toggle(
            tr("Include static heat sources", "Ikutkan sumber panas tetap"),
            key=_widget_key("static"),
            on_change=_save,
            args=("static",),
            help=tr(
                "Volcanoes and industrial heat sources. Excluded by default.",
                "Gunung api dan panas dari industri. Biasanya tidak diikutkan.",
            ),
        )
        st.button(tr("Reset filters", "Kembalikan semula"), on_click=_reset, width="stretch")

    dates = st.session_state[_widget_key("dates")]
    date_range = tuple(dates) if len(dates) == 2 else DEFAULTS.date_range
    return FilterState(
        date_range=date_range,
        provinces=tuple(st.session_state[_widget_key("provinces")]) if province_filter else (),
        conf_classes=tuple(st.session_state[_widget_key("conf")]),
        daynight=(
            tuple(st.session_state[_widget_key("daynight")])
            if daynight_filter
            else DEFAULTS.daynight
        ),
        include_static=bool(st.session_state[_widget_key("static")]),
    )
