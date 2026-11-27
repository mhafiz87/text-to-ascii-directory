"""Core parsing and rendering for text-to-ascii-directory.

This module turns plain-text path lists (or real filesystem scans) into tree
diagrams, mirroring the options of the popular in-browser generators:

* fancy box-drawing glyphs vs plain ASCII
* trailing ``/`` on directories
* explicit root line (``.``) or bare root
* full paths instead of bare names
* glob ignore patterns and optional sorting

The public entry points are :func:`parse`, :func:`render`, :func:`ascii_tree`
and :func:`scan_text`.
"""

from __future__ import annotations

import fnmatch
import os
import re
from collections.abc import Iterable
from pathlib import Path

__all__ = ["ascii_tree", "parse", "render", "scan_text"]

#: Box-drawing glyphs used when ``fancy=True`` (the default).
FANCY_GLYPHS = {"tee": "├── ", "elbow": "└── ", "vert": "│   ", "space": "    "}
#: Plain-ASCII fallback glyphs used when ``fancy=False``.
ASCII_GLYPHS = {"tee": "|-- ", "elbow": "`-- ", "vert": "|   ", "space": "    "}

#: Characters that split one line into path components.
DEFAULT_SEPARATORS = "/\\"

# A tree is a mapping of name -> None (file) or name -> dict (directory).
Tree = dict


def parse(
    text: str,
    *,
    separators: str = DEFAULT_SEPARATORS,
    ignore: Iterable[str] = (),
) -> Tree:
    """Parse plain text into a nested tree structure.

    Each non-empty line of ``text`` describes one path whose components are
    split on any character in ``separators``. A line ending with a separator
    (e.g. ``logs/``) marks its final component as a directory even when it has
    no children. A path is skipped entirely if any of its components matches
    one of the ``ignore`` glob patterns.

    Args:
        text: Plain text containing one path per line.
        separators: Characters that split a line into path components.
            Defaults to forward slash and backslash.
        ignore: Glob patterns (as in :mod:`fnmatch`); paths containing a
            matching component are dropped.

    Returns:
        A nested ``dict`` in which every file name maps to ``None`` and every
        directory name maps to its (possibly empty) child mapping. Insertion
        order of the input is preserved. Returns ``{}`` when ``text`` contains
        no usable paths.

    Examples:
        >>> parse("src/app/main.py")
        {'src': {'app': {'main.py': None}}}
        >>> parse("logs/")
        {'logs': {}}
        >>> parse("src/main.py\\nsrc/__pycache__/main.pyc", ignore=["__pycache__"])
        {'src': {'main.py': None}}
    """
    pattern = "[" + re.escape(separators) + "]+"
    patterns = tuple(ignore)
    tree: Tree = {}

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        trailing_dir = line[-1] in separators
        parts = [part for part in re.split(pattern, line) if part]
        if not parts:
            continue

        cursor = tree
        for i, part in enumerate(parts):
            if any(fnmatch.fnmatch(part, p) for p in patterns):
                break
            is_last = i == len(parts) - 1
            if is_last:
                if part not in cursor:
                    cursor[part] = {} if trailing_dir else None
                elif trailing_dir and cursor[part] is None:
                    cursor[part] = {}
            else:
                # A name seen as a file earlier is promoted to a directory
                # as soon as something needs to live inside it.
                if part not in cursor or cursor[part] is None:
                    cursor[part] = {}
                cursor = cursor[part]

    return tree


