# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

from importlib.metadata import version as pkg_version

# -- Project information -----------------------------------------------------

project = "MPlib2 (mplib2)"
author = "MPlib2 contributors; original MPlib by Hao Su's Lab, UCSD"
copyright = "2021 Hao Su's Lab, UCSD; 2026 MPlib2 contributors"
release = version = pkg_version("mplib2")

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.duration",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
    "myst_parser",
    "sphinx_copybutton",
    "sphinxext.opengraph",
    "sphinx_sitemap",
]

templates_path = ["_templates"]
exclude_patterns = []

# SAPIEN is optional; mock it so `mplib.sapien_utils` API docs build without it.
autodoc_mock_imports = ["sapien"]

maximum_signature_line_length = 88  # limit maximum method/function signature length
autodoc_preserve_defaults = True
autodoc_default_options = {
    "members": True,
    "member-order": "bysource",
    "inherited-members": True,
    "show-inheritance": True,
    "undoc-members": True,
    "special-members": "__init__",
}

# -- Canonical URL, sitemap & OpenGraph --------------------------------------

html_baseurl = "https://dd114.github.io/MPlib2/"
sitemap_url_scheme = "{link}"
sitemap_excludes = ["search.html", "genindex.html", "py-modindex.html", "_modules/*"]
ogp_site_url = html_baseurl

# -- Options for HTML output -------------------------------------------------

html_theme = "furo"
html_title = "MPlib2 (mplib2) — Python Robot Motion Planning"
html_static_path = []
html_theme_options = {
    "source_repository": "https://github.com/dd114/MPlib2/",
    "source_branch": "main",
    "source_directory": "docs/source/",
}
