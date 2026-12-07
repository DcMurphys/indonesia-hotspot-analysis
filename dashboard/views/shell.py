"""Shared page frame: sidebar topic, navigation and source note, page header, footer, errors."""

from __future__ import annotations

import streamlit as st

from dashboard.models.provenance import Provenance
from dashboard.views.components import palette
from dashboard.views.components.format import count
from dashboard.views.components.i18n import day, tr

CHART_GAP = "1rem"  # extra space above and below every chart, so charts do not crowd each other
_LAYOUT_CSS = f"""<style>
[data-testid="stElementContainer"]:has([data-testid="stVegaLiteChart"]) {{
    padding-top: {CHART_GAP};
    padding-bottom: {CHART_GAP};
}}
</style>"""


def apply_layout() -> None:
    """Page-wide spacing rules (one style block, no visible output)."""
    st.html(_LAYOUT_CSS)


def firms_products() -> str:
    """Which FIRMS product covers which months."""
    return tr(
        "standard processing for June–August, near real-time for September–December",
        "data olahan standar untuk Juni–Agustus, data cepat (near real-time) untuk "
        "September–Desember",
    )


def source_note() -> str:
    """One-line hotspot source and data date for page footnotes."""
    return tr(
        "Hotspots: NASA FIRMS VIIRS NOAA-20, internal analysis (not official figures). "
        "Data to 6 Dec 2026.",
        "Titik panas: NASA FIRMS VIIRS NOAA-20, hasil analisis sendiri (bukan angka resmi). "
        "Data sampai 6 Des 2026.",
    )


def not_burned_area() -> str:
    """The main limitation of hotspot counts."""
    return tr(
        "Hotspots are satellite detections of heat, not burned area.",
        "Titik panas adalah panas yang tertangkap satelit, bukan luas lahan yang terbakar.",
    )


def render_sidebar_topic() -> None:
    """Topic block at the top of the sidebar (replaces a logo)."""
    with st.sidebar:
        st.html(
            f"<p style='color:{palette.OLIVE};font-weight:700;letter-spacing:.12em;"
            f"text-transform:uppercase;font-size:.8rem;margin:0'>Karhutla 2026</p>"
        )
        st.subheader(
            tr("Indonesia's 2026 fire season", "Musim kebakaran hutan dan lahan 2026"),
            anchor=False,
        )
        st.caption(
            tr(
                "Satellite hotspots and burned-area estimates, 1 June – 6 December 2026 "
                "(local time).",
                "Titik panas dari satelit dan perkiraan luas lahan terbakar, 1 Juni – "
                "6 Desember 2026 (waktu setempat).",
            )
        )


def render_sidebar_nav(pages: list) -> None:
    """Page links under the topic block."""
    with st.sidebar:
        for page in pages:
            st.page_link(page)


def render_sidebar_note(author: str, source: Provenance) -> None:
    """Author, data sources and retrieval dates at the bottom of the sidebar."""
    lines = [tr(f"**Prepared by {author}**", f"**Disusun oleh {author}**")]
    if source.hotspot_source:
        text = (
            tr("**Hotspots:**", "**Titik panas:**")
            + f" {source.hotspot_source} ({firms_products()})"
        )
        if source.clean_detections is not None:
            n = count(source.clean_detections)
            text += tr(f", {n} detections after cleaning", f", {n} titik setelah dibersihkan")
        if source.processed_on is not None:
            d = day(source.processed_on)
            text += tr(f"; downloaded and processed {d}", f"; diunduh dan diolah {d}")
        lines.append(text + ".")
    if source.reference_sources:
        names = ", ".join(source.reference_sources)
        text = tr(
            f"**Burned area:** {names}, as published",
            f"**Luas terbakar:** {names}, sesuai publikasi",
        )
        if source.references_accessed_on is not None:
            d = day(source.references_accessed_on)
            text += tr(f"; accessed {d}", f"; diakses {d}")
        lines.append(text + ".")
    bounds = [b for b in (source.province_boundaries, source.country_boundaries) if b]
    if bounds:
        lines.append(tr("**Boundaries:** ", "**Batas wilayah:** ") + "; ".join(bounds) + ".")
    lines.append(
        tr(
            "Hotspot counts are internal analysis results, not official figures. Sources and "
            "links are listed on the *Many numbers* page.",
            "Jumlah titik panas adalah hasil analisis sendiri, bukan angka resmi. Daftar "
            "sumber dan tautannya ada di halaman *Banyak angka*.",
        )
    )
    with st.sidebar:
        st.divider()
        st.caption("  \n".join(lines))


def render_chart_title(text: str, subtitle: str | None = None) -> None:
    """Conclusion title (and optional unit line) for a group of charts, styled like an Altair
    chart title and subtitle."""
    sub = (
        f"<p style='font-size:13px;color:{palette.SLATE};margin:2px 0 0'>{subtitle}</p>"
        if subtitle
        else ""
    )
    st.html(
        f'<p style=\'font-family:"{palette.HEADING_FONT}",serif;font-size:20px;'
        f"color:{palette.MOCHA};margin:0;line-height:1.3'>{text}</p>{sub}"
    )


def render_page_header(eyebrow: str, title: str, intro: str) -> None:
    """Eyebrow (Olive, uppercase) → conclusion title → short Olive divider → intro."""
    st.html(
        f"<p style='color:{palette.OLIVE};font-weight:700;letter-spacing:.12em;"
        f"text-transform:uppercase;margin:0'>{eyebrow}</p>"
    )
    st.title(title)
    st.html(f"<div style='width:72px;height:6px;background:{palette.OLIVE};margin:0 0 8px'></div>")
    st.markdown(intro)


def render_coming_soon() -> None:
    """Placeholder body for a page that is not built yet."""
    st.info(
        tr("This page is being prepared.", "Halaman ini sedang disiapkan."),
        icon=":material/schedule:",
    )


def render_footer(note: str) -> None:
    """Footnote at the end of every page: source, data date and one limitation."""
    st.divider()
    st.caption(f":material/info: {note}")


def _other_pages_hint() -> str:
    return tr("The other pages may still work.", "Halaman lain mungkin masih bisa dibuka.")


def render_data_error(kind: str) -> None:
    """Plain message when a file the page needs is missing or invalid."""
    messages = {
        "missing": tr(
            "Some information this page needs is not available right now.",
            "Sebagian data untuk halaman ini sedang tidak tersedia.",
        ),
        "unreadable": tr(
            "Some information this page needs could not be opened.",
            "Sebagian data untuk halaman ini tidak bisa dibuka.",
        ),
        "invalid": tr(
            "Some information this page needs did not pass its quality check.",
            "Sebagian data untuk halaman ini tidak lolos pemeriksaan mutu.",
        ),
    }
    st.error(
        f"{messages.get(kind, messages['unreadable'])} {_other_pages_hint()}",
        icon=":material/error:",
    )


def render_unexpected_error() -> None:
    """Plain message for any other failure while showing a page."""
    st.error(
        tr(
            "Something went wrong while showing this page.",
            "Terjadi masalah saat menampilkan halaman ini.",
        )
        + f" {_other_pages_hint()}",
        icon=":material/error:",
    )
