"""Turn plain-text path lists (or a real folder) into fancy ASCII trees.

Public API:

* :func:`ascii_tree` — parse text and render a tree in one call.
* :func:`parse` / :func:`render` — lower-level building blocks.
* :func:`scan_text` — convert a real directory into treeable path text.
* :data:`FANCY_GLYPHS` / :data:`ASCII_GLYPHS` — glyph sets for rendering.
* ``__version__`` — installed distribution version.

The same functionality is available on the command line as ``ascii-tree``
(see :mod:`text_to_ascii_directory.cli`).
"""

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _version

from .core import ASCII_GLYPHS, FANCY_GLYPHS, ascii_tree, parse, render, scan_text

try:
    __version__ = _version("text-to-ascii-directory")
except PackageNotFoundError:  # running from a source checkout
    __version__ = "0.1.0"

__all__ = [
    "ASCII_GLYPHS",
    "FANCY_GLYPHS",
    "__version__",
    "ascii_tree",
    "parse",
    "render",
    "scan_text",
]
