"""Sidebar filter selection (pages 2–4) and the function that applies it. No streamlit."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

from karhutla import config


@dataclass(frozen=True)
class FilterState:
    """User selection. Defaults: full period, all provinces, every class, static excluded."""

    date_range: tuple[date, date] = (config.PERIOD_START, config.PERIOD_END)
    provinces: tuple[str, ...] = ()  # empty = all provinces
    conf_classes: tuple[str, ...] = config.CONF_CLASSES
    daynight: tuple[str, ...] = config.DAYNIGHT_VALUES
    include_static: bool = False


DEFAULTS = FilterState()


def apply_filters(
    df: pd.DataFrame,
    state: FilterState,
    date_col: str = "local_date",
    *,
    use_province: bool = True,
    use_confidence: bool = True,
    use_static: bool = True,
) -> pd.DataFrame:
    """Filter a hotspot table by the sidebar selection.

    Columns a table does not have are skipped, so the same function serves the daily, grid
    and border-group tables.

    Args:
        df: Hotspot table.
        state: Current selection.
        date_col: Date column compared with the date range.
        use_province: Apply the province filter (off on page 3).
        use_confidence: Apply the confidence filter (off for the page 4 sensitivity check).
        use_static: Apply the static-source toggle (off for the page 4 static metric).

    Returns:
        Filtered copy of ``df``.
    """
    start, end = (pd.Timestamp(d) for d in state.date_range)
    mask = df[date_col].between(start, end)
    if use_province and state.provinces and "province" in df:
        mask &= df["province"].isin(state.provinces)
    if use_confidence and "conf_class" in df:
        mask &= df["conf_class"].isin(state.conf_classes)
    if "daynight" in df:
        mask &= df["daynight"].isin(state.daynight)
    if use_static and not state.include_static and "is_static_source" in df:
        mask &= ~df["is_static_source"]
    return df.loc[mask].copy()
