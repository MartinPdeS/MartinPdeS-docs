"""Render section navigation and compact API references in the PyData Sphinx theme."""
import json
from pathlib import Path, PurePosixPath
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
    examples = getattr(app.env, "mpd_examples", {})
    if examples:
        for obj in doctree.findall(addnodes.desc):
            if obj.get("domain") != "py":
                continue
            signature = obj[0]
            module = signature.get("module") or ""
            fullname = signature.get("fullname") or ""
            targets = [*signature.get("ids", ()), module.split(".")[0] + "." + fullname]
            matches = next((examples[key] for key in targets if key in examples), ())
            if matches and isinstance(obj[-1], addnodes.desc_content):
                listing = nodes.paragraph(classes=["mpd-used-by"])
                listing += nodes.strong(text="Examples  ")
                for index, (name, title) in enumerate(matches):
                    if index:
                        listing += nodes.Text(" · ")
                    link = app.builder.get_relative_uri(docname, name)
                    listing += nodes.reference("", title, refuri=link, internal=True)
                obj[-1] += listing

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


def gallery_links(app, env):
    """Index generated Sphinx-Gallery object metadata for opted-in HTML sites."""
    gallery = app.config.html_context.get("mpd_gallery", {})
    index = gallery.get("index")
    if not index or app.builder.format != "html":
        env.mpd_examples = {}
        return

    folder = PurePosixPath(index).parent
    links = {}
    for name in sorted(env.found_docs):
        if not PurePosixPath(name).is_relative_to(folder):
            continue
        metadata = Path(app.srcdir) / (name + ".codeobj.json")
        if not metadata.is_file():
            continue
        for objects in json.loads(metadata.read_text(encoding="utf-8")).values():
            for item in objects:
                for module in (item.get("module"), item.get("module_short")):
                    if module and item.get("name"):
                        target = f"{module}.{item['name']}"
                        links.setdefault(target, set()).add(name)

    # Object references and titles can change without editing the API pages.
    snapshot = {key: [(name, env.titles[name].astext()) for name in sorted(names) if name in env.titles] for key, names in links.items()}
    changed = snapshot != getattr(env, "mpd_examples", {})
    env.mpd_examples = snapshot
    pages = {index, app.config.root_doc} & env.found_docs
    if changed:
        pages.update(obj[3] for obj in env.get_domain("py").get_objects())
    return sorted(pages)


def catalog_context(app, pagename, templatename, context, doctree):
    """Provide optional landing and catalog pages with resolved Sphinx links."""
    options = context.get("mpd_gallery", {})
    home = pagename == app.config.root_doc and context.get("mpd_home")
    index = options.get("index")
    if not home and (not index or pagename != index):
        return

    if home:
        for target in home.get("links", {}).values():
            if target not in app.env.found_docs:
                raise ValueError(f"Unknown homepage link {target!r}.")
    context["mpd_landing"] = bool(home)
    context["mpd_catalog"] = pagename == index
    context["sidebars"] = []
    context["secondary_sidebar_items"] = []
    context["show_homepage_logo"] = False
    titles = app.env.titles
    examples = options.get("examples", {})
    if home:
        names = home.get("featured", ())
    else:
        folder = PurePosixPath(index).parent
        names = sorted(
            name for name in titles
            if PurePosixPath(name).is_relative_to(folder)
            and name != index and (Path(app.srcdir) / (name + ".py")).is_file()
        )
        names = list(dict.fromkeys([*examples, *names]))

    cards = []
    groups = {}
    section_order = {doc: position for position, doc in enumerate(app.env.toctree_includes.get(index, ()))}
    for name in names:
        if name not in titles:
            raise ValueError(f"Unknown example document {name!r} in the documentation configuration.")
        doc = PurePosixPath(name)
        metadata = examples.get(name, {})
        section_doc = str(doc.parent / "index")
        section = titles.get(section_doc)
        thumbnail = metadata.get("image")
        if not thumbnail:
            prefix = str(doc.parent / "images" / "thumb" / f"sphx_glr_{doc.name}_thumb.")
            thumbnail = next(("_images/" + target for path, (_, target) in app.env.images.items() if path.startswith(prefix)), None)
        card = {
            "doc": name,
            "title": metadata.get("title", titles[name].astext()),
            "section": metadata.get("section", section.astext() if section is not None else doc.parent.name.replace("_", " ").title()),
            "image": thumbnail,
            "tags": metadata.get("tags", ()),
            "difficulty": metadata.get("difficulty", ""),
        }
        cards.append(card)
        label = card["section"]
        group = groups.setdefault(label, {"title": label, "cards": [], "order": len(section_order)})
        group["cards"].append(card)
        if section_doc in section_order:
            group["order"] = min(group["order"], section_order[section_doc])

    # The index toctree orders sections independently of featured card priority.
    context["mpd_grouped"] = not (home or options.get("search") or options.get("filters"))
    context["mpd_groups"] = sorted(groups.values(), key=lambda group: group["order"])
    context["mpd_cards"] = cards
    context["mpd_sections"] = sorted({card["section"] for card in cards})
    context["mpd_levels"] = sorted({card["difficulty"] for card in cards if card["difficulty"]})


def setup(app):
    """Register the reference layout for serial and parallel HTML builders."""
    app.connect("config-inited", configure_templates)
    app.connect("env-updated", gallery_links)
    app.connect("doctree-resolved", style_reference)
    app.connect("html-page-context", homepage_logo, priority=800)
    app.connect("html-page-context", documentation_sidebar, priority=800)
    app.connect("html-page-context", catalog_context, priority=850)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
