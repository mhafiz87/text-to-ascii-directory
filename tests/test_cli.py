r"""End-to-end CLI tests run against ``python -m text_to_ascii_directory``.

Each test spawns the module so argument parsing, stdin/file input, exit codes
and console encoding are exercised exactly as a user would experience them.
"""

import os
import subprocess
import sys

ENVPY = {**os.environ, "PYTHONIOENCODING": "utf-8"}

SITE_TEXT = "src/app/page.tsx\nsrc/components/header.tsx\n"
SITE_TREE = "src/\n├── app/\n│   └── page.tsx\n└── components/\n    └── header.tsx"


def run_cli(*args: str, stdin: str = "") -> subprocess.CompletedProcess:
    """Invoke the CLI as a subprocess.

    Args:
        *args: Command-line arguments passed to the module invocation.
        stdin: Text fed to the process's standard input.

    Returns:
        The completed process with ``stdout``/``stderr`` decoded as UTF-8.
    """
    return subprocess.run(
        [sys.executable, "-m", "text_to_ascii_directory", *args],
        check=False,  # tests assert on non-zero exit codes themselves
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=ENVPY,
    )


def test_stdin_default_output():
    """Piping paths into stdin renders the reference tree with default options."""
    result = run_cli(stdin=SITE_TEXT)
    assert result.returncode == 0
    assert result.stdout == SITE_TREE + "\n"


def test_file_argument(tmp_path):
    """A path-list file argument behaves identically to stdin input."""
    src = tmp_path / "structure.txt"
    src.write_text(SITE_TEXT, encoding="utf-8")
    result = run_cli(str(src))
    assert result.returncode == 0
    assert result.stdout == SITE_TREE + "\n"


def test_no_fancy_flag():
    """--no-fancy switches the rendered glyphs to plain ASCII."""
    result = run_cli("--no-fancy", stdin=SITE_TEXT)
    assert result.returncode == 0
    assert result.stdout.splitlines()[1] == "|-- app/"


def test_ascii_alias_flag():
    """--ascii is an accepted alias for --no-fancy."""
    result = run_cli("--ascii", stdin=SITE_TEXT)
    assert result.returncode == 0
    assert "`-- components/" in result.stdout


def test_no_trailing_slash_flag():
    """--no-trailing-slash strips '/' from directory labels."""
    result = run_cli("--no-trailing-slash", stdin=SITE_TEXT)
    assert result.stdout.splitlines()[0] == "src"


def test_root_dot_flag():
    """--root-dot makes './' the first rendered line."""
    result = run_cli("--root-dot", stdin="src/main.py\n")
    assert result.stdout.splitlines()[0] == "./"


def test_full_path_flag():
    """--full-path labels nodes with their accumulated paths."""
    result = run_cli("--full-path", stdin=SITE_TEXT)
    assert "src/app/page.tsx" in result.stdout


def test_ignore_flag():
    """--ignore removes every path containing a matching component."""
    result = run_cli(
        "--ignore", "__pycache__", stdin=SITE_TEXT + "src/__pycache__/x.pyc\n"
    )
    assert result.returncode == 0
    assert "__pycache__" not in result.stdout


def test_sort_flag():
    """--sort reorders siblings alphabetically."""
    result = run_cli("--sort", stdin="proj/b.txt\nproj/a.txt\n")
    assert result.stdout.splitlines()[1:] == ["├── a.txt", "└── b.txt"]


def test_scan_flag(tmp_path):
    """--scan trees a real directory with its name as root."""
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "main.py").write_text("pass")
    (tmp_path / "readme.md").write_text("hi")
    result = run_cli("--scan", str(tmp_path))
    assert result.returncode == 0
    expected = f"{tmp_path.name}/\n├── pkg/\n│   └── main.py\n└── readme.md\n"
    assert result.stdout == expected


def test_scan_and_files_are_mutually_exclusive(tmp_path):
    """Combining --scan with file arguments is an argument error (exit 2)."""
    result = run_cli("--scan", str(tmp_path), "structure.txt")
    assert result.returncode == 2
    assert "mutually exclusive" in result.stderr


def test_missing_file_fails(tmp_path):
    """An unreadable input file exits with code 2 and a stderr message."""
    result = run_cli(str(tmp_path / "nope.txt"))
    assert result.returncode == 2
    assert "cannot read" in result.stderr


def test_empty_input_fails():
    """Input with no usable paths exits with code 1 and a stderr message."""
    result = run_cli(stdin="\n\n")
    assert result.returncode == 1
    assert "no paths found" in result.stderr


def test_version():
    """--version prints the program name and package version."""
    result = run_cli("--version")
    assert result.returncode == 0
    assert result.stdout.startswith("ascii-tree ")
