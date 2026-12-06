from importlib.metadata import distribution
from pathlib import Path
import sys

import pytest

from martinpdes_docs import configure


def test_configuration_has_project_overrides():
    config = configure(project="Example", package="example", repository="MartinPdeS/Example")

    assert config["html_theme_options"]["footer_start"] == []
    assert config["html_theme_options"]["footer_center"] == ["copyright"]
    assert config["html_theme_options"]["footer_end"] == []
    assert config["project"] == "Example"
    assert config["package"] == "example"
    assert config["html_logo"] == "_static/logo.svg"
    assert config["html_theme_options"]["use_edit_page_button"] is False
    assert config["html_show_sourcelink"] is False
    assert config["html_static_path"][0] == "_static"
    assert config["html_static_path"][1].endswith("martinpdes_docs/static")
    assert config["templates_path"] == ["_templates"]
    assert config["html_css_files"] == ["default.css", "martinpdes_layout.css", "martinpdes_brand.css"]
    assert config["html_context"]["doc_path"] == "docs/source"
    assert config["html_context"]["default_mode"] == "auto"
    assert config["epub_exclude_files"] == ["search.html"]
    assert config["autodoc_default_options"] == {
        "members": True,
        "exclude-members": "__annotations__",
        "members-order": "bysource",
        "undoc-members": False,
        "show-inheritance": True,
    }
    assert config["sphinx_gallery_conf"]["image_scrapers"] == ("matplotlib",)
    assert config["sphinx_gallery_conf"]["thumbnail_size"] == [600, 600]
    assert config["sphinx_gallery_conf"]["show_signature"] is False
    assert config["sphinx_gallery_conf"]["default_thumb_file"] is None
    assert config["sphinx_gallery_conf"]["reset_modules_order"] == "after"
    assert config["sphinx_gallery_conf"]["within_subsection_order"] == "FileNameSortKey"

    sections = configure(
        project="Example",
        package="example",
        gallery_sections=["tutorials", "validation"],
        gallery_default_thumb="_static/gallery-default.png",
    )
    assert sections["sphinx_gallery_conf"]["examples_dirs"] == [
        "../examples/tutorials",
        "../examples/validation",
    ]
    assert sections["sphinx_gallery_conf"]["gallery_dirs"] == [
        "gallery/tutorials",
        "gallery/validation",
    ]
    assert sections["sphinx_gallery_conf"]["default_thumb_file"] in {
        "_static/gallery-default.png",
        str(Path.cwd() / "docs" / "source" / "_static" / "gallery-default.png"),
    }

    raster = configure(
        project="Example",
        package="example",
        logo="../images/logo.png",
        favicon="_static/favicon.svg",
    )
    assert raster["sphinx_gallery_conf"]["default_thumb_file"].endswith("images/logo.png")
    assert "github_url" not in config["html_theme_options"]
    assert config["html_context"]["github_repo"] == "Example"


def test_personal_branding_defaults_and_overrides():
    """Scope the branding to the author and repository family by default."""
    branded = configure(project="Demo", package="demo", version="1", repository="martinpdes/Demo")
    assert branded["html_context"]["martinpdes_brand"] == {
        "name": "Martin Poinsinet de Sivry-Houle",
        "url": "https://github.com/MartinPdeS?tab=repositories",
    }
    for settings in (
        {"personal_branding": False},
        {"author": "Other Author"},
        {"repository": "AnotherOwner/Demo"},
    ):
        unbranded = configure(project="Demo", package="demo", version="1", **settings)
        assert "martinpdes_brand" not in unbranded["html_context"]
        assert "martinpdes_brand.css" not in unbranded["html_css_files"]
        assert unbranded["html_context"]["default_mode"] == "dark"

    custom = configure(
        project="Demo",
        package="demo",
        version="1",
        author="Other Author",
        personal_branding=True,
        brand_url="https://example.com/projects/",
        html_context={"default_mode": "dark"},
    )
    assert custom["html_context"]["martinpdes_brand"] == {
        "name": "Other Author",
        "url": "https://example.com/projects/",
    }
    assert custom["html_context"]["default_mode"] == "dark"


