"""Shared fixtures: the real read-only inputs, loaded once per test session."""

import pandas as pd
import pytest

from dashboard.models import sources


@pytest.fixture(scope="session")
def reference() -> pd.DataFrame:
    return sources.load_reference_figures()


@pytest.fixture(scope="session")
def daily() -> pd.DataFrame:
    return sources.load_daily_province()


@pytest.fixture(scope="session")
def border() -> pd.DataFrame:
    return sources.load_weekly_border_group()


@pytest.fixture(scope="session")
def audit() -> pd.DataFrame:
    return sources.load_region_audit()
