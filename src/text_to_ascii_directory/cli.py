"""Command-line interface for text-to-ascii-directory.

Exposes the ``ascii-tree`` console script (and ``python -m
text_to_ascii_directory``). Reads plain-text path lists from files or stdin —
or walks a real directory with ``--scan`` — and renders the resulting tree to
stdout using the :mod:`text_to_ascii_directory.core` engine.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .core import DEFAULT_SEPARATORS, ascii_tree, scan_text


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for the ``ascii-tree`` command.

    Returns:
        A fully configured :class:`argparse.ArgumentParser` covering the
        rendering toggles (``--fancy``/``--ascii``, ``--full-path``,
        ``--trailing-slash``, ``--root-dot``), filtering (``--ignore``),
        ordering (``--sort``), ``--sep``, ``--scan``, ``--version`` and
        optional input ``FILE`` arguments.
    """
    parser = argparse.ArgumentParser(
        prog="ascii-tree",
        description=(
            "Render plain-text path lists as an ASCII directory tree.\n"
            "Each non-empty input line is one path (e.g. 'src/app/page.tsx');\n"
            "pass --scan DIR to tree a real directory instead."
        ),
        epilog=(
            "Examples:\n"
            "  ascii-tree structure.txt\n"
            "  echo src/app/page.tsx | ascii-tree\n"
            "  ascii-tree --scan my_project --ignore __pycache__ --sort\n"
            "  ascii-tree paths.txt --ascii --no-trailing-slash"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "paths",
        nargs="*",
        metavar="FILE",
        help="text files with one path per line (default: read stdin)",
    )
    parser.add_argument(
        "--scan",
        metavar="DIR",
        help="ignore input text; walk a real directory instead",
    )
    parser.add_argument(
        "--fancy",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="use box-drawing glyphs like '├──' (default)",
    )
    parser.add_argument(
        "--ascii",
        action="store_false",
        dest="fancy",
        help="plain ASCII glyphs ('|--', '`--'); alias for --no-fancy",
    )
    parser.add_argument(
        "--full-path",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="label nodes with their full path instead of just the name",
    )
    parser.add_argument(
        "--trailing-slash",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="suffix directories with '/' (default: on)",
    )
    parser.add_argument(
        "--root-dot",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="print an explicit '.' root line (default: off, root printed bare)",
    )
    parser.add_argument(
        "--sort",
        action="store_true",
        help="sort siblings alphabetically, directories first (default: input order)",
    )
    parser.add_argument(
        "--ignore",
        action="append",
        metavar="PATTERN",
        default=[],
        help="glob pattern; skip any path with a matching component (repeatable)",
    )
    parser.add_argument(
        "--sep",
        default=DEFAULT_SEPARATORS,
        metavar="CHARS",
        help="characters that split a line into path components (default: '/\\')",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Entry point for the ``ascii-tree`` command.

    Collects path text from ``FILE`` arguments, stdin, or a directory scan
    (``--scan``, mutually exclusive with file arguments), parses it into a
    tree and renders it to stdout with the requested toggles.

    Args:
        argv: Argument vector without the program name; defaults to
            ``sys.argv[1:]`` when ``None``.

    Returns:
        Process exit code: ``0`` on success, ``1`` when the input parsed to
        an empty tree, ``2`` for unreadable input, an invalid ``--scan``
        target, or argument errors (``--scan`` combined with files).

    Examples:
        Reading a path from stdin and rendering the tree::

            $ echo src/app/main.py | ascii-tree
            src/
            └── app/
                └── main.py
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.scan and args.paths:
        parser.error("--scan and input files are mutually exclusive")

    # Fancy glyphs are non-ASCII; make sure the console accepts UTF-8.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):  # pragma: no cover - exotic streams
        pass

    if args.scan:
        try:
            text = scan_text(args.scan)
        except OSError as exc:
            print(f"ascii-tree: error: cannot scan {args.scan}: {exc}", file=sys.stderr)
            return 2
    elif args.paths:
        chunks = []
        for name in args.paths:
            try:
                chunks.append(Path(name).read_text(encoding="utf-8"))
            except OSError as exc:
                print(f"ascii-tree: error: cannot read {name}: {exc}", file=sys.stderr)
                return 2
        text = "\n".join(chunks)
    else:
        text = sys.stdin.read()

    output = ascii_tree(
        text,
        separators=args.sep,
        ignore=args.ignore,
        fancy=args.fancy,
        full_path=args.full_path,
        trailing_slash=args.trailing_slash,
        root_dot=args.root_dot,
        sort=args.sort,
    )
    if not output:
        print("ascii-tree: error: no paths found in input", file=sys.stderr)
        return 1

    print(output)
    return 0