def render(
    tree: Tree,
    *,
    fancy: bool = True,
    trailing_slash: bool = True,
    root_dot: bool = False,
    full_path: bool = False,
    sort: bool = False,
) -> str:
    """Render a parsed tree as indented tree lines.

    Args:
        tree: A tree structure as returned by :func:`parse`.
        fancy: Use box-drawing glyphs (:data:`FANCY_GLYPHS`); when ``False``
            the plain-ASCII set (:data:`ASCII_GLYPHS`) is used instead.
        trailing_slash: Suffix directory labels with ``/``.
        root_dot: Print an explicit ``.`` root line and hang the whole tree
            below it, instead of printing a single shared root bare.
        full_path: Label every node with its accumulated path from the root
            instead of only its own name.
        sort: Order siblings alphabetically (case-insensitively, directories
            first) instead of preserving input order.

    Returns:
        The rendered tree as a single string of newline-separated lines,
        without a trailing newline. Returns ``""`` for an empty tree.

    Examples:
        >>> print(render(parse("src/app/main.py")))
        src/
        └── app/
            └── main.py
        >>> print(render(parse("src/app.py"), fancy=False, trailing_slash=False))
        src
        `-- app.py
    """
    glyphs = FANCY_GLYPHS if fancy else ASCII_GLYPHS
    slash = "/" if trailing_slash else ""
    lines: list[str] = []

    def label(name: str, is_dir: bool, crumbs: tuple[str, ...]) -> str:
        """Build one node's display text.

        Args:
            name: The node's own name.
            is_dir: Whether the node is a directory.
            crumbs: Names of all ancestors, outermost first; used only when
                ``full_path`` is enabled.

        Returns:
            The label, optionally containing the full path and, for
            directories, an optional trailing slash.
        """
        text = "/".join((*crumbs, name)) if full_path else name
        return text + slash if is_dir else text

    def siblings(children: Tree) -> list[str]:
        """Return child names in the order they should be rendered.

        Args:
            children: Mapping of names to subtrees.

        Returns:
            Input order, or when ``sort`` is enabled the names sorted
            directories-first, case-insensitively.
        """
        names = list(children)  # insertion order by default, like the web tool
        if sort:
            names.sort(key=lambda n: (children[n] is None, n.lower()))
        return names

    def emit(children: Tree, prefix: str, crumbs: tuple[str, ...]) -> None:
        """Append the branch lines of ``children`` to ``lines`` (recursive).

        Args:
            children: Mapping of names to subtrees to render.
            prefix: Indentation string for the current depth.
            crumbs: Ancestor names for ``full_path`` labeling.
        """
        names = siblings(children)
        for i, name in enumerate(names):
            sub = children[name]
            is_dir = isinstance(sub, dict)
            last = i == len(names) - 1
            lines.append(
                f"{prefix}{glyphs['elbow' if last else 'tee']}{label(name, is_dir, crumbs)}"
            )
            if is_dir:
                emit(
                    sub,
                    prefix + (glyphs["space"] if last else glyphs["vert"]),
                    (*crumbs, name),
                )

    if not tree:
        return ""
    if root_dot:
        lines.append("." + slash)
        emit(tree, "", ())
    elif len(tree) == 1:
        # A single common root is printed bare, exactly like `tree` and the
        # asciitools.com generator when the root-dot option is off.
        ((name, sub),) = tree.items()
        lines.append(label(name, isinstance(sub, dict), ()))
        if isinstance(sub, dict):
            emit(sub, "", (name,))
    else:
        # A forest without a common root: every root gets its own bare line.
        for name in siblings(tree):
            sub = tree[name]
            lines.append(label(name, isinstance(sub, dict), ()))
            if isinstance(sub, dict):
                emit(sub, "", (name,))
    return "\n".join(lines)


def ascii_tree(
    text: str,
    *,
    separators: str = DEFAULT_SEPARATORS,
    ignore: Iterable[str] = (),
    **render_options,
) -> str:
    """Parse text and render it as a tree in one call.

    Args:
        text: Plain text containing one path per line (see :func:`parse`).
        separators: Characters that split a line into path components.
        ignore: Glob patterns for components that should be skipped.
        **render_options: Keyword arguments forwarded to :func:`render`:
            ``fancy``, ``trailing_slash``, ``root_dot``, ``full_path`` and
            ``sort``.

    Returns:
        The rendered tree string (see :func:`render`); ``""`` when the input
        contains no usable paths.

    Examples:
        >>> print(ascii_tree("proj/a.py\\nproj/b.py", fancy=False))
        proj/
        |-- a.py
        `-- b.py
    """
    return render(parse(text, separators=separators, ignore=ignore), **render_options)


def scan_text(directory: str | Path) -> str:
    """Walk a real directory and return treeable path text.

    Every entry becomes one line: the entry's path relative to ``directory``
    with forward-slash separators, directories suffixed with ``/`` so that
    even empty directories are preserved. The scanned directory's own name is
    prefixed to every line, making it the tree's root. Symlinked directories
    are listed but not followed; hidden entries are included (filter them via
    ``ignore`` patterns at parse time).

    Args:
        directory: Path to the directory to walk.

    Returns:
        Newline-joined path text suitable for :func:`parse`; ``""`` if the
        directory is empty.

    Raises:
        FileNotFoundError: If ``directory`` does not exist.
        NotADirectoryError: If ``directory`` exists but is not a directory.
        OSError: For other filesystem errors encountered while walking.

    Examples:
        Given a folder ``proj`` containing ``a.txt`` and ``pkg/b.py``::

            >>> scan_text("proj")  # doctest: +SKIP
            'proj/a.txt\\nproj/pkg/\\nproj/pkg/b.py'
    """
    root = Path(directory).resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    root_name = root.name
    lines: list[str] = []

    def walk(folder: str, prefix: str) -> None:
        """Recursively append relative path lines for ``folder``'s entries.

        Args:
            folder: Directory currently being walked (path string, as handed
                by :func:`os.scandir` for nested levels).
            prefix: Relative path (with trailing ``/``) of ``folder`` from
                the scan root, excluding the root name itself.
        """
        with os.scandir(folder) as entries:
            for entry in sorted(entries, key=lambda e: e.name):
                rel = f"{prefix}{entry.name}"
                if entry.is_dir(follow_symlinks=False):
                    lines.append(f"{root_name}/{rel}/")
                    walk(entry.path, f"{rel}/")
                elif entry.is_file():
                    lines.append(f"{root_name}/{rel}")

    walk(str(root), "")
    return "\n".join(lines)
