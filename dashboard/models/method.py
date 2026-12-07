"""Method-sensitivity computations (page 4, questions 5–6). No streamlit.

Each check ignores the one filter it studies: the confidence check ignores the confidence
filter, the static check ignores the static toggle. The region audit covers the whole download
box before cleaning, so no sidebar filter applies to it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import pandas as pd

#: Confidence scenarios, broadest first: key -> classes kept.
CONFIDENCE_SCENARIOS: dict[str, tuple[str, ...]] = {
    "all": ("low", "nominal", "high"),
    "nominal_high": ("nominal", "high"),
    "high": ("high",),
}
INDONESIA = "Indonesia"


@dataclass(frozen=True)
class Scenario:
    """Hotspots kept by one confidence scenario."""

    key: str
    hotspots: int
    share_of_all: float  # % of the "all classes" total


@dataclass(frozen=True)
class RegionSplit:
    """Detections in the download box inside and outside Indonesia."""

    total: int
    inside: int
    outside: pd.DataFrame  # region_class, country, deteksi (sorted, Indonesia removed)

    @property
    def outside_total(self) -> int:
        return int(self.outside["deteksi"].sum())

    @property
    def inside_pct(self) -> float:
        return self.inside / self.total * 100 if self.total else 0.0

    @property
    def outside_pct(self) -> float:
        return self.outside_total / self.total * 100 if self.total else 0.0


@dataclass(frozen=True)
class StaticSummary:
    """Detections flagged as static heat sources within the other filters."""

    static: int
    total: int

    @property
    def share(self) -> float:
        return self.static / self.total * 100 if self.total else 0.0


@dataclass(frozen=True)
class MethodFacts:
    """Values for the method notes, read from ``cleaning_metadata.json`` (None if absent)."""

    bbox: dict[str, float] | None
    period: tuple[str, str] | None
    nearest_province_km: float | None
    static_min_share_pct: float | None
    frp_cap_mw: float | None
    timezones: dict[str, int] | None
    night_incomplete_dates: tuple[str, ...]
    rows_raw: int | None
    rows_clean: int | None


def confidence_scenarios(daily: pd.DataFrame) -> list[Scenario]:
    """Totals for each confidence scenario (``daily`` must ignore the confidence filter)."""
    totals = {
        key: int(daily.loc[daily["conf_class"].isin(classes), "n_hotspot"].sum())
        for key, classes in CONFIDENCE_SCENARIOS.items()
    }
    base = totals["all"]
    return [Scenario(k, v, v / base * 100 if base else 0.0) for k, v in totals.items()]


def confidence_weekly(daily: pd.DataFrame) -> pd.DataFrame:
    """Weekly hotspots per scenario (``week_start, scenario, n_hotspot``)."""
    frames = [
        daily.loc[daily["conf_class"].isin(classes)]
        .groupby("week_start", as_index=False)["n_hotspot"]
        .sum()
        .assign(scenario=key)
        for key, classes in CONFIDENCE_SCENARIOS.items()
    ]
    return pd.concat(frames, ignore_index=True)


def pattern_correlation(weekly: pd.DataFrame) -> float | None:
    """Lowest Pearson correlation between the weekly "all" series and each narrower scenario.

    A value close to 1 means the scenarios share the seasonal pattern and differ in level.
    """
    wide = weekly.pivot(index="week_start", columns="scenario", values="n_hotspot").fillna(0)
    if len(wide) < 3 or "all" not in wide:
        return None
    others = [c for c in wide.columns if c != "all"]
    values = [wide["all"].corr(wide[c]) for c in others]
    values = [v for v in values if pd.notna(v)]
    return float(min(values)) if values else None


def region_split(audit: pd.DataFrame) -> RegionSplit:
    """Inside/outside Indonesia from the region audit."""
    inside = int(audit.loc[audit["region_class"] == INDONESIA, "deteksi"].sum())
    outside = audit.loc[audit["region_class"] != INDONESIA, ["region_class", "country", "deteksi"]]
    outside = outside.sort_values("deteksi", ascending=False).reset_index(drop=True)
    return RegionSplit(total=int(audit["deteksi"].sum()), inside=inside, outside=outside)


def static_summary(daily: pd.DataFrame) -> StaticSummary:
    """Static-source detections (``daily`` must ignore the static toggle)."""
    return StaticSummary(
        static=int(daily.loc[daily["is_static_source"], "n_hotspot"].sum()),
        total=int(daily["n_hotspot"].sum()),
    )


def _number(pattern: str, text: str) -> float | None:
    match = re.search(pattern, text or "")
    return float(match.group(1)) if match else None


def method_facts(metadata: dict[str, Any]) -> MethodFacts:
    """Pull the thresholds and settings quoted in the method notes."""
    rules = metadata.get("rules", {})
    source = str(metadata.get("source", ""))
    bbox = None
    box = re.search(r"\{[^}]*\}", source)
    if box:
        pairs = re.findall(r"'(\w+)':\s*(-?[\d.]+)", box.group(0))
        bbox = {k: float(v) for k, v in pairs} or None
    period = metadata.get("period_local")
    rows = metadata.get("rows", {})
    return MethodFacts(
        bbox=bbox,
        period=tuple(period) if period else None,
        nearest_province_km=_number(r"<=\s*([\d.]+)\s*km", rules.get("province_assignment", "")),
        static_min_share_pct=_number(r">=\s*([\d.]+)%", rules.get("static_source", "")),
        frp_cap_mw=rules.get("frp_capped_mw"),
        timezones=rules.get("local_time"),
        night_incomplete_dates=tuple(rules.get("night_pass_incomplete_dates", ())),
        rows_raw=rows.get("raw"),
        rows_clean=rows.get("clean"),
    )
