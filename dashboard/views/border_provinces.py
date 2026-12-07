"""Seven border provinces versus the rest (page 3). Receives computed values only."""

from __future__ import annotations

import textwrap

import altair as alt
import pandas as pd
import streamlit as st

from dashboard.models.border import BORDER, OTHER, Totals
from dashboard.views import shell
from dashboard.views.components import charts, palette
from dashboard.views.components.format import compact, count, pct
from dashboard.views.components.i18n import show_chart, tr
from dashboard.views.components.kpi_card import Kpi, kpi_row
from dashboard.views.components.labels import label

PANELS_PER_ROW = 4
PANEL_TITLE_CHARS = 14  # longer panel names wrap, so they are not cut off in narrow columns


def _side_labels() -> dict[str, str]:
    return {
        BORDER: tr("Border provinces", "Provinsi perbatasan"),
        OTHER: tr("Other provinces", "Provinsi lain"),
    }


def render_kpis(totals: Totals) -> None:
    """Border share and the two totals behind it."""
    if totals.border + totals.other == 0:
        st.warning(
            tr(
                "No hotspots match the current filters.", "Tidak ada titik panas untuk pilihan ini."
            ),
            icon=":material/search_off:",
        )
        return
    kpi_row(
        [
            Kpi(
                tr("Border share", "Porsi perbatasan"),
                pct(totals.share),
                tr(
                    "Hotspots in border provinces divided by all hotspots.",
                    "Titik panas di provinsi perbatasan dibagi semua titik panas.",
                ),
            ),
            Kpi(
                tr(
                    f"{totals.border_provinces} border provinces",
                    f"{totals.border_provinces} provinsi perbatasan",
                ),
                count(totals.border),
            ),
            Kpi(
                tr(
                    f"{totals.other_provinces} other provinces",
                    f"{totals.other_provinces} provinsi lain",
                ),
                count(totals.other),
            ),
        ]
    )
    st.caption(
        tr(
            "The date, confidence and static-source filters apply; this table has no province "
            "or day/night split. Weeks are whole weeks (Monday–Sunday) that overlap the "
            "selected dates.",
            "Saringan tanggal, tingkat keyakinan, dan sumber panas tetap berlaku; data ini "
            "tidak dipecah per provinsi pilihan atau siang/malam. Yang dipakai adalah minggu "
            "utuh (Senin–Minggu) yang beririsan dengan tanggal pilihan.",
        )
    )


def render_weekly_share(weekly: pd.DataFrame) -> None:
    """100% stacked weekly columns, border provinces at the bottom."""
    border = weekly.loc[weekly["side"] == BORDER, "share"]
    if border.empty:
        title = tr(
            "Share of weekly hotspots in border provinces",
            "Porsi titik panas mingguan di provinsi perbatasan",
        )
    else:
        lo, hi = pct(border.min(), 0), pct(border.max(), 0)
        title = tr(
            f"Border provinces hold {lo} to {hi} of weekly hotspots",
            f"Provinsi perbatasan menyumbang {lo} sampai {hi} titik panas tiap minggu",
        )
    sides = _side_labels()
    colors = {sides[BORDER]: palette.ACCENT, sides[OTHER]: palette.BACKGROUND_DATA}
    df = weekly.assign(label=weekly["side"].map(sides))
    show_chart(
        charts.stacked_share(
            df,
            colors=colors,
            title=title,
            y_title=tr("Share of weekly hotspots", "Porsi titik panas mingguan"),
            value_title=tr("Hotspots", "Titik panas"),
        ),
        width="stretch",
    )


