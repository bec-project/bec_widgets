"""Format Python source with ruff, using the repository's formatter settings."""

from __future__ import annotations

import subprocess
import sys

# The settings are passed explicitly and the caller's ruff configuration is ignored (--isolated),
# so generated files come out the same in bec_widgets and in every plugin repository.
RUFF_SETTINGS = [
    "--isolated",
    "--line-length=100",
    "--config",
    "format.skip-magic-trailing-comma=true",
    "--config",
    "lint.isort.split-on-trailing-comma=false",
    "--config",
    'lint.isort.known-first-party=["bec_widgets"]',
]


def _run_ruff(args: list[str], source: str, file_name: str) -> str:
    result = subprocess.run(
        [sys.executable, "-m", "ruff", *args, *RUFF_SETTINGS, "--stdin-filename", file_name, "-"],
        input=source,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ruff {args[0]} failed on {file_name}: {result.stderr.strip()}")
    return result.stdout


def format_python(source: str, file_name: str = "generated.py") -> str:
    """
    Sort the imports of Python source and format it like the rest of bec_widgets.

    Args:
        source(str): The Python source to format.
        file_name(str): The file name ruff reports in its errors and uses to find first-party
            packages.

    Returns:
        str: The formatted source.

    Raises:
        RuntimeError: If ruff is not installed or cannot parse the source.
    """
    sorted_source = _run_ruff(
        ["check", "--select", "I", "--fix", "--exit-zero", "--quiet"], source, file_name
    )
    return _run_ruff(["format", "--quiet"], sorted_source, file_name)
