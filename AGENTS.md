# AGENTS.md

Python CLI (`ascii-tree`) that renders plain-text path lists or real folders as
ASCII directory trees. `src/` layout, uv-managed, zero runtime dependencies.

## Commands

- `uv sync` — create the dev environment (installs pytest)
- `uv run pytest` — run unit and end-to-end CLI tests
- `uv run pytest --doctest-modules src/` — validate the docstring examples
- `uv tool install . --reinstall` — refresh the globally installed `ascii-tree`
- `git cliff --tag vX.Y.Z -o CHANGELOG.md` — regenerate the changelog at
  release time (recipe: README "Releases"; config: `cliff.toml`)
- `prek run --all-files` — lint/format/hygiene hooks (also auto-run on commit
  via the installed git hook; requires `uv tool install prek` once)

## Docstrings (required)

Every module, class, method, and function carries a Google-style docstring: an
imperative one-line summary ("Parse text into…"), then `Args:`, `Returns:`,
`Raises:`, and `Examples:` sections as applicable. Keep them current with the
code: when you touch a definition, refresh its docstring too. A change is
complete only once every definition in the diff — new and modified — has a
docstring that matches its behavior.

Prefer runnable doctest-style `Examples:`; mark `# doctest: +SKIP` when the
call needs the filesystem or stdin.

## Design docs

- `docs/DESIGN.md` — the design contract and living roadmap; check it before
  adding behavior, and update it in the same change.
- `GLOSSARY.md` — canonical vocabulary; resolve fuzzy terms there as they
  crystallize, and record hard-to-reverse choices as a new `docs/adr/` entry.

## Conventions

- CLI tests invoke the tool via `python -m text_to_ascii_directory`
  (`tests/test_cli.py`); library internals are tested directly
  (`tests/test_core.py`). New flags need a CLI test asserting exit code and
  output.
- `SITE_TREE` in `tests/test_core.py` pins the reference output of
  asciitools.com/tree (fancy + trailing slash, no root dot). Treat a
  red `test_site_example_fancy_trailing_slash` as a signal you changed
  rendering behavior, not the test.
- Fancy glyphs are non-ASCII: any new output path must survive UTF-8, and
  subprocess-based tests pin `PYTHONIOENCODING=utf-8` for that reason.

## Git workflow

- When a task ends having modified or added files in this repo, propose a
  commit message (conventional-commits style, `feat:` / `fix:` / `docs:` /
  `test:` / `chore:`) covering the full diff, as the closing step of your
  reply.
- Commit only after the user explicitly approves that commit.
- Push only after the user explicitly approves that push; approval to commit
  is not approval to push.
