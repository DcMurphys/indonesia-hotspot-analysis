"""Readers for the read-only inputs in ``data/`` (explicit dtypes, boolean parsing, checks).

Every loader takes an optional path (tests can point elsewhere) and raises ``DataError`` when a
file is missing, unreadable or lacks required columns. Files are never modified.
This module must not import streamlit.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from karhutla import config

_BOOL_MAP = {"True": True, "False": False}


class DataError(Exception):
    """A required input could not be used. ``kind`` is missing, unreadable or invalid."""

    def __init__(self, name: str, kind: str, path: Path, detail: str = "") -> None:
        super().__init__(f"{name} ({kind}): {path} {detail}".strip())
        self.name, self.kind, self.path = name, kind, path


def _read_csv(
    name: str, path: Path, required: list[str], dates: list[str], bools: list[str]
) -> pd.DataFrame:
    """Read a CSV, check its columns, parse dates and ``True``/``False`` text columns."""
    if not path.is_file():
        raise DataError(name, "missing", path)
    try:
        df = pd.read_csv(path, dtype={c: "string" for c in bools})
    except (OSError, ValueError) as err:
        raise DataError(name, "unreadable", path, str(err)) from err
    absent = sorted(set(required) - set(df.columns))
    if absent:
        raise DataError(name, "invalid", path, f"missing columns {absent}")
    for col in dates:
        df[col] = pd.to_datetime(df[col])
    for col in bools:
        values = df[col].map(_BOOL_MAP)
        if values.isna().any():
            raise DataError(name, "invalid", path, f"non-boolean values in {col}")
        df[col] = values.astype(bool)
    return df


def _read_json(name: str, path: Path) -> Any:
    if not path.is_file():
        raise DataError(name, "missing", path)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise DataError(name, "unreadable", path, str(err)) from err


def load_reference_figures(path: Path = config.REFERENCE_FIGURES_PATH) -> pd.DataFrame:
    """Six sourced burned-area rows (source × period)."""
    return _read_csv(
        "reference_figures",
        path,
        required=[
            "source",
            "source_type",
            "period_label",
            "burned_area_ha",
            "qualifier",
            "yoy_pct",
            "use_default",
            "citation_publisher",
            "citation_url",
            "citation_date",
        ],
        dates=["period_start", "period_end", "citation_date", "accessed_date"],
        bools=["use_default"],
    )


def load_daily_province(path: Path = config.DAILY_PROVINCE_PATH) -> pd.DataFrame:
    """Hotspots by local date × province × confidence × day/night × static flag."""
    return _read_csv(
        "hotspot_daily_province",
        path,
        required=[
            "local_date",
            "province",
            "conf_class",
            "daynight",
            "n_hotspot",
            "frp_sum",
            "frp_capped_sum",
            "week_start",
        ],
        dates=["local_date", "week_start"],
        bools=["is_static_source", "is_border", "night_pass_incomplete"],
    )


def load_grid_weekly(path: Path = config.GRID_WEEKLY_PATH) -> pd.DataFrame:
    """Hotspots by week × 0.1° grid cell × province × confidence × day/night × static flag."""
    return _read_csv(
        "hotspot_grid_weekly",
        path,
        required=["week_start", "grid_lat", "grid_lon", "province", "n_hotspot"],
        dates=["week_start"],
        bools=["is_static_source"],
    )


def load_province_month_rank(path: Path = config.PROVINCE_MONTH_RANK_PATH) -> pd.DataFrame:
    """Monthly province ranks for both static-source scenarios."""
    df = _read_csv(
        "province_month_rank",
        path,
        required=["month", "province", "n_hotspot", "rank", "scenario"],
        dates=[],
        bools=["is_border", "is_top10", "is_partial_month"],
    )
    for col in ("rank_prev_month", "rank_change"):
        df[col] = df[col].astype("Int64")
    return df


def load_weekly_border_group(path: Path = config.WEEKLY_BORDER_GROUP_PATH) -> pd.DataFrame:
    """Weekly hotspots for the seven border provinces and the other-provinces group."""
    return _read_csv(
        "weekly_border_group",
        path,
        required=["week_start", "group", "conf_class", "n_hotspot", "n_provinces"],
        dates=["week_start"],
        bools=["is_static_source", "is_border"],
    )


def load_region_audit(path: Path = config.REGION_AUDIT_PATH) -> pd.DataFrame:
    """Detections in the bounding box by region class and country."""
    return _read_csv("region_audit", path, ["region_class", "country", "deteksi", "pct"], [], [])


def load_cleaning_metadata(path: Path = config.CLEANING_METADATA_PATH) -> dict[str, Any]:
    """Cleaning rules, thresholds and row counts."""
    return _read_json("cleaning_metadata", path)


def load_province_geojson(path: Path = config.PROVINCE_GEOJSON_PATH) -> dict[str, Any]:
    """The 38 province outlines (GeoJSON, property ``name``)."""
    return _read_json("province_geojson", path)
