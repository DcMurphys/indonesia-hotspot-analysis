"""Display labels for stored category values, in English or plain Indonesian (spec §2.1).

Apply at display time only; the source files are never rewritten. ``label(field, value)``
returns the label in the current language; unknown values (e.g. province names) pass through.
"""

from __future__ import annotations

from typing import Final

import pandas as pd

from dashboard.views.components.i18n import lang

_LABELS: Final[dict[str, dict[str, dict[str, str]]]] = {
    "daynight": {
        "en": {"Siang": "Day", "Malam": "Night"},
        "id": {"Siang": "Siang", "Malam": "Malam"},
    },
    "group": {
        "en": {"Non-perbatasan": "Other provinces (average)"},
        "id": {"Non-perbatasan": "Provinsi lain (rata-rata)"},
    },
    "region_class": {
        "en": {"Indonesia": "Indonesia", "Negara lain": "Other countries",
               "Laut/tidak terpetakan": "Sea or unmapped"},
        "id": {"Indonesia": "Indonesia", "Negara lain": "Negara lain",
               "Laut/tidak terpetakan": "Laut atau di luar peta"},
    },
    "country": {
        "en": {"-": "Sea or unmapped"},
        "id": {"-": "Laut atau di luar peta", "Papua New Guinea": "Papua Nugini",
               "Timor-Leste": "Timor Leste", "Philippines": "Filipina",
               "Singapore": "Singapura"},
    },
    "period_label": {
        "en": {"Jan-Jun 2026": "Jan–Jun 2026", "Jan-Jul 2026": "Jan–Jul 2026",
               "Jan-Jun 2026 (label diragukan)": "Jan–Jun 2026 (disputed label)"},
        "id": {"Jan-Jun 2026": "Jan–Jun 2026", "Jan-Jul 2026": "Jan–Jul 2026",
               "Jan-Jun 2026 (label diragukan)": "Jan–Jun 2026 (label diragukan)"},
    },
    "source_type": {
        "en": {"pemerintah": "Government", "independen": "Independent"},
        "id": {"pemerintah": "Pemerintah", "independen": "Independen"},
    },
    "qualifier": {
        "en": {"=": "exact", "≈": "approx.", "≥": "at least"},
        "id": {"=": "pasti", "≈": "sekitar", "≥": "minimal"},
    },
    "conf_class": {
        "en": {"low": "Low", "nominal": "Nominal", "high": "High"},
        "id": {"low": "Rendah", "nominal": "Sedang", "high": "Tinggi"},
    },
}  # fmt: skip

#: Notes for the six reference rows, keyed by (source, stored period_label).
_REFERENCE_NOTES: Final[dict[str, dict[tuple[str, str], str]]] = {
    "en": {
        ("SiPongi", "Jan-Jun 2026"): (
            "Indicative burned area reported by the Ministry of Forestry. "
            "YoY from Kompas TV (24 Aug 2026), citing SiPongi."
        ),
        ("SiPongi", "Jan-Jul 2026"): (
            "Presented by the Minister of Forestry to Commission IV of the House. "
            "No newer official national figure has been released since end-July."
        ),
        ("SiPongi", "Jan-Jun 2026 (label diragukan)"): (
            'Labelled "January–June" by some media, but almost equal to the official '
            "January–July figure. Not used in charts."
        ),
        ("Nusantara Atlas", "Jan-Jun 2026"): (
            'Source states "approximately 103,000 hectares". Conservative method; '
            "burn scars under 6.25 ha are not counted."
        ),
        ("Nusantara Atlas", "Jan-Jul 2026"): (
            'Reported by Asia News Network as "at least 285,914 hectares".'
        ),
        ("MapBiomas Fire (Auriga Nusantara)", "Jan-Jun 2026"): (
            "Third source, shown for comparison only. Not used in charts."
        ),
    },
    "id": {
        ("SiPongi", "Jan-Jun 2026"): (
            "Perkiraan awal luas lahan terbakar dari Kementerian Kehutanan. Angka kenaikan "
            "dibanding tahun lalu dari Kompas TV (24 Agu 2026) yang mengutip SiPongi."
        ),
        ("SiPongi", "Jan-Jul 2026"): (
            "Disampaikan Menteri Kehutanan di depan Komisi IV DPR. Belum ada angka resmi "
            "nasional yang lebih baru sejak akhir Juli."
        ),
        ("SiPongi", "Jan-Jun 2026 (label diragukan)"): (
            'Disebut "Januari–Juni" oleh sebagian media, padahal nilainya hampir sama dengan '
            "angka resmi Januari–Juli. Tidak dipakai di grafik."
        ),
        ("Nusantara Atlas", "Jan-Jun 2026"): (
            'Sumber menyebut "sekitar 103.000 hektare". Cara hitungnya hati-hati: bekas '
            "terbakar di bawah 6,25 ha tidak dihitung."
        ),
        ("Nusantara Atlas", "Jan-Jul 2026"): (
            'Diberitakan Asia News Network sebagai "minimal 285.914 hektare".'
        ),
        ("MapBiomas Fire (Auriga Nusantara)", "Jan-Jun 2026"): (
            "Sumber ketiga, hanya untuk pembanding. Tidak dipakai di grafik."
        ),
    },
}


def label(field: str, value: str) -> str:
    """Display label of one stored value in the current language."""
    return _LABELS.get(field, {}).get(lang(), {}).get(value, value)


def labeller(field: str):
    """``format_func`` for widgets and ``Series.map``: ``labeller("conf_class")("low")``."""
    return lambda value: label(field, value)


def reference_note(source: str, period_label: str) -> str:
    """Plain note for one reference row in the current language."""
    return _REFERENCE_NOTES[lang()].get((source, period_label), "")


def localize_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Copy with every known stored category column translated."""
    out = df.copy()
    for col in _LABELS:
        if col in out.columns:
            out[col] = out[col].map(labeller(col))
    return out
