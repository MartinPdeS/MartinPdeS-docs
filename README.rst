MartinPdeS-docs
===============

|mps-pypi| |mps-downloads| |mps-pypi-release|

Shared Sphinx defaults for the MartinPdeS scientific Python repositories.

|mps-python|

Installation
------------

Requires Python ``>=3.10``.

.. code-block:: bash

   python -m pip install MartinPdeS-docs

Configuration
-------------

The package intentionally uses a flat layout. A project keeps its own documentation content and assets, while this package supplies common Sphinx extensions, theme defaults, responsive layout settings, and gallery behavior. It also provides the shared author metadata, autodoc defaults, document defaults, theme navigation, repository links, version switcher, and output metadata used across the package family.

In a project's ``docs/source/conf.py``:

.. code:: python

   from martinpdes_docs import configure

   globals().update(
       configure(
           project="PackLab",
           package="PackLab",
           repository="MartinPdeS/PackLab",
           logo="_static/logo.png",
           favicon="_static/favicon.png",
       )
   )

Project-specific values can be assigned below this call to override any shared default.

By default, the theme hides the Search shortcut hint and the page's edit and source links. Gallery pages omit the Sphinx-Gallery signature and hide the download note and the Python and ZIP download buttons. Examples still show their code, figures, and Jupyter notebook download.

Set ``version="auto"`` to read ``__version__`` from the importable package's ``_version.py`` without importing its ``__init__.py``. This sets both Sphinx's ``version`` and ``release`` fields and the version switcher, and takes precedence over the ``tag`` environment variable. The package must be importable and its ``_version.py`` must provide a non-empty version string. With ``prefer_installed_package=True``, discovery follows the same package search order used for documentation imports. Omitting ``version`` retains the existing environment and distribution-metadata fallback.

Pass ``docs_root`` when assets or gallery data live outside the current working directory. The optional ``profile`` argument accepts ``"default"``, ``"scientific-gallery"``, or ``"minimal"``; the minimal profile disables Sphinx-Gallery while retaining the shared theme and autodoc defaults.

Theme options and autodoc options are merged recursively, so a project can override one nested value without replacing shared defaults. Repository values must use the ``owner/name`` GitHub form.

For a multi-section Sphinx-Gallery, pass the section names instead of repeating the directory mappings:

.. code:: python

   globals().update(
       configure(
           project="FlowCyPy",
           package="FlowCyPy",
           repository="MartinPdeS/FlowCyPy",
           gallery_sections=["tutorials", "studies", "validation"],
           gallery_default_thumb="_static/gallery-default.png",
       )
   )

Use ``gallery_options`` for project-specific Sphinx-Gallery settings such as an additional image scraper or an example error policy.

For packages with compiled extensions, set ``prefer_installed_package=True`` so documentation builds import the installed wheel instead of the source checkout.

The shared configuration also owns the common dark-mode context, CSS files, autodoc defaults, and navigation metadata. Add only project-specific values in ``conf.py``, for example:

.. code:: python

   globals().update(
       configure(
           project="SuPyMode",
           package="SuPyMode",
           repository="MartinPdeS/SuPyMode",
           extension_additions=["pyvista.ext.plot_directive"],
           html_css_files=["layout.css"],
           autodoc_default_options={"members": True},
           logo_text="",
       )
   )

Use ``include_gallery=False`` for documentation sites without executable examples. The default theme, context, CSS, and extension set then remain centralized in this package.

Personal branding
~~~~~~~~~~~~~~~~~

Documentation for the MartinPdeS project family uses a shared masthead with Martin's name and a link to his public projects. The layout pairs warm neutrals and terracotta accents with a reading column, responsive navigation, and a separate dark palette. The operating system sets the initial theme, and readers can override it with the theme switcher.

Pass ``brand_url="https://example.com/projects/"`` to change the masthead link, or ``personal_branding=False`` to use the standard shared layout. Branding is off by default for other repository owners or authors. Project logos and theme overrides still come from the project's ``conf.py``. The HTML homepage displays the configured logo above its content, centered at up to 520 pixels wide. Set ``html_theme_options={"logo": {"image_dark": "..."}}`` for a dark-mode variant. A homepage that already embeds its logo keeps its authored layout.

Left navigation
~~~~~~~~~~~~~~~

The left sidebar uses a tinted surface and highlights the active page and its ancestors. It links back to the current section and shows the documentation outline when the section has no child pages. On smaller screens the sidebar opens from the navigation menu. Projects can replace it with Sphinx's ``html_sidebars`` setting.

Compact API reference
~~~~~~~~~~~~~~~~~~~~~

The default configuration styles Python API definitions and reference pages with compact signatures, parameter tables, and a left navigation sidebar. On pages with multiple documented objects, the sidebar links directly to the classes and functions. Handwritten API guides use their section headings. Existing document URLs and object anchors continue to work. A project can supply its own sidebar through Sphinx's ``html_sidebars`` setting.

Contributing
------------

For development setup, tests, and pull requests, see the `contributing guide <CONTRIBUTING.md>`__.

License
-------

Read the `MartinPdeS-docs license <LICENSE>`__.

.. |mps-python| image:: https://img.shields.io/pypi/pyversions/martinpdes-docs.svg?style=flat&labelColor=282D35&logoColor=white&label=Python&logo=python&color=505E70
   :height: 22px
   :alt: Supported Python versions
   :target: https://pypi.org/project/martinpdes-docs/

.. |mps-pypi| image:: https://img.shields.io/pypi/v/martinpdes-docs.svg?style=flat&labelColor=282D35&logoColor=white&label=PyPI&logo=pypi&color=23679C
   :width: 110px
   :height: 22px
   :alt: PyPI version
   :target: https://pypi.org/project/martinpdes-docs/

.. |mps-downloads| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpepy.tech%2Fbadge%2Fmartinpdes-docs&query=%28%2F%2F%2A%5Blocal-name%28%29%3D%27text%27%5D%29%5Blast%28%29%5D%2Ftext%28%29&style=flat&labelColor=282D35&logoColor=white&label=Total+downloads&logo=simpleanalytics&color=23679C
   :width: 165px
   :height: 22px
   :alt: Total PyPI downloads
   :target: https://pepy.tech/projects/martinpdes-docs

.. |mps-pypi-release| image:: https://img.shields.io/badge/dynamic/xml?url=https%3A%2F%2Fpypi.org%2Frss%2Fproject%2Fmartinpdes-docs%2Freleases.xml&query=substring%28%2Frss%2Fchannel%2Fitem%5B1%5D%2FpubDate%2C+6%2C+11%29&style=flat&labelColor=282D35&logoColor=white&label=Released&logo=pypi&color=23679C
   :width: 167px
   :height: 22px
   :alt: Latest PyPI release date
   :target: https://pypi.org/project/martinpdes-docs/#history
