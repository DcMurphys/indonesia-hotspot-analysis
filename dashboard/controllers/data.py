"""Cached access to the read-only inputs.

Frames and small records use ``st.cache_data``. Every cache key includes the file's
modification time, so a re-exported file is picked up without restarting the app. Loaders
raise ``DataError``, which is never cached.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from dashboard.models import sources
from karhutla import config


def _key(path: Path) -> tuple[str, float]:
    """Cache key for one file: its path and modification time (0 if missing)."""
    try:
        return str(path), path.stat().st_mtime
    except OSError:
        return str(path), 0.0  # the loader reports the missing file


# Every argument is part of the cache key, so ``mtime`` keeps its plain name although unused.
@st.cache_data(show_spinner=False)
def _reference(path: str, mtime: float) -> pd.DataFrame:
    return sources.load_reference_figures(Path(path))


@st.cache_data(show_spinner=False)
def _daily(path: str, mtime: float) -> pd.DataFrame:
    return sources.load_daily_province(Path(path))


@st.cache_data(show_spinner=False)
def _grid(path: str, mtime: float) -> pd.DataFrame:
    return sources.load_grid_weekly(Path(path))


@st.cache_data(show_spinner=False)
def _rank(path: str, mtime: float) -> pd.DataFrame:
    return sources.load_province_month_rank(Path(path))


@st.cache_data(show_spinner=False)
def _border(path: str, mtime: float) -> pd.DataFrame:
    return sources.load_weekly_border_group(Path(path))


@st.cache_data(show_spinner=False)
def _audit(path: str, mtime: float) -> pd.DataFrame:
    return sources.load_region_audit(Path(path))


@st.cache_data(show_spinner=False)
def _metadata(path: str, mtime: float) -> dict[str, Any]:
    return sources.load_cleaning_metadata(Path(path))


@st.cache_data(show_spinner=False)
def _geojson(path: str, mtime: float) -> dict[str, Any]:
    return sources.load_province_geojson(Path(path))


def reference_figures() -> pd.DataFrame:
    """``reference_figures.csv``."""
    return _reference(*_key(config.REFERENCE_FIGURES_PATH))


def daily_province() -> pd.DataFrame:
    """``hotspot_daily_province.csv``."""
    return _daily(*_key(config.DAILY_PROVINCE_PATH))


def grid_weekly() -> pd.DataFrame:
    """``hotspot_grid_weekly.csv``."""
    return _grid(*_key(config.GRID_WEEKLY_PATH))


def province_month_rank() -> pd.DataFrame:
    """``province_month_rank.csv``."""
    return _rank(*_key(config.PROVINCE_MONTH_RANK_PATH))


def weekly_border_group() -> pd.DataFrame:
    """``weekly_border_group.csv``."""
    return _border(*_key(config.WEEKLY_BORDER_GROUP_PATH))


def region_audit() -> pd.DataFrame:
    """``region_audit.csv``."""
    return _audit(*_key(config.REGION_AUDIT_PATH))


def cleaning_metadata() -> dict[str, Any]:
    """``cleaning_metadata.json``."""
    return _metadata(*_key(config.CLEANING_METADATA_PATH))


def province_geojson() -> dict[str, Any]:
    """``indonesiaHigh.json``."""
    return _geojson(*_key(config.PROVINCE_GEOJSON_PATH))
