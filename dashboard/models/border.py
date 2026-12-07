"""Border provinces versus other provinces (page 3, question 7). No streamlit.

``weekly_border_group.csv`` has one group per land-border province (``n_provinces = 1``) and
one group for the other provinces combined (``n_provinces = 31``); dividing a group's hotspots
by ``n_provinces`` gives an average per province.
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

BORDER, OTHER = "border", "other"


@dataclass(frozen=True)
class Totals:
    """Hotspots in border and other provinces for the selection."""

    border: int
    other: int
    border_provinces: int
    other_provinces: int

    @property
    def share(self) -> float:
        """Share (%) of hotspots in border provinces (0 when there are none)."""
        total = self.border + self.other
        return self.border / total * 100 if total else 0.0


def totals(df: pd.DataFrame) -> Totals:
    """Border and other totals, with the number of provinces in each side."""
    border = df.loc[df["is_border"]]
    other = df.loc[~df["is_border"]]
    return Totals(
        border=int(border["n_hotspot"].sum()),
        other=int(other["n_hotspot"].sum()),
        border_provinces=int(border["group"].nunique()),
        other_provinces=int(other["n_provinces"].max()) if not other.empty else 0,
    )


def weekly_split(df: pd.DataFrame) -> pd.DataFrame:
    """Hotspots per week and side, with each side's share of the week (%).

    Returns:
        Columns ``week_start``, ``side`` (``border`` or ``other``), ``n_hotspot``, ``share``.
        Weeks without hotspots are dropped (their share is undefined).
    """
    side = df["is_border"].map({True: BORDER, False: OTHER})
    weekly = df.assign(side=side).groupby(["week_start", "side"], as_index=False)["n_hotspot"].sum()
    week_total = weekly.groupby("week_start")["n_hotspot"].transform("sum")
    weekly = weekly.loc[week_total > 0]
    return weekly.assign(share=weekly["n_hotspot"] / week_total[week_total > 0] * 100)


def province_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Hotspots per border province, sorted descending (``group, n_hotspot``)."""
    border = df.loc[df["is_border"]]
    out = border.groupby("group", as_index=False)["n_hotspot"].sum()
    return out.sort_values("n_hotspot", ascending=False).reset_index(drop=True)


def weekly_per_province(df: pd.DataFrame) -> pd.DataFrame:
    """Weekly hotspots per province: each border province, and the other-provinces average.

    Returns:
        Columns ``week_start``, ``group``, ``is_border``, ``per_province``.
    """
    grouped = df.groupby(["week_start", "group", "is_border"], as_index=False).agg(
        n_hotspot=("n_hotspot", "sum"), n_provinces=("n_provinces", "max")
    )
    return grouped.assign(per_province=grouped["n_hotspot"] / grouped["n_provinces"])[
        ["week_start", "group", "is_border", "per_province"]
    ]
