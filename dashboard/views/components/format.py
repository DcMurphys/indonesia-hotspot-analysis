"""Number formats shared by all views, in the current display language.

English: ``629,234`` and ``35.3%``. Indonesian: ``629.234`` and ``35,3%``.
"""

from __future__ import annotations

from dashboard.views.components.i18n import is_id


def _localize(text: str) -> str:
    """Swap separators for Indonesian (``1,234.5`` -> ``1.234,5``)."""
    if not is_id():
        return text
    return text.replace(",", "\0").replace(".", ",").replace("\0", ".")


def count(value: float) -> str:
    """Whole number with a thousands separator: ``629,234`` / ``629.234``."""
    return _localize(f"{value:,.0f}")


def decimal(value: float, digits: int = 1) -> str:
    """Number with fixed decimals: ``7.0`` / ``7,0``."""
    return _localize(f"{value:,.{digits}f}")


def compact(value: float) -> str:
    """Compact count where space is tight: ``629K`` / ``629 rb``."""
    units = ((1e6, "M", " jt"), (1e3, "K", " rb"))
    for limit, en, id_ in units:
        if abs(value) >= limit:
            return _localize(f"{value / limit:,.0f}") + (id_ if is_id() else en)
    return count(value)


def pct(value: float, digits: int = 1) -> str:
    """Percentage given in percent units: ``35.27`` -> ``35.3%`` / ``35,3%``."""
    return _localize(f"{value:,.{digits}f}") + "%"


def signed_pct(value: float) -> str:
    """Signed whole percentage: ``+366%``."""
    return _localize(f"{value:+,.0f}") + "%"


def hectares(value: float) -> str:
    """Area in hectares: ``107,465 ha`` / ``107.465 ha``."""
    return f"{count(value)} ha"
