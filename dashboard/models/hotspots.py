"""Hotspot computations for page 2 (KPIs, trend, map grid, top provinces, heatmap, rank shift).

Functions take already-filtered frames and return tidy tables. Totals use ``frp_sum``;
averages use ``frp_capped_sum`` (FRP clipped at the cleaning cap). This module must not
import streamlit.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

METRICS = {"hotspots": "n_hotspot", "frp": "frp_sum"}
GRANULARITIES = {"weekly": "week_start", "daily": "local_date"}
MAP_ROW_LIMIT = 5_000  # Altair's default row limit (spec §4, map notes)
MAP_RESOLUTIONS = (0.1, 0.25, 0.5)  # degrees; coarsen until the map fits the limit


@dataclass(frozen=True)
class Kpis:
    """Headline values for the current selection (``None`` when there are no hotspots)."""

    hotspots: int
    provinces: int
    avg_frp_mw: float | None
    peak_day: pd.Timestamp | None
    peak_day_hotspots: int | None


@dataclass(frozen=True)
class Trend:
    """Trend series plus its average and peak."""

    table: pd.DataFrame  # date, value
    average: float
    peak_date: pd.Timestamp
    peak_value: float


@dataclass(frozen=True)
class MapGrid:
    """Hotspots per grid cell, with the resolution used to stay under the row limit."""

    table: pd.DataFrame  # lat, lon, province, n_hotspot
    resolution: float


@dataclass(frozen=True)
class RankShift:
    """Province ranks in two months, for provinces in the top ``n`` in either month."""

    table: pd.DataFrame  # province, month, rank, n_hotspot
    first_month: str
    last_month: str


def kpis(daily: pd.DataFrame) -> Kpis:
    """Hotspots, provinces with at least one hotspot, average FRP (capped, MW), peak day."""
    n = int(daily["n_hotspot"].sum())
    if n == 0:
        return Kpis(0, 0, None, None, None)
    by_day = daily.groupby("local_date")["n_hotspot"].sum()
    return Kpis(
        hotspots=n,
        provinces=int(daily.loc[daily["n_hotspot"] > 0, "province"].nunique()),
        avg_frp_mw=float(daily["frp_capped_sum"].sum() / n),
        peak_day=by_day.idxmax(),
        peak_day_hotspots=int(by_day.max()),
    )


def trend(daily: pd.DataFrame, granularity: str = "weekly", metric: str = "hotspots") -> Trend:
    """Hotspots or total FRP per day or week, with the period average and the peak."""
    key, col = GRANULARITIES[granularity], METRICS[metric]
    table = (
        daily.groupby(key, as_index=False)[col].sum().rename(columns={key: "date", col: "value"})
    )
    peak = table.loc[table["value"].idxmax()]
    return Trend(table, float(table["value"].mean()), peak["date"], float(peak["value"]))


def week_overlap_start(start: date) -> date:
    """First week start whose week (Monday–Sunday) overlaps a range beginning on ``start``."""
    return start - timedelta(days=6)


def map_grid(grid: pd.DataFrame, limit: int = MAP_ROW_LIMIT) -> MapGrid:
    """Sum hotspots per grid cell at the finest resolution that fits ``limit`` rows.

    Each cell is labelled with the province holding most of its hotspots.
    """
    for resolution in MAP_RESOLUTIONS:
        cells = grid.assign(
            lat=np.round(np.floor(grid["grid_lat"] / resolution + 1e-9) * resolution, 4),
            lon=np.round(np.floor(grid["grid_lon"] / resolution + 1e-9) * resolution, 4),
        )
        by_province = cells.groupby(["lat", "lon", "province"], as_index=False)["n_hotspot"].sum()
        if by_province.groupby(["lat", "lon"]).ngroups <= limit:
            break
    main = by_province.sort_values("n_hotspot", ascending=False).drop_duplicates(["lat", "lon"])
    totals = by_province.groupby(["lat", "lon"], as_index=False)["n_hotspot"].sum()
    table = totals.merge(main[["lat", "lon", "province"]], on=["lat", "lon"])
    table = table.loc[table["n_hotspot"] > 0]
    # Cell centres, so circles sit in the middle of each cell.
    table = table.assign(lat=table["lat"] + resolution / 2, lon=table["lon"] + resolution / 2)
    return MapGrid(table.reset_index(drop=True), resolution)


def top_provinces(daily: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """The ``n`` provinces with most hotspots, sorted descending (``province, n_hotspot``)."""
    totals = daily.groupby("province", as_index=False)["n_hotspot"].sum()
    totals = totals.loc[totals["n_hotspot"] > 0]
    return totals.nlargest(n, "n_hotspot").reset_index(drop=True)


def province_week_matrix(daily: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Hotspots per province × week for the ``n`` provinces with most hotspots.

    Missing weeks are filled with zero so the heatmap has no gaps.
    """
    top = top_provinces(daily, n)["province"]
    subset = daily.loc[daily["province"].isin(top)]
    matrix = subset.pivot_table(
        index="province", columns="week_start", values="n_hotspot", aggfunc="sum", fill_value=0
    )
    return matrix.stack().rename("n_hotspot").reset_index()


def rank_shift(
    ranks: pd.DataFrame, scenario: str, first_month: str, last_month: str, n: int = 10
) -> RankShift:
    """Ranks in two months for provinces in the top ``n`` in either month."""
    subset = ranks.loc[
        (ranks["scenario"] == scenario) & ranks["month"].isin([first_month, last_month])
    ]
    keep = subset.loc[subset["rank"] <= n, "province"].unique()
    table = subset.loc[subset["province"].isin(keep), ["province", "month", "rank", "n_hotspot"]]
    return RankShift(table.reset_index(drop=True), first_month, last_month)


def province_ranks(shift: RankShift, province: str) -> tuple[int, int] | None:
    """(first-month rank, last-month rank) of one province, or ``None`` if not shown."""
    rows = shift.table.loc[shift.table["province"] == province].set_index("month")["rank"]
    if shift.first_month not in rows or shift.last_month not in rows:
        return None
    return int(rows[shift.first_month]), int(rows[shift.last_month])
