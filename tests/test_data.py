"""Spec §6 numbers that the models must reproduce from the processed files."""

import pandas as pd

from dashboard.models import border as bd
from dashboard.models import hotspots, method
from dashboard.models import reference as ref
from dashboard.models.filters import DEFAULTS, FilterState, apply_filters


def test_reference_figures(reference: pd.DataFrame) -> None:
    assert len(reference) == 6
    assert int((~reference["use_default"]).sum()) == 2
    assert len(ref.default_rows(reference)) == 4


def test_page1_kpis(reference: pd.DataFrame) -> None:
    figures = [(f.qualifier, round(f.burned_area_ha)) for f in ref.kpi_figures(reference)]
    assert figures == [("=", 107_465), ("=", 202_004), ("≈", 103_000), ("≥", 285_914)]


def test_page1_yoy(reference: pd.DataFrame) -> None:
    assert [y.yoy_pct for y in ref.sipongi_yoy(reference)] == [366, 69]


def test_hotspot_totals(daily: pd.DataFrame) -> None:
    assert apply_filters(daily, DEFAULTS)["n_hotspot"].sum() == 629_234
    with_static = FilterState(include_static=True)
    assert apply_filters(daily, with_static)["n_hotspot"].sum() == 648_906


def test_peak_day(daily: pd.DataFrame) -> None:
    filtered = apply_filters(daily, DEFAULTS)
    assert hotspots.kpis(filtered).peak_day == pd.Timestamp("2026-10-14")
    assert hotspots.trend(filtered, "weekly").peak_date == pd.Timestamp("2026-10-05")


def test_border_share(border: pd.DataFrame) -> None:
    filtered = apply_filters(border, DEFAULTS, date_col="week_start")
    totals = bd.totals(filtered)
    assert round(totals.share, 1) == 35.3
    assert (totals.border_provinces, totals.other_provinces) == (7, 31)
    assert totals.border + totals.other == 629_234


def test_outside_indonesia(audit: pd.DataFrame) -> None:
    split = method.region_split(audit)
    assert (split.outside_total, split.total) == (31_311, 680_501)
    assert round(split.outside_pct, 1) == 4.6
    assert round(split.inside_pct, 1) == 95.4


def test_map_grid_fits_altair_limit(daily: pd.DataFrame) -> None:
    from dashboard.models import sources

    grid = apply_filters(sources.load_grid_weekly(), DEFAULTS, date_col="week_start")
    cells = hotspots.map_grid(grid)
    assert len(cells.table) <= hotspots.MAP_ROW_LIMIT
    assert cells.table["n_hotspot"].sum() == 629_234


def test_rank_shift_caveat_province() -> None:
    from dashboard.models import sources
    from karhutla import config

    shift = hotspots.rank_shift(
        sources.load_province_month_rank(), config.SCENARIO_NO_STATIC, *config.RANK_SHIFT_MONTHS
    )
    assert hotspots.province_ranks(shift, "Sulawesi Tenggara") == (17, 4)


def test_static_sources(daily: pd.DataFrame) -> None:
    summary = method.static_summary(apply_filters(daily, DEFAULTS, use_static=False))
    assert summary.static == 19_672
    assert round(summary.share, 1) == 3.0


def test_confidence_scenarios(daily: pd.DataFrame) -> None:
    filtered = apply_filters(daily, DEFAULTS, use_confidence=False)
    totals = {s.key: s.hotspots for s in method.confidence_scenarios(filtered)}
    assert totals["all"] == 629_234
    assert totals["high"] < totals["nominal_high"] < totals["all"]


def test_method_facts_from_metadata() -> None:
    from dashboard.models import sources

    facts = method.method_facts(sources.load_cleaning_metadata())
    assert facts.bbox == {"lon_min": 95.0, "lat_min": -11.0, "lon_max": 141.05, "lat_max": 6.0}
    assert facts.nearest_province_km == 5.0
    assert facts.static_min_share_pct == 20.0
    assert round(facts.frp_cap_mw, 2) == 58.38
