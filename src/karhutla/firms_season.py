"""Unduh titik panas NASA FIRMS per musim, dengan cache CSV per potongan request.

MAP_KEY dibaca dari file ``.env`` di root proyek (lihat ``.env.example``), bukan dari kode
atau notebook, sehingga kunci tidak ikut tersimpan di output notebook maupun repositori.
"""

from __future__ import annotations

import io
import os
import time
from collections.abc import Iterable
from functools import cache
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]  # this file lives in <root>/src/karhutla/
ENV_FILE = PROJECT_ROOT / ".env"
ENV_VAR = "FIRMS_MAP_KEY"

BASE = "https://firms.modaps.eosdis.nasa.gov"
AREA = "95,-11,141.05,6"  # extent Indonesia: lon 95.007..141.019, lat -10.945..5.905
MAX_DAYS = 5  # batas DAY_RANGE dari server ("Expects [1..5]")
CACHE = PROJECT_ROOT / "data" / "raw" / "firms"


@cache
def get_map_key() -> str:
    """Baca FIRMS MAP_KEY dari ``.env`` di root proyek.

    Variabel yang sudah ada di environment tidak ditimpa, sehingga Colab Secrets atau
    ``export FIRMS_MAP_KEY=...`` tetap bisa dipakai sebagai alternatif.

    Returns:
        MAP_KEY tanpa spasi dan tanda kutip di tepinya.

    Raises:
        RuntimeError: Bila kunci tidak ditemukan atau kosong.
    """
    load_dotenv(ENV_FILE, override=False)
    key = os.getenv(ENV_VAR, "").strip().strip("\"'")
    if not key:
        raise RuntimeError(
            f"{ENV_VAR} belum diisi. Salin {PROJECT_ROOT / '.env.example'} menjadi {ENV_FILE} "
            f"lalu isi baris {ENV_VAR}=<MAP_KEY Anda>."
        )
    return key


def _mask(text: str) -> str:
    """Sembunyikan MAP_KEY dari teks yang akan dicetak."""
    return text.replace(get_map_key(), "***")


def firms_get(path: str) -> str:
    """Jalankan GET ke API FIRMS dan kembalikan isi CSV.

    Args:
        path: Path API sesudah ``BASE`` dengan placeholder ``{key}`` untuk MAP_KEY,
            mis. ``/api/area/csv/{key}/VIIRS_NOAA20_NRT/...``.

    Raises:
        RuntimeError: Bila server membalas selain CSV yang valid. Pesan error tidak memuat MAP_KEY.
    """
    url = BASE + path.format(key=get_map_key())
    response = requests.get(url, timeout=120)
    if response.status_code != 200 or response.text.lstrip().lower().startswith(
        ("invalid", "error", "<")
    ):
        raise RuntimeError(_mask(f"HTTP {response.status_code} | {url}\n{response.text[:300]}"))
    return response.text


def availability(sources: Iterable[str]) -> pd.DataFrame:
    """Rentang tanggal tiap produk FIRMS (kolom data_id, min_date, max_date)."""
    av = pd.concat(
        pd.read_csv(io.StringIO(firms_get(f"/api/data_availability/csv/{{key}}/{s}")))
        for s in sources
    )
    av.columns = [c.strip().lower() for c in av.columns]
    print(av.to_string(index=False))
    av[["min_date", "max_date"]] = av[["min_date", "max_date"]].apply(pd.to_datetime)
    return av.set_index("data_id")


def plan_chunks(
    start, end, av: pd.DataFrame, sp: str, nrt: str
) -> list[tuple[str, pd.Timestamp, int]]:
    """Pecah [start, end] per <=5 hari; pakai SP bila tersedia, sisanya NRT."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    sp_end = av.loc[sp, "max_date"] if sp in av.index else start - pd.Timedelta(days=1)
    nrt_start = av.loc[nrt, "min_date"] if nrt in av.index else end + pd.Timedelta(days=1)
    chunks, d = [], start
    while d <= end:
        src = sp if d <= sp_end else nrt
        if src == nrt and d < nrt_start:
            raise ValueError(
                f"{d:%Y-%m-%d} tidak ada di {sp} maupun {nrt}: unduh dari arsip FIRMS."
            )
        limit = sp_end if src == sp else end
        days = int(min(MAX_DAYS, (min(limit, end) - d).days + 1))
        chunks.append((src, d, days))
        d += pd.Timedelta(days=days)
    return chunks


def load_season(
    start, end, sensor: str = "VIIRS_NOAA20", area: str = AREA, pause: float = 1.0
) -> pd.DataFrame:
    """Unduh (atau baca dari cache) seluruh titik panas antara ``start`` dan ``end``."""
    av = availability([f"{sensor}_SP", f"{sensor}_NRT"])
    chunks = plan_chunks(start, end, av, f"{sensor}_SP", f"{sensor}_NRT")
    CACHE.mkdir(parents=True, exist_ok=True)
    parts = []
    for src, d, days in chunks:
        f = CACHE / f"{src}_{d:%Y%m%d}_{days}d.csv"
        if not f.exists():  # cache: request ulang hanya untuk potongan baru
            f.write_text(firms_get(f"/api/area/csv/{{key}}/{src}/{area}/{days}/{d:%Y-%m-%d}"))
            time.sleep(pause)
        part = pd.read_csv(f)
        part["source"] = src
        parts.append(part)
    df = pd.concat(parts, ignore_index=True)
    df["acq_date"] = pd.to_datetime(df["acq_date"])
    df = df.drop_duplicates(subset=["latitude", "longitude", "acq_date", "acq_time", "satellite"])
    print(
        f"{len(chunks)} request | "
        f"{df['acq_date'].min():%Y-%m-%d}..{df['acq_date'].max():%Y-%m-%d} | "
        f"{len(df):,} titik | per sumber: {df['source'].value_counts().to_dict()}"
    )
    return df
