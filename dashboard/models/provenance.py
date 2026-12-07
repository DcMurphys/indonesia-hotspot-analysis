"""Where the dashboard's data come from and when they were retrieved (sidebar note).

Values are read from ``cleaning_metadata.json`` and ``reference_figures.csv``. Missing pieces
are left as ``None`` so the note can still be shown. This module must not import streamlit.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class Provenance:
    """Source names and dates shown under the sidebar filters."""

    hotspot_source: str | None  # e.g. "NASA FIRMS VIIRS NOAA-20"
    processed_on: pd.Timestamp | None  # when the cleaning notebook produced the files
    clean_detections: int | None
    province_boundaries: str | None
    country_boundaries: str | None
    references_accessed_on: pd.Timestamp | None
    reference_sources: tuple[str, ...]


def build(metadata: dict[str, Any] | None, reference: pd.DataFrame | None) -> Provenance:
    """Collect source names and dates from the cleaning metadata and the reference table."""
    metadata = metadata or {}
    source = str(metadata.get("source", ""))
    hotspot_source = "NASA FIRMS VIIRS NOAA-20" if "VIIRS_NOAA20" in source else source or None
    generated = metadata.get("generated_at_utc")
    boundaries = metadata.get("boundaries", {})
    accessed = None
    sources: tuple[str, ...] = ()
    if reference is not None and not reference.empty:
        accessed = reference["accessed_date"].max()
        sources = tuple(dict.fromkeys(reference["source"]))
    return Provenance(
        hotspot_source=hotspot_source,
        processed_on=pd.Timestamp(generated) if generated else None,
        clean_detections=metadata.get("rows", {}).get("clean"),
        province_boundaries=boundaries.get("province"),
        country_boundaries=boundaries.get("country"),
        references_accessed_on=accessed,
        reference_sources=sources,
    )
