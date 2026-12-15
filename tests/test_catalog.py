"""Integration tests for the shared HTML components."""

from pathlib import Path
import pytest
from bs4 import BeautifulSoup
from sphinx.application import Sphinx
from martinpdes_docs import configure
from martinpdes_docs.figures import plotly_scraper


def test_profiles_and_gallery_options(tmp_path: Path) -> None:
    """Discover sections only on request and preserve explicit overrides."""
    root = tmp_path / "source"
    section = tmp_path / "examples" / "records"
    section.mkdir(parents=True)
    (section / "GALLERY_HEADER.rst").touch()
    settings = dict(project="Records", package="records", version="1", docs_root=root)
    config = configure(**settings, profile="scientific-gallery", figures=("matplotlib", "plotly"))
    assert config["sphinx_gallery_conf"]["gallery_dirs"] == ["gallery/records"]
    assert config["sphinx_gallery_conf"]["image_scrapers"] == ("matplotlib", "martinpdes_docs.figures.plotly_scraper")
    assert configure(**settings, profile="tutorial-first")["html_theme_options"]["show_prev_next"]
    assert not configure(**settings, profile="api-first")["html_theme_options"]["collapse_navigation"]
    assert "sphinx_gallery_conf" not in configure(**settings, profile="minimal", figures=("plotly",))
    with pytest.raises(ValueError, match="card_width"):
        configure(**settings, gallery={"card_width": "invalid"})


@pytest.mark.parametrize("controls", [False, True])
def test_catalog_build(tmp_path: Path, *, controls: bool) -> None:
    """Render a non-scientific project with a manual entry and a generated example."""
    source = tmp_path / "source"
    output = tmp_path / "html"
    folder = source / "recipes"
    folder.mkdir(parents=True)
    (source / "_static").mkdir()
    (source / "conf.py").write_text(
        "from martinpdes_docs import configure\n"
        "globals().update(configure(project='Records', package='records', version='1', "
        "include_gallery=False, personal_branding=False, "
        "homepage={'description':'Load & query', 'featured':['recipes/read']}, "
        "gallery={'index':'recipes/index', " + ("'search':True, 'filters':True, 'max_columns':3, " if controls else "") + "'examples':{'recipes/export':{'difficulty':'Easy','tags':['csv']}}}))\n"
        "html_logo = html_favicon = None\n"
    )
    (source / "index.rst").write_text("Records\n=======\n\n.. toctree::\n\n   recipes/index\n   api\n")
    (source / "api.rst").write_text("API\n===\n\n.. py:function:: records.load()\n")
    (folder / "index.rst").write_text("Recipes\n=======\n\n.. toctree::\n\n   start/index\n   read\n   export\n")
    (folder / "start").mkdir()
    (folder / "start/index.rst").write_text("First steps\n===========\n\n.. toctree::\n\n   setup\n")
    (folder / "start/setup.rst").write_text("Set up\n======\n")
    (folder / "start/setup.py").touch()
    (folder / "export.rst").write_text("Write CSV\n=========\n")
    (folder / "read.rst").write_text("Read records\n============\n")
    (folder / "read.py").touch()
    (folder / "read.codeobj.json").write_text('{"load": [{"module": "records", "name": "load"}]}')
    app = Sphinx(source, source, output, tmp_path / "doctrees", "html", freshenv=True)
    app.build()
    home = BeautifulSoup((output / "index.html").read_bytes(), "html.parser")
    assert home.select_one(".mpd-intro p").text == "Load & query"
    assert home.select_one(".mpd-card")["href"] == "recipes/read.html"
    listing = BeautifulSoup((output / "recipes/index.html").read_bytes(), "html.parser")
    links = [card["href"] for card in listing.select(".mpd-card")]
    if controls:
        assert links == ["export.html", "read.html", "start/setup.html"]
        assert listing.select_one("select[name=difficulty] option:last-child").text == "Easy"
        assert listing.select_one(".mpd-tools input")
    else:
        assert links == ["start/setup.html", "export.html", "read.html"]
        assert [title.text for title in listing.select(".mpd-topic h2")] == ["First steps", "Recipes"]
        assert not listing.select(".mpd-tools, .mpd-empty, .mpd-caption small")
        assert listing.select_one(".mpd-caption span").text == "Easy"
    style = listing.select_one(".mpd-explorer")["style"]
    assert ("--mpd-row:calc(600px + 2 * var(--mpd-gap))" in style) == controls
    if not controls:
        assert "--mpd-row" not in style
    assert not home.select(".mpd-tools, .mpd-topic")
    api = BeautifulSoup((output / "api.html").read_bytes(), "html.parser")
    assert api.select_one(".mpd-used-by a")["href"] == "recipes/read.html"
    assert (output / "_static/martinpdes_ui.js").is_file()


def test_optional_plotly(tmp_path: Path) -> None:
    """Verify local figure output and deduplication for aliased variables."""
    graph_objects = pytest.importorskip("plotly.graph_objects")
    chart = graph_objects.Figure()
    chart.update_layout(title="Income & costs")
    state = {"target_file": tmp_path / "guide" / "chart.py", "example_globals": {"first": chart, "second": chart}}
    settings = {"src_dir": tmp_path}
    html = plotly_scraper((), state, settings)
    assert html.count("<iframe") == 1
    assert "Income &amp; costs" in html
    assert (tmp_path / "_static/interactive/guide/chart-1.html").is_file()
    assert not plotly_scraper((), state, settings)
