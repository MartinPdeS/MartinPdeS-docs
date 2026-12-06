"""Check rendered section navigation, parameter tables, and original object anchors."""
from bs4 import BeautifulSoup
from sphinx.application import Sphinx


def test_compact_reference_html(tmp_path):
    """Render API, narrative, and flat pages together with a custom sidebar."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        "from martinpdes_docs import configure\n"
        "globals().update(configure(project='Demo', package='demo', version='1', include_gallery=False))\n"
        "html_logo = html_favicon = None\n"
        "html_sidebars = {'custom': []}\n"
    )
    (source / "index.rst").write_text("Docs\n====\n\n.. toctree::\n\n   guide\n   api\n   custom\n")
    (source / "guide.rst").write_text("Guide\n=====\n\n.. toctree::\n\n   walkthrough\n")
    (source / "walkthrough.rst").write_text("Walkthrough\n===========\n")
    (source / "custom.rst").write_text("Custom\n======\n")
    (source / "api.rst").write_text(
        "Reference\n=========\n\n.. py:class:: Beam(width, power)\n\n"
        "   :param width: Beam width.\n   :type width: float\n"
        "   :param power: Optical power.\n   :type power: float\n\n.. py:function:: measure()\n"
    )
    output = tmp_path / "html"
    app = Sphinx(source, source, output, tmp_path / "doctrees", "html", freshenv=True)
    app.build()
    api = BeautifulSoup((output / "api.html").read_bytes(), "html.parser")
    assert [cell.text.strip() for cell in api.select("table.api-fields thead th")] == ["Parameter", "Description"]
    assert len(api.select("table.api-fields tbody tr")) == 2
    for target in ("Beam", "measure"):
        assert api.select_one(f'.compact-api-links a[href="#{target}"]')
        assert api.find(id=target)
    assert api.select_one('.bd-docs-nav[aria-label="API reference"] .bd-links__title a')

    homepage = BeautifulSoup((output / "index.html").read_bytes(), "html.parser")
    assert homepage.body["data-mpd-layout"] == "home"
    assert homepage.select_one(".mpd-masthead .mpd-byline").get_text(strip=True) == "Martin Poinsinet de Sivry-Houle"
    assert homepage.select_one(".mpd-projects-link")["href"] == "https://github.com/MartinPdeS?tab=repositories"
    assert api.body["data-mpd-layout"] == "docs"
    assert homepage.select_one('.bd-docs-nav .bd-sidenav a[href="guide.html"]')

    guide = BeautifulSoup((output / "walkthrough.html").read_bytes(), "html.parser")
    assert guide.select_one('.bd-docs-nav .bd-links__title a[href="guide.html"]').get_text(strip=True) == "Guide"
    assert guide.select_one('.bd-docs-nav .bd-sidenav li.current.active a[href="#"]')
    assert not guide.select(".reference-page, .compact-api-links")

    custom = BeautifulSoup((output / "custom.html").read_bytes(), "html.parser")
    assert not custom.select(".bd-sidebar-primary .bd-docs-nav")
