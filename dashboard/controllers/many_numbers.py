"""One fire season, many numbers (page 1): reference figures, no sidebar filters."""

from dashboard.controllers import data
from dashboard.controllers.shell import page_header
from dashboard.models import reference
from dashboard.views import many_numbers as view


def render() -> None:
    """Draw page 1 (questions 1–2)."""
    page_header("many_numbers")
    ref = data.reference_figures()
    view.render_kpis(reference.kpi_figures(ref))
    view.render_comparison(reference.chart_table(ref), reference.sipongi_yoy(ref))
    view.render_sources_table(reference.sources_table(ref))
    view.render_footer(reference.accessed_on(ref))
