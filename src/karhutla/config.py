"""Shared constants for the notebook outputs and the Streamlit app.

The notebook ``notebooks/karhutla_hotspot_analysis.ipynb`` is the source of truth for every
processed file. Thresholds used by the cleaning (static-source share, FRP cap, …) are read
from ``cleaning_metadata.json`` at runtime, not copied here.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Final

# ===== Repository paths (src/karhutla -> repository root) =====
PROJECT_ROOT: Final = Path(__file__).resolve().parents[2]
DATA_DIR: Final = PROJECT_ROOT / "data"
PROCESSED_DIR: Final = DATA_DIR / "processed"
REFERENCE_DIR: Final = DATA_DIR / "reference"
EXTERNAL_DIR: Final = DATA_DIR / "external"

REFERENCE_FIGURES_PATH: Final = REFERENCE_DIR / "reference_figures.csv"
DAILY_PROVINCE_PATH: Final = PROCESSED_DIR / "hotspot_daily_province.csv"
GRID_WEEKLY_PATH: Final = PROCESSED_DIR / "hotspot_grid_weekly.csv"
PROVINCE_MONTH_RANK_PATH: Final = PROCESSED_DIR / "province_month_rank.csv"
WEEKLY_BORDER_GROUP_PATH: Final = PROCESSED_DIR / "weekly_border_group.csv"
REGION_AUDIT_PATH: Final = PROCESSED_DIR / "region_audit.csv"
CLEANING_METADATA_PATH: Final = PROCESSED_DIR / "cleaning_metadata.json"
PROVINCE_GEOJSON_PATH: Final = EXTERNAL_DIR / "indonesiaHigh.json"

# ===== Analysis period (local time, spec §2) =====
PERIOD_START: Final = date(2026, 6, 1)
PERIOD_END: Final = date(2026, 12, 6)

# ===== Stored category values (Indonesian in the files) =====
CONF_CLASSES: Final = ("low", "nominal", "high")
DAYNIGHT_VALUES: Final = ("Siang", "Malam")
SCENARIO_NO_STATIC: Final = "tanpa sumber statis"
NON_BORDER_GROUP: Final = "Non-perbatasan"

# ===== Page 2 rank shift (question 4) =====
RANK_SHIFT_MONTHS: Final = ("2026-09", "2026-11")
RANK_SHIFT_CAVEAT_PROVINCE: Final = "Sulawesi Tenggara"  # persistent industrial heat sources

# ===== Display =====
AUTHOR: Final = "Dwi Cahaya Dharma"
