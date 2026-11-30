# text-to-ascii-directory

Render plain-text path lists as an ASCII directory tree — a CLI equivalent of
the [asciitools.com file-tree generator](https://asciitools.com/tree), with the
same toggles (fancy, full path, root dot, trailing slash), plus a real-folder
scan mode.

```text
$ ascii-tree structure.txt
src/
├── app/
│   └── page.tsx
└── components/
    └── header.tsx
```

## Install

The tool is published on PyPI as `text-to-ascii-directory`. With
[uv](https://docs.astral.sh/uv/):

```sh
uv tool install text-to-ascii-directory
```

or with any package manager:

```sh
pipx install text-to-ascii-directory
pip install text-to-ascii-directory
```

This puts the `ascii-tree` command in uv's tool bin directory (`~/.local/bin`
on Unix, `%USERPROFILE%\.local\bin` on Windows). Make sure it is on your PATH —
`uv tool` prints a hint if it isn't.

From a clone (latest unreleased code):

```sh
uv tool install .                  # install the working copy
uv run ascii-tree paths.txt        # inside a clone, no install needed
python -m text_to_ascii_directory  # from a clone, with any Python ≥ 3.11
```

## Usage

Input is plain text with **one path per line**; a line ending with `/` marks an
empty directory. With no file arguments, stdin is read.

```sh
ascii-tree structure.txt
echo src/app/page.tsx | ascii-tree
ascii-tree --scan my_project            # tree a real folder from disk
ascii-tree --scan . --ignore .git --ignore __pycache__
```

Every path line becomes a node; common roots are merged, and a single shared
root is printed bare:

```text
docs/readme.md
src/main.py
src/lib/util.js
```

```text
docs/
└── readme.md
src/
├── lib/
│   └── util.js
└── main.py
```

### Options

| Flag                  | Default   | Effect                                                                 |
| --------------------- | --------- | ---------------------------------------------------------------------- |
| `--fancy` / `--ascii` | `--fancy` | Box-drawing glyphs (`├── └── │`) vs plain ASCII (`\|--`-style)         |
| `--full-path`         | off       | Label nodes with their accumulated path instead of bare names          |
| `--trailing-slash`    | on        | Suffix directories with `/` (disable: `--no-trailing-slash`)           |
| `--root-dot`          | off       | Print an explicit `.` root line instead of a bare root                 |
| `--sort`              | off       | Sort siblings alphabetically, directories first (default: input order) |
| `--ignore PATTERN`    | none      | Glob skipped if **any** path component matches (repeatable)            |
| `--sep CHARS`         | `/\`      | Characters that split a line into path components (e.g. `--sep .`)     |
| `--scan DIR`          | —         | Walk a real directory instead of reading text                          |

All the site's flags map one-to-one: `fancy=true` is the default,
`fullpath=false` ↔ `--full-path`, `rootdot=false` ↔ `--root-dot`,
`trailingdirslash=true` ↔ `--no-trailing-slash`.

### Exit codes

| Code | Meaning                                  |
| ---- | ---------------------------------------- |
| `0`  | success                                  |
| `1`  | input parsed but contained no paths      |
| `2`  | unreadable input file / invalid `--scan` |

## Python library

```python
from text_to_ascii_directory import ascii_tree

print(
    ascii_tree(
        "proj/a_dir/deep.txt\nproj/b.txt\n",
        sort=True,  # also: fancy, trailing_slash, root_dot, full_path,
        # ignore=[...], separators="..."
    )
)
# proj/
# ├── a_dir/
# │   └── deep.txt
# └── b.txt
```

Lower-level building blocks: `parse(text, *, separators, ignore) -> dict` and
`render(tree, *, fancy, trailing_slash, root_dot, full_path, sort) -> str`.

## Development

```sh
uv sync          # create the dev environment (installs pytest)
uv run pytest    # run the unit tests
```

### Releases

Releases are cut with [git-cliff](https://git-cliff.org) — dev tooling only;
the package itself stays dependency-free. `CHANGELOG.md` is generated from
conventional commits (`cliff.toml`), never edited by hand:

```sh
uv tool install git-cliff                 # one-time setup
uv version --bump minor                   # bump pyproject.toml (scheme: docs/DESIGN.md §5)
git cliff --tag vX.Y.Z -o CHANGELOG.md    # regenerate the changelog
git add -A && git commit -m "chore: release vX.Y.Z"
git tag -a vX.Y.Z -m "vX.Y.Z"
git push && git push origin vX.Y.Z
```

Pushing a `v*` tag triggers `.github/workflows/publish.yml`: it builds the
sdist + wheel, verifies them with `twine check`, publishes to PyPI via Trusted
Publishing (OIDC — no stored credentials), and opens the matching GitHub
Release with git-cliff notes.

### Project layout

```text
text-to-ascii-directory/
├── pyproject.toml
├── README.md
├── LICENSE
├── src/
│   └── text_to_ascii_directory/
│       ├── __init__.py
│       ├── __main__.py     # python -m text_to_ascii_directory
│       ├── cli.py          # argparse CLI (ascii-tree)
│       └── core.py         # parse / render / scan_text
└── tests/
    ├── test_core.py
    └── test_cli.py
```

## License

MIT — see [LICENSE](LICENSE).
