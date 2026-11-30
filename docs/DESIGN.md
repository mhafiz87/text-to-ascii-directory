# Software Design Document — ascii-tree

Status: as-built for v0.1.0, maintained as a living spec (sections marked
_Planned_ are specified but not implemented).
Vocabulary lives in [GLOSSARY.md](../GLOSSARY.md); decisions in
[docs/adr/](adr/).

## 1. Purpose

`ascii-tree` renders plain-text **Path lines** (or a scanned folder) into an
ASCII directory tree. Its reason for being is drop-in parity with the
asciitools.com file-tree generator: every toggle on the site maps to a flag,
and the rendered bytes match the site's **Reference output**
(ADR-0003). A secondary goal is a small, embeddable library API over the same
engine.

## 2. Support contract

- Windows-first; must run unchanged on Linux and macOS.
- Python ≥ 3.11; zero runtime dependencies (ADR-0001). `pytest` is dev-only.
- Distributed via `uv tool install` / pip from PyPI as
  `text-to-ascii-directory` (publish automation ready; first upload pending,
  §9a).

## 3. Domain model

The engine's data model is a plain nested `dict` — each name maps to `None`
(file) or to its child mapping (directory). No `Node` type exists on purpose
(ADR-0002). Invariants:

1. **Insertion order = input order.** First appearance of an **Entry** fixes
   its position; `sort` is the only reordering.
2. **Promotion.** A name recorded as a file becomes a directory the moment a
   **Path line** needs to nest something inside it.
3. **Ignore is whole-path.** If any component matches an **Ignore pattern**,
   the entire **Path line** is dropped — siblings of the dropped subtree are
   unaffected.
4. **Trailing separator marks a directory** even with zero children.
5. **Scan mode** prefixes every emitted line with the scanned folder's name,
   making it the tree's top; symlinks are listed but never followed; hidden
   entries are included (filter via patterns).

## 4. Architecture

```text
FILE args ──┐
stdin ──────┼─ path text ───────────────┐
            │                           ▼
--scan DIR ─┴→ scan_text ── path text → parse ──→ tree ──→ render ──→ stdout
```

| Module        | Responsibility                                                | Depends on  |
| ------------- | ------------------------------------------------------------- | ----------- |
| `core.py`     | `parse`, `render`, `ascii_tree`, `scan_text`, glyph sets      | stdlib only |
| `cli.py`      | flag surface, input acquisition, error contract, UTF-8 stdout | `core`      |
| `__main__.py` | `python -m` entry                                             | `cli`       |
| `__init__.py` | public library API (`__all__`) + version                      | `core`      |

Rules: data flows one direction (text → tree → string); `core` never reads
`sys.argv`, `sys.stdin`, or environment; `cli` contains no rendering logic;
`render` is pure over the tree and its option arguments. Fancy output requires
a UTF-8-capable stream; `cli` reconfigures stdout as the only encoding owner.

## 5. Public contracts (breaking changes ⇒ major version bump)

The public surface is: **CLI flags, exit codes, rendered output, stderr
prefix**. The library exports in `text_to_ascii_directory.__all__` are
best-effort stable (minor bump + changelog note).

### 5.1 Flags

Flag _names_ are contractual; per-flag user docs are owned by README.md.
Naming convention (binding for all future flags): kebab-case long flags; every
boolean toggle is a `--x / --no-x` pair (argparse `BooleanOptionalAction`);
bare on-switches are reserved for non-toggle aliases with documented
equivalence (`--ascii` ≡ `--no-fancy`).

### 5.2 Rendered output

Byte-exact against the **Reference output** (`SITE_TREE`). Any deviation the
reference generator would not produce is breaking — see ADR-0003.

### 5.3 Errors

| Exit | Meaning                                                  |
| ---- | -------------------------------------------------------- |
| `0`  | success                                                  |
| `1`  | input parsed to an empty tree                            |
| `2`  | unreadable input, bad `--scan` target, or argument error |

