"""When and where hotspots peaked (page 2). Receives computed values only."""

from __future__ import annotations

from collections.abc import Callable

import altair as alt
import pandas as pd
import streamlit as st

from dashboard.models.hotspots import Kpis, MapGrid, RankShift, Trend
from dashboard.views import shell
from dashboard.views.components import charts
from dashboard.views.components.format import compact, count, decimal, pct
from dashboard.views.components.i18n import day, is_id, month, show_chart, tr
from dashboard.views.components.kpi_card import Kpi, kpi_row


def metric_labels() -> dict[str, str]:
    """Trend metric options."""
    return {
        "hotspots": tr("Hotspots", "Titik panas"),
        "frp": tr("Total FRP (MW)", "Kekuatan api (MW)"),
    }


def granularity_labels() -> dict[str, str]:
    """Trend granularity options."""
    return {"weekly": tr("Weekly", "Mingguan"), "daily": tr("Daily", "Harian")}


def control_labels() -> tuple[str, str]:
    """Labels of the two trend switches."""
    return tr("Metric", "Ukuran"), tr("Granularity", "Rincian waktu")


def _ordinal(n: int) -> str:
    if is_id():
        return f"ke-{n}"
    suffix = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _phase(ts: pd.Timestamp) -> str:
    """Part of the month: early/mid/late, or awal/pertengahan/akhir."""
    part = 0 if ts.day <= 10 else 1 if ts.day <= 20 else 2
    return tr(("early", "mid", "late")[part], ("awal", "pertengahan", "akhir")[part])


def render_selection_note(province: str | None, on_clear: Callable[[], None]) -> None:
    """Show which province the top-10 selection applies, with a button to clear it."""
    if province is None:
        return
    left, right = st.columns([4, 1], vertical_alignment="center")
    left.info(
        tr(
            f"Showing **{province}** in the cards and trend. Click the bar again or clear to "
            "see all selected provinces.",
            f"Kartu dan grafik tren hanya menampilkan **{province}**. Klik batangnya lagi atau "
            "tekan tombol di samping untuk melihat semua provinsi.",
        ),
        icon=":material/filter_alt:",
    )
    right.button(tr("Clear selection", "Hapus pilihan"), on_click=on_clear, width="stretch")


def render_kpis(kpis: Kpis) -> None:
    """Hotspots, provinces affected, average FRP, peak day."""
    if kpis.hotspots == 0:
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
                tr("Hotspots", "Titik panas"),
                count(kpis.hotspots),
                tr("Satellite detections in the selection.", "Panas yang tertangkap satelit."),
            ),
            Kpi(
                tr("Provinces affected", "Provinsi terdampak"),
                count(kpis.provinces),
                tr(
                    "Provinces with at least one hotspot.",
                    "Provinsi dengan minimal satu titik panas.",
                ),
            ),
            Kpi(
                tr("Average FRP", "Rata-rata kekuatan api"),
                f"{decimal(kpis.avg_frp_mw)} MW",
                tr(
                    "Fire radiative power per detection, capped at the 99th percentile.",
                    "Fire radiative power (FRP): besarnya panas yang dipancarkan api per titik, "
                    "dalam megawatt. Nilai yang sangat ekstrem dipangkas.",
                ),
            ),
            Kpi(
                tr(f"Peak day ({kpis.peak_day.year})", f"Hari puncak ({kpis.peak_day.year})"),
                day(kpis.peak_day, year=False),
                tr(
                    f"{count(kpis.peak_day_hotspots)} hotspots on that day.",
                    f"{count(kpis.peak_day_hotspots)} titik panas pada hari itu.",
                ),
            ),
        ]
    )


