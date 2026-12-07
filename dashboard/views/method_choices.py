"""Numbers depend on method choices (page 4). Receives computed values only."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from dashboard.models.method import MethodFacts, RegionSplit, Scenario, StaticSummary
from dashboard.views import shell
from dashboard.views.components import charts, palette
from dashboard.views.components.format import compact, count, decimal, pct
from dashboard.views.components.i18n import day, is_id, month, show_chart, tr
from dashboard.views.components.kpi_card import Kpi, kpi_row
from dashboard.views.components.labels import label

SAME_PATTERN_MIN_CORR = 0.9  # weekly correlation above which the pattern counts as unchanged


def _scenario_labels() -> dict[str, str]:
    return {
        "all": tr("All classes", "Semua tingkat"),
        "nominal_high": tr("Nominal + high", "Sedang + tinggi"),
        "high": tr("High only", "Tinggi saja"),
    }


def render_confidence(scenarios: list[Scenario], weekly: pd.DataFrame, corr: float | None) -> None:
    """Totals per confidence scenario and their weekly lines on one axis."""
    names = _scenario_labels()
    st.subheader(tr("Confidence filter", "Tingkat keyakinan satelit"), anchor=False)
    kpi_row(
        [
            Kpi(
                names[s.key],
                count(s.hotspots),
                tr(
                    f"{pct(s.share_of_all)} of all classes.",
                    f"{pct(s.share_of_all)} dari semua tingkat.",
                ),
            )
            for s in scenarios
        ]
    )
    shares = ", ".join(f"{names[s.key].lower()} {pct(s.share_of_all)}" for s in scenarios[1:])
    st.caption(
        tr(
            f"Share of the all-classes total: {shares}. The confidence filter in the sidebar is "
            "ignored here; the other filters apply.",
            f"Porsi dari total semua tingkat: {shares}. Satelit memberi tiap titik panas "
            "tingkat keyakinan rendah, sedang, atau tinggi. Saringan tingkat keyakinan di "
            "samping tidak dipakai di bagian ini; saringan lain tetap berlaku.",
        )
    )
    same = corr is not None and corr >= SAME_PATTERN_MIN_CORR
    if same:
        title = tr(
            "The confidence filter changes the level, not the seasonal pattern",
            "Tingkat keyakinan mengubah jumlah, bukan pola musimnya",
        )
    else:
        title = tr(
            "The confidence filter changes both the level and the seasonal pattern",
            "Tingkat keyakinan mengubah jumlah sekaligus pola musimnya",
        )
    colors = dict(zip(names.values(), (palette.ACCENT, palette.SLATE, palette.OLIVE), strict=True))
    df = weekly.assign(label=weekly["scenario"].map(names)).rename(columns={"n_hotspot": "value"})
    show_chart(
        charts.multi_line(
            df,
            colors=colors,
            title=title,
            y_title=tr("Hotspots per week", "Titik panas per minggu"),
        ),
        width="stretch",
    )
    if corr is not None:
        c = decimal(corr, 2)
        st.caption(
            tr(
                f"Weekly correlation between all classes and each narrower setting: at least "
                f"{c} (1 = identical pattern).",
                f"Kemiripan pola mingguan (korelasi) antara semua tingkat dan pilihan yang lebih "
                f"ketat: minimal {c} (1 = polanya sama persis).",
            )
        )
    st.info(
        tr(
            "Dashboard default: all confidence classes, static heat sources excluded.",
            "Pengaturan awal dasbor: semua tingkat keyakinan dipakai, sumber panas tetap tidak "
            "diikutkan.",
        ),
        icon=":material/rule:",
    )


def render_region(split: RegionSplit) -> None:
    """Share of detections inside Indonesia and where the rest fall."""
    st.subheader(tr("Detections outside Indonesia", "Titik di luar Indonesia"), anchor=False)
    total = count(split.total)
    kpi_row(
        [
            Kpi(
                tr("Inside Indonesia", "Di dalam Indonesia"),
                pct(split.inside_pct),
                tr(f"{count(split.inside)} detections.", f"{count(split.inside)} titik."),
            ),
            Kpi(
                tr("Outside Indonesia", "Di luar Indonesia"),
                count(split.outside_total),
                tr(
                    f"{pct(split.outside_pct)} of {total} detections in the box.",
                    f"{pct(split.outside_pct)} dari {total} titik di kotak unduhan.",
                ),
            ),
        ]
    )
    df = split.outside.assign(
        place=split.outside["country"].map(lambda c: label("country", c)),
        label=split.outside["deteksi"].map(compact),
    )
    share = pct(split.outside_pct)
    show_chart(
        charts.ranked_bar(
            df,
            category="place",
            value="deteksi",
            label="label",
            title=tr(
                f"{share} of detections in the box are outside Indonesia",
                f"{share} titik di kotak unduhan berada di luar Indonesia",
            ),
            value_title=tr("Detections", "Titik"),
            tooltip=[
                alt.Tooltip("place:N", title=tr("Where", "Lokasi")),
                alt.Tooltip("deteksi:Q", title=tr("Detections", "Titik"), format=","),
            ],
        ),
        width="stretch",
    )
    st.caption(
        tr(
            "All detections in the download box after removing one duplicate, before the "
            "period filter. These detections are excluded from every other page; sidebar "
            "filters do not apply here.",
            "Semua titik di kotak unduhan setelah satu data ganda dibuang, sebelum disaring "
            "menurut tanggal. Titik di luar Indonesia tidak dipakai di halaman lain; saringan "
            "di samping tidak berlaku di sini.",
        )
    )


def render_static(summary: StaticSummary) -> None:
    """Detections flagged as static heat sources."""
    st.subheader(tr("Static heat sources", "Sumber panas tetap"), anchor=False)
    kpi_row(
        [
            Kpi(
                tr("Static sources", "Sumber tetap"),
                count(summary.static),
                tr("Volcanoes and industrial sites.", "Gunung api dan lokasi industri."),
            ),
            Kpi(
                tr("Share of total", "Porsi dari total"),
                pct(summary.share),
                tr(f"Of {count(summary.total)}.", f"Dari {count(summary.total)}."),
            ),
        ]
    )
    st.caption(
        tr(
            "Computed with the static toggle ignored; the other filters apply. These "
            "detections are excluded by default because they are not land or forest fires.",
            "Dihitung tanpa melihat tombol sumber panas tetap; saringan lain berlaku. Titik "
            "ini biasanya tidak diikutkan karena bukan kebakaran hutan atau lahan.",
        )
    )


def _num(value: float) -> str:
    """Short number without trailing zeros, in the current language (``5``, ``141,05``)."""
    text = f"{value:g}"
    return text.replace(".", ",") if is_id() else text


def render_method_notes(facts: MethodFacts) -> None:
    """Plain-language method notes built from the cleaning metadata."""
    st.subheader(tr("Method notes", "Catatan cara hitung"), anchor=False)
    data = tr("**Data:** NASA FIRMS VIIRS NOAA-20", "**Data:** NASA FIRMS VIIRS NOAA-20") + (
        f" ({shell.firms_products()})"
    )
    if facts.bbox:
        b = facts.bbox
        lon = f"{_num(b['lon_min'])}°–{_num(b['lon_max'])}°"
        lat_s, lat_n = _num(abs(b["lat_min"])), _num(b["lat_max"])
        data += tr(
            f", area {lon} E, {lat_s}° S–{lat_n}° N",
            f", wilayah {lon} BT, {lat_s}° LS–{lat_n}° LU",
        )
    if facts.period:
        start, end = (pd.Timestamp(d) for d in facts.period)
        span = f"{start.day} {month(start)}–{day(end, short=False)}"
        data += tr(f", {span} local time", f", {span} waktu setempat")
    parts = [data + "."]
    if facts.rows_raw and facts.rows_clean:
        raw, clean = count(facts.rows_raw), count(facts.rows_clean)
        parts.append(
            tr(
                f"**Cleaning:** {raw} downloaded detections, {clean} kept after removing "
                "duplicates, detections outside Indonesia and dates outside the period.",
                f"**Pembersihan:** {raw} titik diunduh, {clean} dipakai setelah data ganda, "
                "titik di luar Indonesia, dan tanggal di luar periode dibuang.",
            )
        )
    km = f"{_num(facts.nearest_province_km)} km" if facts.nearest_province_km is not None else None
    parts.append(
        tr(
            "**Provinces:** assigned from 38 province boundaries; detections in other countries"
            + (f" or more than {km} from the nearest province at sea" if km else "")
            + " are excluded.",
            "**Provinsi:** ditentukan dari batas 38 provinsi; titik di negara lain"
            + (f" atau di laut lebih dari {km} dari provinsi terdekat" if km else "")
            + " tidak dipakai.",
        )
    )
    tz = ""
    if facts.timezones:
        tz = " (" + ", ".join(f"{k} = UTC+{v}" for k, v in facts.timezones.items()) + ")"
    days = ", ".join(
        day(pd.Timestamp(d), year=False, short=False) for d in facts.night_incomplete_dates
    )
    parts.append(
        tr(
            f"**Dates:** local time{tz}, so night-time detections fall on the correct day"
            + (f"; {days} has daytime passes only" if days else "")
            + ".",
            f"**Tanggal:** waktu setempat{tz}, jadi titik yang tertangkap malam hari masuk ke "
            "tanggal yang benar"
            + (f"; pada {days} satelit hanya lewat siang hari" if days else "")
            + ".",
        )
    )
    if facts.static_min_share_pct is not None:
        share = f"{_num(facts.static_min_share_pct)}%"
        parts.append(
            tr(
                "**Static heat sources:** volcanoes and industry, flagged from the FIRMS type "
                f"or from locations detected on at least {share} of days.",
                "**Sumber panas tetap:** gunung api dan industri, dikenali dari jenis titik di "
                f"FIRMS atau dari lokasi yang tertangkap panas pada minimal {share} hari.",
            )
        )
    if facts.frp_cap_mw is not None:
        cap = decimal(facts.frp_cap_mw, 2)
        parts.append(
            tr(
                f"**Average FRP:** uses values capped at {cap} MW (99th percentile of "
                "non-static detections); totals use uncapped values.",
                f"**Rata-rata kekuatan api (FRP):** nilai di atas {cap} MW dipangkas ke "
                f"{cap} MW agar rata-rata tidak tertarik oleh segelintir nilai ekstrem; "
                "jumlah total memakai nilai asli.",
            )
        )
    parts.append(f"**{shell.not_burned_area()}**")
    st.markdown("\n\n".join(parts))


def render_footer() -> None:
    """Source and limitation."""
    shell.render_footer(
        f"{shell.source_note()} "
        + tr(
            "Method values are read from the cleaning metadata.",
            "Angka cara hitung dibaca dari catatan pembersihan data.",
        )
        + f" {shell.not_burned_area()}"
    )