def render_province_totals(provinces: pd.DataFrame) -> None:
    """Totals of the border provinces, sorted."""
    if provinces.empty or provinces["n_hotspot"].sum() == 0:
        return
    top2 = provinces.head(2)
    share = pct(top2["n_hotspot"].sum() / provinces["n_hotspot"].sum() * 100)
    a, b = top2["group"].iloc[0], top2["group"].iloc[1]
    df = provinces.assign(label=provinces["n_hotspot"].map(compact))
    show_chart(
        charts.ranked_bar(
            df,
            category="group",
            value="n_hotspot",
            label="label",
            title=tr(
                f"{a} and {b} hold {share} of border hotspots",
                f"{a} dan {b} menyumbang {share} titik panas di perbatasan",
            ),
            value_title=tr("Hotspots", "Titik panas"),
            tooltip=[
                alt.Tooltip("group:N", title=tr("Province", "Provinsi")),
                alt.Tooltip("n_hotspot:Q", title=tr("Hotspots", "Titik panas"), format=","),
            ],
        ),
        width="stretch",
    )


def _panel_titles(names: list[str]) -> list[list[str]]:
    """Panel headings for one row, wrapped to ``PANEL_TITLE_CHARS``.

    Every heading in the row gets the same number of lines (blank lines pad the short ones),
    so the plots in a row stay aligned.
    """
    lines = [textwrap.wrap(name, PANEL_TITLE_CHARS) or [""] for name in names]
    depth = max(len(item) for item in lines)
    return [item + [""] * (depth - len(item)) for item in lines]


def render_small_multiples(per_province: pd.DataFrame, other_group: str, n_other: int) -> None:
    """One panel per border province plus the other-provinces average, shared y axis."""
    if per_province.empty:
        return
    df = per_province.assign(panel=per_province["group"].map(lambda g: label("group", g))).rename(
        columns={"per_province": "value"}
    )
    totals = df.groupby(["panel", "is_border"], as_index=False)["value"].sum()
    other_total = totals.loc[~totals["is_border"], "value"].sum()
    border_totals = totals.loc[totals["is_border"]].sort_values("value", ascending=False)
    above, n_border = int((border_totals["value"] > other_total).sum()), len(border_totals)
    title = tr(
        f"{above} of {n_border} border provinces have more hotspots than an average other province",
        f"{above} dari {n_border} provinsi perbatasan punya titik panas lebih banyak daripada "
        "rata-rata provinsi lain",
    )
    order = [*border_totals["panel"], label("group", other_group)]
    y_title = tr("Hotspots per province", "Titik panas per provinsi")
    y_max = float(df["value"].max())
    shell.render_chart_title(
        title, tr("Weekly hotspots per province", "Titik panas per provinsi per minggu")
    )
    for start in range(0, len(order), PANELS_PER_ROW):
        row = order[start : start + PANELS_PER_ROW]
        titles = _panel_titles(row)
        columns = st.columns(PANELS_PER_ROW, gap="small")
        for column, panel, panel_title in zip(columns, row, titles, strict=False):
            panel_df = df.loc[df["panel"] == panel]
            with column:
                show_chart(
                    charts.panel_line(
                        panel_df,
                        title=panel_title,
                        y_max=y_max,
                        y_title=y_title,
                        focus=bool(panel_df["is_border"].iloc[0]),
                    ),
                    width="stretch",
                )
    st.caption(
        tr(
            "All panels share one y axis. The last panel (slate) is the average of the other "
            f"{n_other} provinces: their weekly total divided by {n_other}.",
            "Semua panel memakai skala tegak yang sama. Panel terakhir (abu-biru) adalah "
            f"rata-rata {n_other} provinsi lain: jumlah mingguan mereka dibagi {n_other}.",
        )
    )


def render_footer() -> None:
    """Source, definition and limitation."""
    shell.render_footer(
        f"{shell.source_note()} "
        + tr(
            "Border provinces are the seven provinces with a land border (Malaysia, Papua New "
            "Guinea or Timor-Leste).",
            "Provinsi perbatasan adalah tujuh provinsi yang berbatasan darat dengan Malaysia, "
            "Papua Nugini, atau Timor Leste.",
        )
        + f" {shell.not_burned_area()}"
    )