def render_trend(trend: Trend, metric: str, granularity: str) -> None:
    """Trend over time with average rule and peak annotation."""
    y_title = metric_labels()[metric]
    unit = "" if metric == "hotspots" else " MW"
    when = tr("week of ", "minggu ") if granularity == "weekly" else ""
    peak_label = (
        tr("Peak", "Puncak") + f": {when}{day(trend.peak_date)} · {count(trend.peak_value)}{unit}"
    )
    peak = pd.DataFrame(
        {"date": [trend.peak_date], "value": [trend.peak_value], "label": [peak_label]}
    )
    phase, mon = _phase(trend.peak_date), month(trend.peak_date)
    if metric == "hotspots":
        title = tr(f"Hotspots peaked in {phase} {mon}", f"Titik panas memuncak pada {phase} {mon}")
    else:
        title = tr(
            f"Total FRP peaked in {phase} {mon}", f"Kekuatan api memuncak pada {phase} {mon}"
        )
    chart = charts.trend_area(
        trend.table,
        average=trend.average,
        peak=peak,
        title=title,
        y_title=y_title,
        value_format=",.0f",
        date_title=tr("Week starting", "Minggu mulai")
        if granularity == "weekly"
        else tr("Day", "Hari"),
    )
    show_chart(chart, width="stretch")
    st.caption(
        tr(
            "1 June 2026 has daytime satellite passes only, so its count is lower than a full "
            "day. Dates use local time (WIB/WITA/WIT).",
            "Pada 1 Juni 2026 satelit hanya lewat siang hari, jadi jumlahnya lebih rendah dari "
            "hari biasa. Tanggal memakai waktu setempat (WIB/WITA/WIT).",
        )
    )


def render_map(provinces_geojson: dict, grid: MapGrid, top: pd.DataFrame) -> None:
    """Province outlines with hotspot circles."""
    if grid.table.empty:
        st.info(
            tr(
                "No hotspots to map for the current filters.",
                "Tidak ada titik panas untuk dipetakan.",
            )
        )
        return
    names = top["province"].head(2).tolist()
    if len(names) == 2:
        title = tr(
            f"Hotspots cluster in {names[0]} and {names[1]}",
            f"Titik panas paling rapat di {names[0]} dan {names[1]}",
        )
    else:
        title = tr("Where hotspots were detected", "Lokasi titik panas")
    show_chart(charts.hotspot_map(provinces_geojson, grid.table, title=title), width="stretch")
    res = f"{grid.resolution:g}".replace(".", "," if is_id() else ".")
    km = count(grid.resolution * 111)
    st.caption(
        tr(
            f"Circles show hotspots per {res}° grid cell (about {km} km). The map covers whole "
            "weeks that overlap the selected dates; the day/night, confidence and static "
            "filters apply.",
            f"Lingkaran menunjukkan jumlah titik panas per kotak {res}° (sekitar {km} km). Peta "
            "memakai minggu utuh yang beririsan dengan tanggal pilihan; saringan siang/malam, "
            "tingkat keyakinan, dan sumber panas tetap ikut berlaku.",
        )
    )


def render_top_provinces(top: pd.DataFrame, total: int, key: str) -> dict:
    """Top 10 provinces bar; returns the chart selection event."""
    if top.empty:
        st.info(
            tr(
                "No provinces to rank for the current filters.",
                "Tidak ada provinsi untuk diurutkan.",
            )
        )
        return {}
    share = pct(top["n_hotspot"].iloc[0] / total * 100 if total else 0)
    name = top["province"].iloc[0]
    df = top.assign(label=top["n_hotspot"].map(compact))
    chart = charts.ranked_bar(
        df,
        category="province",
        value="n_hotspot",
        label="label",
        title=tr(
            f"{name} accounts for {share} of hotspots", f"{name} menyumbang {share} titik panas"
        ),
        value_title=tr("Hotspots", "Titik panas"),
        tooltip=[
            alt.Tooltip("province:N", title=tr("Province", "Provinsi")),
            alt.Tooltip("n_hotspot:Q", title=tr("Hotspots", "Titik panas"), format=","),
        ],
        selectable=True,
    )
    event = show_chart(chart, width="stretch", on_select="rerun", key=key)
    st.caption(
        tr(
            "Click a bar to show that province in the cards and the trend above.",
            "Klik salah satu batang untuk menampilkan provinsi itu di kartu dan grafik tren "
            "di atas.",
        )
    )
    return event


