"""Altair theme ``rimberio``: Open Sans labels, Playfair Display titles, light horizontal grid."""

import altair as alt

from dashboard.views.components import palette as p

THEME_NAME = "rimberio"


@alt.theme.register(THEME_NAME, enable=False)
def rimberio() -> alt.theme.ThemeConfig:
    """Vega-Lite config shared by every chart (spec §5: no vertical gridlines, no outlines)."""
    return {
        "config": {
            "background": "transparent",
            "font": p.BODY_FONT,
            "view": {"stroke": None},
            "title": {
                "font": p.HEADING_FONT,
                "fontSize": 20,
                "fontWeight": "normal",
                "color": p.MOCHA,
                "anchor": "start",
                "offset": 12,
                "subtitleFont": p.BODY_FONT,
                "subtitleFontSize": 13,
                "subtitleColor": p.SLATE,
            },
            "axis": {
                "labelFont": p.BODY_FONT,
                "labelFontSize": 12,
                "labelColor": p.SLATE,
                "titleFont": p.BODY_FONT,
                "titleFontSize": 12,
                "titleFontWeight": 600,
                "titleColor": p.MOCHA,
                "domain": False,
                "tickColor": p.GRID,
                "gridColor": p.GRID,
                "gridOpacity": 0.6,
            },
            "axisX": {"grid": False},
            "axisY": {"grid": True},
            "legend": {
                "labelFont": p.BODY_FONT,
                "labelColor": p.MOCHA,
                "titleFont": p.BODY_FONT,
                "titleColor": p.MOCHA,
                "orient": "top",
            },
            "header": {"labelFont": p.BODY_FONT, "labelColor": p.MOCHA, "titleFont": p.BODY_FONT},
            "range": {"category": p.SERIES, "heatmap": p.SEQUENTIAL, "ramp": p.SEQUENTIAL},
            "mark": {"color": p.ACCENT},
            "bar": {"color": p.ACCENT},
            "line": {"color": p.ACCENT, "strokeWidth": 2.5},
            "point": {"color": p.ACCENT, "filled": True},
            "rule": {"color": p.MOCHA},
            "text": {"font": p.BODY_FONT, "color": p.MOCHA},
        }
    }


def enable() -> None:
    """Enable the theme for this session."""
    alt.theme.enable(THEME_NAME)
