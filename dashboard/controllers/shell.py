"""App frame: page config, theme, sidebar topic and navigation, source note, errors."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import streamlit as st

from dashboard.controllers import data
from dashboard.models import provenance
from dashboard.models.sources import DataError
from dashboard.views import shell as view
from dashboard.views.components import altair_theme
from dashboard.views.components.i18n import init_language, language_switch, tr
from karhutla import config

logger = logging.getLogger(__name__)

DASHBOARD_DIR = Path(__file__).resolve().parents[1]
PAGE_SCRIPTS_DIR = DASHBOARD_DIR / "page_scripts"
PAGE_ICON = ":material/local_fire_department:"


@dataclass(frozen=True)
class PageSpec:
    """One page. Text fields are (English, Indonesian) pairs; ``id`` is the URL path."""

    id: str
    icon: str
    nav: tuple[str, str]
    eyebrow: tuple[str, str]
    title: tuple[str, str]
    intro: tuple[str, str]


PAGES = (
    PageSpec(
        "many_numbers",
        ":material/stacked_bar_chart:",
        ("Many numbers", "Banyak angka"),
        ("Burned area · 2026", "Luas lahan terbakar · 2026"),
        ("One fire season, many numbers", "Satu musim kebakaran, banyak angka"),
        (
            "Indonesia's 2026 burned-area estimates differ by source and by period. "
            "Check which number and definition you are quoting.",
            "Perkiraan luas lahan terbakar 2026 berbeda menurut sumber dan rentang waktunya. "
            "Pastikan angka mana dan definisi apa yang Anda kutip.",
        ),
    ),
    PageSpec(
        "when_where",
        ":material/calendar_month:",
        ("When and where", "Kapan dan di mana"),
        ("Hotspots · Jun–Dec 2026", "Titik panas · Jun–Des 2026"),
        ("When and where hotspots peaked", "Kapan dan di mana titik panas memuncak"),
        (
            "Daily and weekly satellite hotspot detections by province.",
            "Titik panas yang tertangkap satelit, per hari dan per minggu, menurut provinsi.",
        ),
    ),
    PageSpec(
        "border_provinces",
        ":material/border_outer:",
        ("Border provinces", "Provinsi perbatasan"),
        ("Border provinces · 2026", "Provinsi perbatasan · 2026"),
        (
            "Seven border provinces account for about a third of hotspots",
            "Tujuh provinsi perbatasan menyumbang sekitar sepertiga titik panas",
        ),
        (
            "Weekly hotspots in the seven land-border provinces compared with all other provinces.",
            "Titik panas mingguan di tujuh provinsi yang berbatasan darat dengan negara lain, "
            "dibandingkan dengan provinsi lainnya.",
        ),
    ),
    PageSpec(
        "method_choices",
        ":material/tune:",
        ("Method choices", "Pilihan cara hitung"),
        ("Method · sensitivity", "Cara hitung · kepekaan"),
        ("Numbers depend on method choices", "Angka bergantung pada cara menghitung"),
        (
            "How confidence filters, country boundaries and static heat sources change the totals.",
            "Bagaimana tingkat keyakinan satelit, batas negara, dan sumber panas tetap "
            "mengubah jumlah titik panas.",
        ),
    ),
)
PAGES_BY_ID = {page.id: page for page in PAGES}


def run() -> None:
    """Configure the app, draw the sidebar frame, and run the selected page.

    The built-in navigation is hidden so the sidebar can start with the topic; page links,
    the page's own filters and the source note follow in that order.
    """
    st.set_page_config(page_title="Karhutla 2026 Hotspots", page_icon=PAGE_ICON, layout="wide")
    altair_theme.enable()
    view.apply_layout()
    init_language()  # before any text, so everything below uses the chosen language
    pages = [
        st.Page(
            PAGE_SCRIPTS_DIR / f"{spec.id}.py",
            title=tr(*spec.nav),
            icon=spec.icon,
            url_path=spec.id,
            default=index == 0,
        )
        for index, spec in enumerate(PAGES)
    ]
    page = st.navigation(pages, position="hidden")
    view.render_sidebar_topic()
    view.render_sidebar_nav(pages)
    language_switch()
    try:
        page.run()
    except DataError as err:
        logger.error("Page %r stopped: %s", page.url_path, err)
        view.render_data_error(err.kind)
    except Exception:  # last resort: plain message for users, traceback in the log
        logger.exception("Page %r failed", page.url_path)
        view.render_unexpected_error()
    view.render_sidebar_note(config.AUTHOR, _provenance())


def _provenance() -> provenance.Provenance:
    """Source names and dates; a missing file leaves its part out instead of stopping the app."""
    metadata = reference = None
    try:
        metadata = data.cleaning_metadata()
    except DataError as err:
        logger.warning("Source note without cleaning metadata: %s", err)
    try:
        reference = data.reference_figures()
    except DataError as err:
        logger.warning("Source note without reference figures: %s", err)
    return provenance.build(metadata, reference)


def page_header(page_id: str) -> None:
    """Eyebrow, conclusion title and intro of a page, from ``PAGES``."""
    spec = PAGES_BY_ID[page_id]
    view.render_page_header(tr(*spec.eyebrow), tr(*spec.title), tr(*spec.intro))


def placeholder_page(page_id: str) -> None:
    """Stub body for a page that a later step builds."""
    page_header(page_id)
    view.render_coming_soon()
    view.render_footer(view.source_note())
