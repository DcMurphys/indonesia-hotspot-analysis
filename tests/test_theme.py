"""The Streamlit theme and the palette tokens stay identical."""

import tomllib
from pathlib import Path

from dashboard.views.components import palette

ROOT = Path(__file__).resolve().parents[1]
THEME = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text())["theme"]


def test_palette_matches_theme() -> None:
    for key, token in palette.THEME_TOKENS.items():
        assert THEME[key].upper() == token.upper(), key


def test_chart_colors_match_series() -> None:
    assert [c.upper() for c in THEME["chartCategoricalColors"]] == palette.SERIES
