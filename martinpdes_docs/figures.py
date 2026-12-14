"""Optional Sphinx-Gallery adapters for interactive figures."""

from __future__ import annotations
from html import escape
import os
from pathlib import Path
from typing import Any


def plotly_scraper(block: tuple, block_vars: dict[str, Any], gallery_conf: dict[str, Any]) -> str:
    """Embed newly created Plotly figures once per example using local assets.

    Parameters
    ----------
    block : tuple
        Current Sphinx-Gallery example block.
    block_vars : dict
        Execution state shared by blocks of one example.
    gallery_conf : dict
        Resolved gallery configuration with a source directory.

    Returns
    -------
    str
        HTML-only reStructuredText for each new figure.
    """
    from plotly.basedatatypes import BaseFigure

    root = Path(gallery_conf["src_dir"]).resolve()
    script = Path(block_vars["target_file"]).resolve()
    output = root / "_static" / "interactive" / script.parent.relative_to(root)
    rendered = block_vars.setdefault("_mpd_figures", [])
    markup = []
    for figure in block_vars["example_globals"].values():
        if not isinstance(figure, BaseFigure) or any(figure is previous for previous in rendered):
            continue
        rendered.append(figure)
        output.mkdir(parents=True, exist_ok=True)
        path = output / f"{script.stem}-{len(rendered)}.html"
        figure.write_html(file=str(path), include_plotlyjs="directory", config={"responsive": True})
        relative = Path(os.path.relpath(path, script.parent)).as_posix()
        title = escape(figure.layout.title.text or "Interactive figure")
        markup.append(
            f'\n.. raw:: html\n\n   <iframe src="{escape(relative)}" title="{title}" '
            'width="100%" height="540" loading="lazy" allowfullscreen style="border:0"></iframe>\n\n'
        )
    return "".join(markup)
