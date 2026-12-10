"""Render section navigation and compact API references in the PyData Sphinx theme."""
from pathlib import Path
from docutils import nodes
from sphinx import addnodes


def configure_templates(app, config):
    """Make the packaged sidebar available after project template overrides."""
    config.templates_path = [*config.templates_path, str(Path(__file__).parent / "templates")]


def is_reference_page(*, document, docname):
    """Identify API indexes, reference guides, and pages defining Python objects."""
    parts = docname.split("/")
    return (
        any(part in {"api", "code", "reference", "api_reference", "generated"} for part in parts)
        or any(description.get("domain") == "py" for description in document.findall(addnodes.desc))
    )


def compact_parameters(*, field):
    """Convert autodoc parameter lists to a table while retaining inline references."""
    name, body = field.children
    if name.astext() != "Parameters" or len(body) != 1 or not isinstance(body[0], nodes.bullet_list):
        return
    rows = []
    for item in body[0]:
        paragraph = item[0]
        if not isinstance(paragraph, nodes.paragraph):
            return
        parts = paragraph.children
        split = next((i for i, part in enumerate(parts) if isinstance(part, nodes.Text) and " – " in part), None)
        if split is None:
            return
        prefix, description = str(parts[split]).split(" – ", 1)
        label = nodes.paragraph("", "", *[part.deepcopy() for part in parts[:split]])
        label += nodes.Text(prefix)
        details = nodes.paragraph("", "", nodes.Text(description), *[part.deepcopy() for part in parts[split + 1:]])
        rows.append((label, [details, *[part.deepcopy() for part in item.children[1:]]]))
    table = nodes.table(classes=["api-fields", "api-parameters"])
    group = nodes.tgroup(cols=2)
    table += group
    for width in (35, 65):
        group += nodes.colspec(colwidth=width)
    head = nodes.thead()
    header_row = nodes.row()
    for title in ("Parameter", "Description"):
        header_row += nodes.entry("", nodes.paragraph("", title))
    head += header_row
    group += head
    table_body = nodes.tbody()
    for label, details in rows:
        row = nodes.row()
        row += nodes.entry("", label)
        row += nodes.entry("", *details)
        table_body += row
    group += table_body
    body[0].replace_self(table)


def style_reference(app, doctree, docname):
    """Apply reference styling only to HTML API pages."""
    if app.builder.format != "html" or not is_reference_page(document=doctree, docname=docname):
        return
    for section in doctree.children:
        if isinstance(section, nodes.section) and "reference-page" not in section["classes"]:
            section["classes"].append("reference-page")
    for field in doctree.findall(nodes.field):
        compact_parameters(field=field)


def homepage_logo(app, pagename, templatename, context, doctree):
    """Show the theme logo on the root page unless its source already embeds it."""
    if pagename != app.config.root_doc or doctree is None:
        return

    logo = context.get("theme_logo", {})
    if not logo.get("image_relative", {}).get("light"):
        return

    # Sphinx records local image candidates relative to the source directory.
    configured = {app.config.html_logo, logo.get("image_light"), logo.get("image_dark")}
    paths = {(Path(app.confdir) / name).resolve() for name in configured if name and "://" not in str(name)}
    for image in doctree.findall(nodes.image):
        for uri in image.get("candidates", {}).values():
            if uri in configured:
                return
            if "://" not in uri and not uri.startswith("data:") and (Path(app.srcdir) / uri).resolve() in paths:
                return

    context["show_homepage_logo"] = True


def documentation_sidebar(app, pagename, templatename, context, doctree):
    """Use shared section navigation and add object links on API pages."""
    sidebars = context.get("sidebars") or []
    if doctree is None or "sidebar-nav-bs.html" not in sidebars:
        return
    reference_page = is_reference_page(document=doctree, docname=pagename)
    if not reference_page and not app.env.toctree_includes.get(app.config.root_doc):
        return
    context["sidebars"] = [
        "documentation-sidebar.html" if sidebar == "sidebar-nav-bs.html" else sidebar
        for sidebar in sidebars
    ]
    context["reference_sidebar"] = reference_page
    if not reference_page:
        return
    links = []
    for signature in doctree.findall(addnodes.desc_signature):
        if signature.parent.get("objtype") not in {"class", "exception", "function"} or not signature.get("ids"):
            continue
        name = next(signature.findall(addnodes.desc_name), None)
        if name is not None:
            links.append((signature["ids"][0], name.astext()))
    if len(links) < 2:
        links = [(section["ids"][0], section[0].astext()) for section in doctree.findall(nodes.section)
                 if isinstance(section.parent, nodes.section) and section.get("ids") and isinstance(section[0], nodes.title)]
    context["reference_links"] = list(dict.fromkeys(links))


def setup(app):
    """Register the reference layout for serial and parallel HTML builders."""
    app.connect("config-inited", configure_templates)
    app.connect("doctree-resolved", style_reference)
    app.connect("html-page-context", homepage_logo, priority=800)
    app.connect("html-page-context", documentation_sidebar, priority=800)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
