"""Burned-area reference figures (page 1): KPI rows, chart table, YoY values, sources table.

All values come from ``data/reference/reference_figures.csv``. Category values stay as stored
(Indonesian); views translate them. This module must not import streamlit.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

SIPONGI = "SiPongi"
NUSANTARA_ATLAS = "Nusantara Atlas"
CHART_SOURCES = (SIPONGI, NUSANTARA_ATLAS)  # page 1 compares these two (question 1)


@dataclass(frozen=True)
class Figure:
    """One burned-area figure shown as a KPI card."""

    source: str
    period_label: str  # stored value, e.g. "Jan-Jun 2026"
    qualifier: str  # "=", "≈" or "≥"
    burned_area_ha: float


@dataclass(frozen=True)
class Yoy:
    """One year-on-year change reported for a period."""

    period_label: str
    yoy_pct: float


def default_rows(ref: pd.DataFrame) -> pd.DataFrame:
    """Rows used in KPI cards and charts (``use_default = True``)."""
    return ref.loc[ref["use_default"]].copy()


def kpi_figures(ref: pd.DataFrame) -> list[Figure]:
    """Default figures ordered by source (SiPongi first) and then by period end."""
    rows = default_rows(ref)
    rows = rows.loc[rows["source"].isin(CHART_SOURCES)]
    rows = rows.assign(_order=rows["source"].map(CHART_SOURCES.index)).sort_values(
        ["_order", "period_end"]
    )
    return [
        Figure(r.source, r.period_label, r.qualifier, float(r.burned_area_ha))
        for r in rows.itertuples()
    ]


def chart_table(ref: pd.DataFrame) -> pd.DataFrame:
    """Columns ``source, period_label, period_end, qualifier, burned_area_ha`` for the bar."""
    rows = default_rows(ref)
    rows = rows.loc[rows["source"].isin(CHART_SOURCES)]
    cols = ["source", "period_label", "period_end", "qualifier", "burned_area_ha"]
    return rows[cols].sort_values(["period_end", "source"]).reset_index(drop=True)


def sipongi_yoy(ref: pd.DataFrame) -> list[Yoy]:
    """SiPongi year-on-year changes (%), earliest period first."""
    rows = default_rows(ref)
    rows = rows.loc[(rows["source"] == SIPONGI) & rows["yoy_pct"].notna()]
    rows = rows.sort_values("period_end")
    return [Yoy(r.period_label, float(r.yoy_pct)) for r in rows.itertuples()]


def sources_table(ref: pd.DataFrame) -> pd.DataFrame:
    """All rows with the columns the sources table needs, in file order."""
    cols = [
        "source",
        "source_type",
        "period_label",
        "qualifier",
        "burned_area_ha",
        "yoy_pct",
        "citation_publisher",
        "citation_url",
        "citation_date",
        "use_default",
    ]
    return ref[cols].reset_index(drop=True)


def accessed_on(ref: pd.DataFrame) -> pd.Timestamp:
    """Latest date on which the reference figures were checked."""
    return ref["accessed_date"].max()
