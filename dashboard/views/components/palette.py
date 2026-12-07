"""Rimberio colour tokens ("Dwi Cahaya Dharma" brand), the single place for colours in code.

They replace the generic dashboard palette one-to-one while
keeping its rules: one accent per chart, accent = "the thing this chart is about", Slate or
Grid = comparison.

| Palette role            | Generic    | Token              |
| ----------------------- | ---------- | ------------------ |
| Accent (focus data)     | #C2410C    | TERRACOTTA #B5562F |
| Secondary               | #FDBA74    | PEACH #E3A07E      |
| Comparison              | #475569    | SLATE #4A6378      |
| Background data         | #CBD5E1    | GRID #C9BFAE       |
| Heatmap white → #7C2D12 |            | SEQUENTIAL         |
| Text                    | #1F2937    | MOCHA #422B1C      |
| Card background         | #F8FAFC    | WHITE on CREAM     |

Contrast on Cream: Mocha 11.8:1, Olive 6.0:1, Slate 5.6:1, Terracotta 4.3:1 (large or bold
text only). Sage, Peach and Grid are fills/lines only, never text on Cream.
The theme values are mirrored in ``.streamlit/config.toml``; ``tests/test_theme.py`` checks
that both stay identical.
"""

CREAM = "#F9F1E8"  # page background
WHITE = "#FFFFFF"  # cards, sidebar, widgets
MOCHA = "#422B1C"  # body text and headings
OLIVE = "#645D1E"  # eyebrows, dividers, 4th series
TERRACOTTA = "#B5562F"  # accent: focus data, peaks; primaryColor
SLATE = "#4A6378"  # secondary text, comparison series, links
SAGE = "#909D7B"  # neutral series (fill only)
PEACH = "#E3A07E"  # secondary accent (fill only on Cream)
SAND = "#D9CBB5"  # secondary text on Mocha
GRID = "#C9BFAE"  # gridlines, borders, background data (non-text)

ACCENT = TERRACOTTA
COMPARISON = SLATE
BACKGROUND_DATA = GRID

SERIES = [SAGE, TERRACOTTA, SLATE, OLIVE]  # categorical order, max 4 series
SEQUENTIAL = [WHITE, PEACH, TERRACOTTA, MOCHA]  # heatmap low → high
SOURCE_COLORS = {"SiPongi": TERRACOTTA, "Nusantara Atlas": SLATE}  # page 1

# Typography: The Seasons (brand title font) is a commercial Canva font that cannot be served
# on the web; Playfair Display is the agreed proxy. Both fonts load in config.toml.
HEADING_FONT = "Playfair Display"
BODY_FONT = "Open Sans"

# Theme keys in .streamlit/config.toml and the token each one must equal.
THEME_TOKENS = {
    "primaryColor": TERRACOTTA,
    "backgroundColor": CREAM,
    "secondaryBackgroundColor": WHITE,
    "textColor": MOCHA,
    "linkColor": SLATE,
    "borderColor": GRID,
}
