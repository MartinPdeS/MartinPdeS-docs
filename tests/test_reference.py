"""Check the rendered API sidebar, parameter table, and original object anchors."""
from bs4 import BeautifulSoup
from sphinx.application import Sphinx


def test_compact_reference_html(tmp_path):
    """Render a multi-object reference and a narrative page in the same site."""
    source = tmp_path / "source"
    source.mkdir()
    (source / "conf.py").write_text(
        "from martinpdes_docs import configure\n"
        "globals().update(configure(project='Demo', package='demo', version='1', include_gallery=False))\n"
        "html_logo = html_favicon = None\n"
    )
    (source / "index.rst").write_text("Guide\n=====\n\n.. toctree::\n\n   api\n")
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
    guide = BeautifulSoup((output / "index.html").read_bytes(), "html.parser")
    assert not guide.select(".reference-page, .compact-api-links")
