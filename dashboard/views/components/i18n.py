"""Display language: English (default) or plain-language Indonesian.

The choice lives in ``st.session_state[LANG_KEY]`` as ``"id"`` or ``"en"`` (the "ID | EN"
buttons under the sidebar menu). Views call ``tr(en, id)`` next to each piece of text, so both
versions stay side by side. Dates and charts are localised here too.
"""

from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

LANG_KEY = "ui_language"  # "id" or "en"
_LAST_KEY = "_ui_language_last"  # restores the choice if the active button is clicked again
LANGUAGES = {"id": "🇮🇩 ID", "en": "🇬🇧 EN"}  # left to right, as shown

MONTHS_ID = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
)  # fmt: skip
MONTHS_SHORT_ID = (
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
)  # fmt: skip

#: d3 locale for Vega charts in Indonesian: "." thousands, "," decimals, Indonesian months.
_VEGA_LOCALE_ID: dict[str, Any] = {
    "number": {"decimal": ",", "thousands": ".", "grouping": [3], "currency": ["Rp", ""]},
    "time": {
        "dateTime": "%A, %e %B %Y pukul %X",
        "date": "%d/%m/%Y",
        "time": "%H.%M.%S",
        "periods": ["AM", "PM"],
        "days": ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"],
        "shortDays": ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"],
        "months": list(MONTHS_ID),
        "shortMonths": list(MONTHS_SHORT_ID),
    },
}


def lang() -> str:
    """``"id"`` when Indonesian is switched on, otherwise ``"en"``."""
    return "id" if st.session_state.get(LANG_KEY) == "id" else "en"


def is_id() -> bool:
    """True when the dashboard shows Indonesian."""
    return lang() == "id"


def tr(en: str, id_: str) -> str:
    """Pick the English or Indonesian version of a text."""
    return id_ if is_id() else en


def month(ts: pd.Timestamp, short: bool = False) -> str:
    """Month name in the current language: ``October`` / ``Oktober`` (``Oct`` / ``Okt``)."""
    if is_id():
        return (MONTHS_SHORT_ID if short else MONTHS_ID)[ts.month - 1]
    return f"{ts:%b}" if short else f"{ts:%B}"


def day(ts: pd.Timestamp, year: bool = True, short: bool = True) -> str:
    """``14 Oct 2026`` / ``14 Okt 2026`` (``year=False`` drops the year)."""
    text = f"{ts.day} {month(ts, short=short)}"
    return f"{text} {ts.year}" if year else text


def axis_number() -> str:
    """d3 format for count axes: SI (``60k``) in English, full (``60.000``) in Indonesian."""
    return ",.0f" if is_id() else "~s"


def localize(chart: alt.TopLevelMixin) -> alt.TopLevelMixin:
    """Apply the Indonesian number and date locale to a chart (no change in English)."""
    return chart.configure(locale=_VEGA_LOCALE_ID) if is_id() else chart


def show_chart(chart: alt.TopLevelMixin, **kwargs: Any) -> Any:
    """``st.altair_chart`` with the current language's locale; returns the selection event."""
    return st.altair_chart(localize(chart), **kwargs)


def _on_change() -> None:
    """Keep one language selected and mirror it in ``?lang=id`` for reloads and shared links."""
    if st.session_state.get(LANG_KEY) is None:  # the active button was clicked again
        st.session_state[LANG_KEY] = st.session_state.get(_LAST_KEY, "en")
    st.session_state[_LAST_KEY] = st.session_state[LANG_KEY]
    if st.session_state[LANG_KEY] == "id":
        st.query_params["lang"] = "id"
    elif "lang" in st.query_params:
        del st.query_params["lang"]


def init_language() -> None:
    """Set the language of a new session from ``?lang=id`` in the address (default English).

    Call before any text is drawn; the buttons themselves can sit lower in the sidebar.
    """
    if st.session_state.get(LANG_KEY) not in LANGUAGES:
        st.session_state[LANG_KEY] = "id" if st.query_params.get("lang") == "id" else "en"
    st.session_state[_LAST_KEY] = st.session_state[LANG_KEY]


def language_switch() -> None:
    """ "Bahasa / Language" with two side-by-side buttons, ID and EN, under the menu."""
    with st.sidebar:
        st.divider()
        st.segmented_control(
            "Bahasa / Language",
            list(LANGUAGES),
            format_func=LANGUAGES.get,
            key=LANG_KEY,
            on_change=_on_change,
        )