def test_custom_extensions_and_theme_options_are_preserved():
    config = configure(
        project="Example",
        package="example",
        extensions=["custom.extension"],
        html_theme_options={"announcement": "Hello", "show_prev_next": True, "use_edit_page_button": True},
    )

    assert config["extensions"] == ["custom.extension"]

    defaults = configure(project="Example", package="example")
    assert "numpydoc" in defaults["extensions"]
    assert defaults["html_theme_options"]["show_prev_next"] is False
    assert config["html_theme_options"]["show_prev_next"] is True
    assert config["html_theme_options"]["announcement"] == "Hello"
    assert config["html_theme_options"]["use_edit_page_button"] is True

    additions = configure(
        project="Example",
        package="example",
        extension_additions=["pyvista.ext.plot_directive"],
        html_css_files=["layout.css"],
        logo_text="",
        logo_alt_text="Example logo",
        autodoc_default_options={"members": True},
    )
    assert "pyvista.ext.plot_directive" in additions["extensions"]
    assert additions["html_css_files"][-1] == "layout.css"
    assert additions["html_theme_options"]["logo"] == {
        "text": "",
        "image": "_static/logo.svg",
        "alt_text": "Example logo",
    }

    nested = configure(
        project="Example",
        package="example",
        html_theme_options={"logo": {"text": "Custom"}},
    )
    assert nested["html_theme_options"]["logo"] == {
        "text": "Custom",
        "image": "_static/logo.svg",
    }
    assert additions["autodoc_default_options"]["members"] is True

    no_gallery = configure(
        project="Example",
        package="example",
        include_gallery=False,
    )
    assert "sphinx_gallery.gen_gallery" not in no_gallery["extensions"]
    assert "sphinx_gallery_conf" not in no_gallery


def test_gallery_options_override_shared_defaults():
    config = configure(
        project="Example",
        package="example",
        gallery_options={"image_scrapers": ("matplotlib", "pyvista"), "show_signature": True},
    )

    assert config["sphinx_gallery_conf"]["image_scrapers"] == ("matplotlib", "pyvista")
    assert config["sphinx_gallery_conf"]["show_signature"] is True


def test_gallery_thumbnail_paths_are_resolved_from_docs_source(tmp_path, monkeypatch):
    asset = tmp_path / "docs" / "source" / "_static" / "gallery-default.png"
    asset.parent.mkdir(parents=True)
    asset.write_bytes(b"png")
    monkeypatch.chdir(tmp_path)

    config = configure(
        project="Example",
        package="example",
        gallery_default_thumb="_static/gallery-default.png",
    )

    assert config["sphinx_gallery_conf"]["default_thumb_file"] == str(asset)


def test_docs_root_resolves_gallery_assets(tmp_path):
    asset = tmp_path / "gallery-default.png"
    asset.write_bytes(b"png")

    config = configure(
        project="Example",
        package="example",
        docs_root=tmp_path,
        gallery_default_thumb="gallery-default.png",
    )

    assert config["sphinx_gallery_conf"]["default_thumb_file"] == str(asset)


def test_repository_identifier_is_validated():
    with pytest.raises(ValueError, match="owner/name"):
        configure(project="Example", package="example", repository="github.com/owner/name")


def test_minimal_profile_disables_gallery():
    config = configure(project="Example", package="example", profile="minimal")

    assert "sphinx_gallery.gen_gallery" not in config["extensions"]
    assert "sphinx_gallery_conf" not in config


def test_missing_distribution_warns_when_preferred():
    with pytest.warns(RuntimeWarning, match="not installed"):
        configure(project="Example", package="missing_example", prefer_installed_package=True)


def test_missing_distribution_version_warns():
    with pytest.warns(RuntimeWarning, match="using 'latest'"):
        config = configure(project="Example", package="missing_example")

    assert config["version"] == "latest"


def test_version_can_be_resolved_from_the_environment(monkeypatch):
    monkeypatch.setenv("tag", "v2.3.4")

    config = configure(
        project="Example",
        package="example",
        repository="MartinPdeS/Example",
    )

    assert config["html_theme_options"]["switcher"]["version_match"] == "v2.3.4"


def test_auto_version_reads_package_file_without_importing_package(tmp_path, monkeypatch):
    package = tmp_path / "example_auto_version"
    package.mkdir()
    (package / "__init__.py").write_text("raise RuntimeError('package must not be imported')\n")
    (package / "_version.py").write_text('__version__ = version = "1.2.3"\n')
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setenv("tag", "v9.9.9")

    config = configure(
        project="Example", package="example_auto_version",
        repository="MartinPdeS/Example", version="auto",
    )

    assert config["version"] == config["release"] == "1.2.3"
    assert config["html_theme_options"]["switcher"]["version_match"] == "1.2.3"
    assert "example_auto_version" not in sys.modules


def test_auto_version_rejects_missing_or_invalid_version_file(tmp_path, monkeypatch):
    package = tmp_path / "example_invalid_version"
    package.mkdir()
    (package / "__init__.py").write_text("")
    monkeypatch.syspath_prepend(str(tmp_path))

    with pytest.raises(ValueError, match="Cannot find _version.py"):
        configure(project="Example", package="example_invalid_version", version="auto")
    (package / "_version.py").write_text("__version__ = None\n")
    with pytest.raises(ValueError, match="non-empty __version__"):
        configure(project="Example", package="example_invalid_version", version="auto")


def test_installed_package_can_be_preferred(monkeypatch):
    installed_site = str(distribution("MartinPdeS-docs").locate_file(""))
    monkeypatch.setattr(sys, "path", ["checkout", installed_site, "other"])

    configure(
        project="Example",
        package="MartinPdeS-docs",
        prefer_installed_package=True,
    )

    assert sys.path[0] == installed_site
    assert sys.path.count(installed_site) == 1
