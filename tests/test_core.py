r"""Unit tests for :mod:`text_to_ascii_directory.core`.

Covers path parsing, glyph selection, root handling, filtering, sorting and
the filesystem scan helper. ``SITE_TREE`` pins the exact output of
https://asciitools.com/tree?fancy=true&fullpath=false&rootdot=false&trailingdirslash=true
"""

from text_to_ascii_directory import ascii_tree, parse, render, scan_text

SITE_TEXT = "src/app/page.tsx\nsrc/components/header.tsx\n"

# fancy + trailing slash + no root dot + bare names, i.e. the exact output of
# https://asciitools.com/tree?fancy=true&fullpath=false&rootdot=false&trailingdirslash=true
SITE_TREE = (
    "src/\n"
    "├── app/\n"
    "│   └── page.tsx\n"
    "└── components/\n"
    "    └── header.tsx"
)


def test_site_example_fancy_trailing_slash():
    """Default options must match the asciitools.com reference output byte-for-byte."""
    assert ascii_tree(SITE_TEXT) == SITE_TREE


def test_parse_builds_nested_dict():
    """Parse produces nested dicts with files mapped to None."""
    assert parse(SITE_TEXT) == {
        "src": {
            "app": {"page.tsx": None},
            "components": {"header.tsx": None},
        }
    }


def test_plain_ascii_glyphs():
    """fancy=False swaps box-drawing glyphs for the ``|--`` / ```--`` set."""
    expected = (
        "src/\n"
        "|-- app/\n"
        "|   `-- page.tsx\n"
        "`-- components/\n"
        "    `-- header.tsx"
    )
    assert ascii_tree(SITE_TEXT, fancy=False) == expected


def test_no_trailing_slash():
    """trailing_slash=False removes the ``/`` suffix from directory labels."""
    expected = "src\n├── app\n└── README.md"
    assert ascii_tree("src/app/\nsrc/README.md", trailing_slash=False) == expected


def test_single_root_printed_bare():
    """With one shared root and no root dot, the root has no connector prefix."""
    lines = ascii_tree(SITE_TEXT).splitlines()
    assert lines[0] == "src/"
    assert not any(line.startswith("└── src") or line.startswith("├── src") for line in lines)


def test_root_dot_adds_explicit_root_line():
    """root_dot=True prints './' and shifts the whole tree one level deeper."""
    expected = (
        "./\n"
        "└── src/\n"
        "    ├── app/\n"
        "    │   └── page.tsx\n"
        "    └── components/\n"
        "        └── header.tsx"
    )
    assert ascii_tree(SITE_TEXT, root_dot=True) == expected


def test_forest_without_root_dot_prints_each_root_bare():
    """Multiple top-level roots each get their own unprefixed line."""
    expected = "docs/\n└── readme.md\nsrc/\n└── main.py"
    assert ascii_tree("docs/readme.md\nsrc/main.py\n") == expected


def test_forest_with_root_dot():
    """root_dot=True hangs every top-level root below a single '.' line."""
    expected = (
        "./\n"
        "├── docs/\n"
        "│   └── readme.md\n"
        "└── src/\n"
        "    └── main.py"
    )
    assert ascii_tree("docs/readme.md\nsrc/main.py\n", root_dot=True) == expected


def test_full_path_labels():
    """full_path=True labels each node with its accumulated path."""
    expected = (
        "src/\n"
        "├── src/app/\n"
        "│   └── src/app/page.tsx\n"
        "└── src/components/\n"
        "    └── src/components/header.tsx"
    )
    assert ascii_tree(SITE_TEXT, full_path=True) == expected


def test_input_order_preserved_by_default():
    """Without sort, siblings keep the order they first appeared in."""
    out = ascii_tree("proj/b.txt\nproj/a.txt\n")
    assert out.splitlines()[1:] == ["├── b.txt", "└── a.txt"]


def test_sort_is_directories_first_case_insensitive():
    """sort orders siblings case-insensitively with directories listed first."""
    text = "proj/b.txt\nproj/Zeta.md\nproj/a_dir/deep.txt\nproj/Alpha.md\n"
    expected = (
        "proj/\n"
        "├── a_dir/\n"
        "│   └── deep.txt\n"
        "├── Alpha.md\n"
        "├── b.txt\n"
        "└── Zeta.md"
    )
    assert ascii_tree(text, sort=True) == expected


def test_ignore_exact_component():
    """ignore drops whole paths whose component matches an exact name."""
    text = "src/main.py\nsrc/__pycache__/main.pyc\nsrc/build/out.js\n"
    assert ascii_tree(text, ignore=["__pycache__", "build"]) == "src/\n└── main.py"


def test_ignore_glob_pattern():
    """ignore accepts fnmatch glob patterns such as '*.pyc'."""
    text = "lib/a.pyc\nlib/b.py\n"
    assert ascii_tree(text, ignore=["*.pyc"]) == "lib/\n└── b.py"


def test_empty_dir_from_trailing_slash_marker():
    """A line ending in '/' creates a directory node with no children."""
    assert parse("logs/\n") == {"logs": {}}
    assert render({"logs": {}}) == "logs/"


def test_backslash_separated_paths():
    """Windows-style backslash paths render identically to forward-slash ones."""
    assert ascii_tree("src\\app\\page.tsx\nsrc/components/header.tsx") == SITE_TREE


def test_custom_separators():
    """separators= extends the set of characters that split path components."""
    dotted = ascii_tree("com.example.app.Main", separators="/\\.")
    assert dotted == ascii_tree("com/example/app/Main")


def test_file_promoted_to_directory():
    """A leaf name that later gains children is promoted to a directory."""
    assert parse("a/b\na/b/c.txt\n") == {"a": {"b": {"c.txt": None}}}


def test_empty_input_renders_empty_string():
    """Whitespace-only input parses to an empty tree and renders to ''."""
    assert parse("   \n\n") == {}
    assert render({}) == ""


def test_scan_text_walks_real_directory(tmp_path):
    """scan_text emits root-prefixed relative lines with '/' on directories."""
    (tmp_path / "a.txt").write_text("x")
    pkg = tmp_path / "pkg"
    pkg.mkdir()
    (pkg / "b.py").write_text("y")
    (tmp_path / "empty").mkdir()

    tree = parse(scan_text(tmp_path))
    assert tree == {
        tmp_path.name: {
            "a.txt": None,
            "empty": {},
            "pkg": {"b.py": None},
        }
    }