def render_heatmap(matrix: pd.DataFrame) -> None:
    """Province × week heatmap for the provinces with most hotspots."""
    if matrix.empty:
        return
    order = matrix.groupby("province")["n_hotspot"].sum().sort_values(ascending=False).index
    peaks = matrix.loc[matrix.groupby("province")["n_hotspot"].idxmax(), "week_start"]
    by_month = peaks.map(month).value_counts()
    n, k, mon = matrix["province"].nunique(), by_month.iloc[0], by_month.index[0]
    show_chart(
        charts.heatmap(
            matrix,
            row_order=list(order),
            title=tr(
                f"{k} of these {n} provinces peak in {mon}",
                f"{k} dari {n} provinsi ini memuncak pada {mon}",
            ),
            value_title=tr("Hotspots", "Titik panas"),
        ),
        width="stretch",
    )
    st.caption(
        tr(
            f"The {n} provinces with the most hotspots in the current selection.",
            f"{n} provinsi dengan titik panas terbanyak sesuai pilihan saat ini.",
        )
    )


def render_rank_shift(shift: RankShift, caveat_province: str, caveat_ranks: tuple | None) -> None:
    """Slope chart of province ranks between two months."""
    if shift.table.empty:
        return
    labels = {
        m: f"{month(pd.Timestamp(f'{m}-01'), short=True)} {m[:4]}"
        for m in (shift.first_month, shift.last_month)
    }
    df = shift.table.assign(period=shift.table["month"].map(labels))
    df = df.assign(
        label_left=df["rank"].astype(str) + "  " + df["province"],
        label_right=df["rank"].astype(str) + "  " + df["province"],
    )
    wide = shift.table.pivot(index="province", columns="month", values="rank")
    rise = (wide[shift.first_month] - wide[shift.last_month]).dropna()
    mover = rise.idxmax() if not rise.empty and rise.max() > 0 else None
    first, last = labels[shift.first_month][:3], labels[shift.last_month][:3]
    if mover:
        places = int(rise.max())
        title = tr(
            f"{mover} climbs {places} places from {first} to {last}",
            f"{mover} naik {places} peringkat dari {first} ke {last}",
        )
    else:
        title = tr(
            f"Top provinces from {first} to {last}", f"Provinsi teratas dari {first} ke {last}"
        )
    chart = charts.slope(
        df,
        period_order=[labels[shift.first_month], labels[shift.last_month]],
        highlight=mover,
        title=title,
    )
    show_chart(chart, width="stretch")
    note = tr(
        "Ranks among all 38 provinces, static heat sources excluded; sidebar filters do not "
        "apply. December is partial (1–6 Dec) and not shown.",
        "Peringkat di antara 38 provinsi, tanpa sumber panas tetap; saringan di samping tidak "
        "berlaku. Desember belum lengkap (1–6 Des) sehingga tidak ditampilkan.",
    )
    if caveat_ranks:
        a, b = (_ordinal(r) for r in caveat_ranks)
        note = (
            tr(
                f"{caveat_province} rises from {a} to {b}; check the map before attributing this "
                "to land fires, as the province has persistent industrial heat sources. ",
                f"{caveat_province} naik dari peringkat {a} ke {b}. Lihat dulu petanya "
                "sebelum menyimpulkan ini kebakaran lahan, karena di provinsi ini ada sumber "
                "panas industri yang menyala terus. ",
            )
            + note
        )
    st.caption(note)


def render_footer() -> None:
    """Source, data date and limitation."""
    shell.render_footer(
        f"{shell.source_note()} {shell.not_burned_area()} "
        + tr("One fire can be detected many times.", "Satu kebakaran bisa tertangkap berkali-kali.")
    )
