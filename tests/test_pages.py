"""Every page renders inside the shared frame; page 1 shows the spec §6 values."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from dashboard.controllers.shell import PAGES
from dashboard.views.components.i18n import LANG_KEY

APP = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"
STATIC_KEY = "filter_static"
INDONESIAN = ("pemerintah", "independen", "label diragukan", "Siang", "Malam", "Non-perbatasan")


def _run(page_id: str, indonesian: bool = False) -> AppTest:
    app = AppTest.from_file(str(APP), default_timeout=60)
    app.session_state[LANG_KEY] = "id" if indonesian else "en"
    app.run()
    if page_id != PAGES[0].id:
        app.switch_page(f"page_scripts/{page_id}.py").run()
    return app


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.id)
def test_page_renders(page) -> None:
    app = _run(page.id)
    assert not app.exception and not app.error
    assert app.title[0].value == page.title[0]


def test_page1_values() -> None:
    app = _run("many_numbers")
    values = [m.value for m in app.metric]
    assert values[:4] == ["107,465 ha", "202,004 ha", "≈103,000 ha", "≥285,914 ha"]
    assert values[4:] == ["+366%", "+69%"]
    table = app.dataframe[0].value
    assert len(table) == 6
    assert (table["Shown in charts"] == "No").sum() == 2
    text = " ".join(str(v) for v in table.to_numpy().ravel())
    assert not any(word in text for word in INDONESIAN)


def test_page2_values() -> None:
    app = _run("when_where")
    values = {m.label: m.value for m in app.metric}
    assert values["Hotspots"] == "629,234"
    assert values["Peak day (2026)"] == "14 Oct"
    app.toggle(key=STATIC_KEY).set_value(True).run()
    values = {m.label: m.value for m in app.metric}
    assert values["Hotspots"] == "648,906"


def test_filters_persist_across_pages() -> None:
    app = _run("when_where")
    app.toggle(key=STATIC_KEY).set_value(True).run()
    app.switch_page("page_scripts/many_numbers.py").run()
    app.switch_page("page_scripts/when_where.py").run()
    assert app.toggle(key=STATIC_KEY).value is True


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.id)
def test_sidebar_topic_and_source_note(page) -> None:
    app = _run(page.id)
    sidebar = " ".join(
        e.value for e in [*app.sidebar.subheader, *app.sidebar.caption, *app.sidebar.markdown]
    )
    assert "Indonesia's 2026 fire season" in sidebar
    assert "Prepared by Dwi Cahaya Dharma" in sidebar
    assert "NASA FIRMS VIIRS NOAA-20" in sidebar
    assert "downloaded and processed 7 Dec 2026" in sidebar
    assert "accessed 7 Dec 2026" in sidebar


def test_page3_values() -> None:
    app = _run("border_provinces")
    values = {m.label: m.value for m in app.metric}
    assert values["Border share"] == "35.3%"
    labels = [w.label for w in app.sidebar.multiselect]
    assert "Provinces" not in labels and "Day / night" not in labels


def test_page4_values() -> None:
    app = _run("method_choices")
    values = {m.label: m.value for m in app.metric}
    assert values["All classes"] == "629,234"
    assert values["Inside Indonesia"] == "95.4%"
    assert values["Outside Indonesia"] == "31,311"
    assert values["Static sources"] == "19,672"
    assert values["Share of total"] == "3.0%"
    notes = " ".join(m.value for m in app.markdown)
    assert "58.38 MW" in notes and "at least 20% of days" in notes and "5 km" in notes


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.id)
def test_page_renders_in_indonesian(page) -> None:
    app = _run(page.id, indonesian=True)
    assert not app.exception and not app.error
    assert app.title[0].value == page.title[1]
    sidebar = " ".join(e.value for e in [*app.sidebar.subheader, *app.sidebar.caption])
    assert "Musim kebakaran hutan dan lahan 2026" in sidebar
    assert "Disusun oleh Dwi Cahaya Dharma" in sidebar
    assert "diakses 7 Des 2026" in sidebar


def test_indonesian_number_formats() -> None:
    values = [m.value for m in _run("many_numbers", indonesian=True).metric]
    assert values[:4] == ["107.465 ha", "202.004 ha", "≈103.000 ha", "≥285.914 ha"]
    values = {m.label: m.value for m in _run("when_where", indonesian=True).metric}
    assert values["Titik panas"] == "629.234"
    assert values["Rata-rata kekuatan api"] == "7,0 MW"
    assert values["Hari puncak (2026)"] == "14 Okt"
    values = {m.label: m.value for m in _run("border_provinces", indonesian=True).metric}
    assert values["Porsi perbatasan"] == "35,3%"


def test_language_switch_persists_across_pages() -> None:
    app = _run("when_where")
    app.button_group(key=LANG_KEY).set_value("id").run()
    app.switch_page("page_scripts/border_provinces.py").run()
    assert app.title[0].value == PAGES[2].title[1]