Every CLI error goes to stderr with the pinned prefix `ascii-tree: error:`;
the message body after the prefix is not contractual. Tests assert exit code
and prefix only.

## 6. Rendering rules (normative)

- Single shared root: printed as **Root line**, no connectors; children at
  depth 1.
- **Forest** without root-dot: each top **Entry** gets its own Root line,
  subtrees independent.
- Root-dot mode: synthetic `.` (plus slash per mode) is the Root line and all
  tops hang below it.
- Sibling order default is insertion order; `sort` = directories first, then
  case-insensitive alphabetical.

## 7. Quality gate (definition of done)

All local plus CI (`.github/workflows/ci.yml`: test items on Python 3.11, 3.12
and 3.14, Ubuntu + Windows; packaging check per §8):

1. `uv run pytest` green.
2. `uv run pytest --doctest-modules src/` green (docstrings carry runnable
   examples; filesystem/stdin examples marked `# doctest: +SKIP`).
3. Every module, class, method and function touched has a current Google-style
   docstring (AGENTS.md rule, binding).
4. Every new flag has a CLI test asserting exit code and output.
5. `test_site_example_fancy_trailing_slash` green; if red, the rendering
   changed — restore parity or amend ADR-0003 and treat as breaking.

## 8. Packaging

`src/` layout, hatchling backend, console script `ascii-tree`, PEP 714 dev
deps. The wheel is publishable as-is: metadata (description, keywords,
readme, license, URLs, classifiers) is PyPI-shaped, so publication is a
publish step, not a redesign (§9a). `.github/workflows/publish.yml` runs
that step on `v*` tags.

## 9. Roadmap (living spec)

### a) PyPI publication — repo-side done, awaiting first upload

Publish under the free name `text-to-ascii-directory` (console script
stays `ascii-tree`). All repo-side acceptance criteria are met; what
remains is account-side: PyPI account with 2FA, a `pypi` GitHub
environment, a pending Trusted Publisher on PyPI, then pushing the
`v0.1.0` tag. Acceptance criteria:

1. ✅ Metadata carries `Homepage`/`Repository`/`Issues`/`Changelog` URLs,
   Python version classifiers and `Development Status` (`pyproject.toml`).
2. ✅ `uv build` produces sdist + wheel that install and expose
   `ascii-tree` (CI `package` job, re-checked by the publish workflow).
3. ✅ Release procedure documented in README ("Releases"):
   `uv version --bump` → `git cliff --tag` → commit → tag → push;
   `publish.yml` publishes via Trusted Publishing and opens the GitHub
   Release (supersedes the earlier `uv publish` sketch).
4. ✅ `CHANGELOG.md` generated by git-cliff (`cliff.toml`); its groups map
   to §5's bump rules (`feat` → minor, `fix` → patch, BREAKING → major,
   matching `git cliff --bump`).
5. Python floor is 3.11 (3.10 is past EOL); `requires-python`, classifiers,
   CI matrix and docs all agree.

### b) `--max-depth N` — Planned

Render only **Entries** at depth ≤ N (depth of the Root line = 0, its
children = 1).
Acceptance criteria:

1. `N < 1` → argparse error, exit 2.
2. Nothing deeper than N renders.
3. Wherever children were cut, one collapsed indicator label `…` renders in
   place of the first cut child (connector glyphs per the active **Glyph set**).
4. Works in both glyph sets and with `--sort`; exit code 0 behavior unchanged.
5. CLI test per §7.4 pins a worked example.

## 10. Non-goals

Deliberately out, to keep the surface small — reopening any requires an ADR:

- Colored output.
- Config files / persisted defaults.
- Reading selections from IDEs/editors.
- Additional tree styles (round-line, emoji, Unicode-heavy glyph sets).

## 11. Decision record

- ADR-0001 Zero runtime dependencies
- ADR-0002 Plain nested-dict tree model
- ADR-0003 Output pinned to the upstream reference generator
