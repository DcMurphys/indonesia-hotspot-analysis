"""Row of headline numbers."""

from collections.abc import Sequence
from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Kpi:
    """One headline number, already formatted."""

    label: str
    value: str
    help: str | None = None


def kpi_row(kpis: Sequence[Kpi]) -> None:
    """Bordered metric cards side by side (they stack on narrow screens)."""
    for column, kpi in zip(st.columns(len(kpis)), kpis, strict=True):
        column.metric(kpi.label, kpi.value, help=kpi.help, border=True)


def kpi_grid(kpis: Sequence[Kpi], columns: int = 2) -> None:
    """Bordered metric cards in a grid of ``columns`` per row."""
    for start in range(0, len(kpis), columns):
        row = list(kpis[start : start + columns])
        for column, kpi in zip(st.columns(columns), row, strict=False):
            column.metric(kpi.label, kpi.value, help=kpi.help, border=True)
