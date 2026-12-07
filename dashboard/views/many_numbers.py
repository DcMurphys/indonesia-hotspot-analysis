"""One fire season, many numbers (page 1). Receives computed values only."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from dashboard.models.reference import Figure, Yoy
from dashboard.views import shell
from dashboard.views.components import charts, palette
from dashboard.views.components.format import count, hectares, signed_pct
from dashboard.views.components.i18n import day, show_chart, tr
from dashboard.views.components.kpi_card import Kpi, kpi_grid
from dashboard.views.components.labels import label, labeller, reference_note

SYMBOL = {"=": "", "≈": "≈", "≥": "≥"}  # prefix shown before a value


def _value(qualifier: str, hectare_value: float) -> str:
    """``≈103,000 ha`` style value with its qualifier symbol."""
    return f"{SYMBOL.get(qualifier, '')}{hectares(hectare_value)}"


def _kpi_label(source: str, period_label: str, qualifier: str) -> str:
    """``Nusantara Atlas · Jan–Jun 2026 (approx.)``; exact figures get no word."""
    word = "" if qualifier == "=" else f" ({label('qualifier', qualifier)})"
    return f"{source} · {label('period_label', period_label)}{word}"


def render_kpis(figures: list[Figure]) -> None:
    """Four burned-area cards in a 2 × 2 grid."""
    kpi_grid(
        [
            Kpi(
                _kpi_label(f.source, f.period_label, f.qualifier),
                _value(f.qualifier, f.burned_area_ha),
            )
            for f in figures
        ],
        columns=2,
    )


def _chart(table: pd.DataFrame) -> alt.LayerChart:
    df = table.assign(
        period=table["period_label"].map(labeller("period_label")),
        label=[
            _value(q, v) for q, v in zip(table["qualifier"], table["burned_area_ha"], strict=True)
        ],
    )
    return charts.grouped_bar(
        df,
        x="period",
        x_order=list(dict.fromkeys(df.sort_values("period_end")["period"])),
        offset="source",
        y="burned_area_ha",
        label="label",
        colors=palette.SOURCE_COLORS,
        title=tr(
            "The gap between sources widens when the period extends to July",
            "Selisih antarsumber makin lebar saat periodenya diperpanjang sampai Juli",
        ),
        x_title=tr("Period", "Periode"),
        y_title=tr("Burned area (ha)", "Luas terbakar (ha)"),
        tooltip=[
            alt.Tooltip("source:N", title=tr("Source", "Sumber")),
            alt.Tooltip("period:N", title=tr("Period", "Periode")),
            alt.Tooltip("label:N", title=tr("Burned area", "Luas terbakar")),
        ],
    )


def render_comparison(table: pd.DataFrame, yoy: list[Yoy]) -> None:
    """Grouped bar (2/3 width) and the SiPongi year-on-year column (1/3 width)."""
    left, right = st.columns([2, 1], gap="large")
    with left:
        show_chart(_chart(table), width="stretch")
        st.caption(
            tr(
                "Nusantara Atlas figures are approximate (Jan–Jun) and a minimum (Jan–Jul).",
                "Angka Nusantara Atlas adalah perkiraan (Jan–Jun) dan batas bawah (Jan–Jul).",
            )
        )
    with right:
        st.subheader(
            tr("SiPongi year-on-year change", "Kenaikan SiPongi dibanding tahun lalu"),
            anchor=False,
        )
        for item in yoy:
            period = label("period_label", item.period_label)
            st.metric(
                tr(f"{period} vs same period 2025", f"{period} dibanding 2025"),
                signed_pct(item.yoy_pct),
                border=True,
            )
        if len(yoy) == 2:
            a, b = signed_pct(yoy[0].yoy_pct), signed_pct(yoy[1].yoy_pct)
            st.markdown(
                tr(
                    "Moving the end of the period by one month changes the year-on-year "
                    f"headline from **{a}** to **{b}**.",
                    "Menggeser akhir periode satu bulan saja mengubah angka kenaikan dari "
                    f"**{a}** menjadi **{b}**.",
                )
            )


def _columns() -> dict[str, str]:
    """Table column names in the current language."""
    return {
        "source": tr("Source", "Sumber"),
        "period": tr("Period", "Periode"),
        "qualifier": tr("Qualifier", "Keterangan angka"),
        "area": tr("Burned area (ha)", "Luas terbakar (ha)"),
        "yoy": tr("YoY change", "Dibanding tahun lalu"),
        "reference": tr("Reference", "Rujukan"),
        "link": tr("Link", "Tautan"),
        "published": tr("Published", "Terbit"),
        "shown": tr("Shown in charts", "Dipakai di grafik"),
        "note": tr("Note", "Catatan"),
    }


def _display_table(table: pd.DataFrame, cols: dict[str, str]) -> pd.DataFrame:
    yes, no = tr("Yes", "Ya"), tr("No", "Tidak")
    return pd.DataFrame(
        {
            cols["source"]: table["source"],
            cols["period"]: table["period_label"].map(labeller("period_label")),
            cols["qualifier"]: table["qualifier"].map(labeller("qualifier")),
            cols["area"]: table["burned_area_ha"],
            cols["yoy"]: table["yoy_pct"].map(lambda v: "—" if pd.isna(v) else signed_pct(v)),
            cols["reference"]: table["citation_publisher"],
            cols["link"]: table["citation_url"],
            cols["published"]: table["citation_date"].map(lambda d: "—" if pd.isna(d) else day(d)),
            cols["shown"]: table["use_default"].map({True: yes, False: no}),
            cols["note"]: [
                reference_note(s, p)
                for s, p in zip(table["source"], table["period_label"], strict=True)
            ],
        }
    )


def render_sources_table(table: pd.DataFrame) -> None:
    """All reference rows; rows not used in the charts are greyed out."""
    st.subheader(tr("Where each number comes from", "Dari mana setiap angka berasal"), anchor=False)
    cols = _columns()
    df = _display_table(table, cols)
    muted = ~table["use_default"]
    grey = f"color: {palette.SLATE}; background-color: rgba(201, 191, 174, 0.25)"
    styler = df.style.apply(
        lambda row: [grey if muted.iloc[row.name] else "" for _ in row], axis=1
    ).format({cols["area"]: count})
    st.dataframe(
        styler,
        hide_index=True,
        width="stretch",
        column_config={
            cols["link"]: st.column_config.LinkColumn(
                cols["link"], display_text=tr("Open source", "Buka sumber")
            ),
            cols["note"]: st.column_config.TextColumn(cols["note"], width="large"),
        },
    )
    st.caption(
        tr(
            "Greyed rows are listed for transparency and are not used in the cards or chart.",
            "Baris abu-abu hanya dicantumkan agar terbuka, dan tidak dipakai di kartu atau grafik.",
        )
    )


def render_footer(accessed: pd.Timestamp) -> None:
    """Footnote with definitions and the access date of the figures."""
    d = day(accessed)
    shell.render_footer(
        tr(
            "SiPongi: indicative burned area reported by Indonesia's Ministry of Forestry. "
            "Nusantara Atlas: satellite-mapped burned area using a conservative method (burn "
            "scars under 6.25 ha are not counted). MapBiomas appears in the table for "
            f"comparison only. Figures as published; sources accessed {d}. Burned-area "
            "figures may be revised by their publishers.",
            "SiPongi: perkiraan awal luas lahan terbakar dari Kementerian Kehutanan. Nusantara "
            "Atlas: luas terbakar yang dipetakan dari citra satelit dengan cara hitung "
            "hati-hati (bekas terbakar di bawah 6,25 ha tidak dihitung). MapBiomas hanya ada "
            f"di tabel sebagai pembanding. Angka sesuai publikasi; sumber diakses {d}. "
            "Angka luas terbakar bisa direvisi oleh penerbitnya.",
        )
    )
