"""
Split the text of a Python traceback into its exceptions and calls.
"""

from __future__ import annotations

import linecache
import re
import sysconfig
from dataclasses import dataclass, field
from pathlib import Path

TRACEBACK_START = "Traceback (most recent call last):"
CHAIN_MARKERS = {
    "The above exception was the direct cause of the following exception:": "Caused by",
    "During handling of the above exception, another exception occurred:": "While handling",
}
SITE_PACKAGES = ("/site-packages/", "/dist-packages/")
STDLIB = Path(sysconfig.get_paths()["stdlib"]).as_posix() + "/"
WRAPPER_FILE = "bec_widgets/utils/error_popups.py"
WRAPPER_FUNCTIONS = ("wrapper", "safe_getter", "safe_setter")

_CALL = re.compile(r'^  File "(?P<file>.+)", line (?P<line>\d+)(?:, in (?P<function>.+))?$')
_EXCEPTION = re.compile(r"^(?P<type>[^\W\d][\w.<>]*)(?:: ?(?P<message>.*))?$")


@dataclass
class ParsedCall:
    """One call of a traceback: ``File "...", line N, in function``."""

    file: str
    line: int
    function: str
    code: str = ""

    @property
    def is_wrapper(self) -> bool:
        """True for the call that SafeSlot and SafeProperty add to every slot."""
        file = Path(self.file).as_posix()
        return file.endswith(WRAPPER_FILE) and self.function in WRAPPER_FUNCTIONS

    @property
    def is_library(self) -> bool:
        """True for calls outside BEC and user code: Python itself and other packages."""
        file = Path(self.file).as_posix()
        for folder in SITE_PACKAGES:
            if folder in file:
                package = file.rsplit(folder, 1)[1].split("/")[0].removesuffix(".py")
                return not (
                    package.startswith(("bec", "ophyd_devices")) or package.endswith("_bec")
                )
        return file.startswith(("<frozen", STDLIB))

    @property
    def short_file(self) -> str:
        """The path from the top package on, e.g. ``bec_widgets/utils/colors.py``."""
        path = Path(self.file)
        folder = path.parent
        while folder != folder.parent and (folder / "__init__.py").is_file():
            folder = folder.parent
        return path.relative_to(folder).as_posix() if path.is_absolute() else self.file

    def source(self, around: int = 3) -> list[tuple[int, str]]:
        """
        Read the source lines around the call.

        Args:
            around(int): Number of lines before and after the line of the call.

        Returns:
            list[tuple[int, str]]: Line numbers and text without the common indentation. Only the
                line printed in the traceback if the file can't be read.
        """
        numbers = range(max(1, self.line - around), self.line + around + 1)
        lines = [(number, linecache.getline(self.file, number).rstrip()) for number in numbers]
        if not any(text for number, text in lines if number == self.line):
            return [(self.line, self.code)] if self.code else []
        while not lines[-1][1]:
            lines.pop()
        while not lines[0][1]:
            lines.pop(0)
        indent = min(len(text) - len(text.lstrip()) for _, text in lines if text)
        return [(number, text[indent:]) for number, text in lines]


@dataclass
class ParsedException:
    """One exception of a traceback with the calls that led to it."""

    type: str
    message: str = ""
    calls: list[ParsedCall] = field(default_factory=list)
    relation: str = ""
    """How the exception raised after it relates to this one, e.g. ``"Caused by"``."""

    @property
    def name(self) -> str:
        """The class name without its module."""
        return self.type.rsplit(".", 1)[-1]

    @property
    def headline(self) -> str:
        """The first line of the message, with the class name if it says nothing on its own."""
        lines = self.message.strip().split("\n")
        # The message may be the traceback of another process, which says it at the end.
        first = (lines[-1] if lines[0] == TRACEBACK_START else lines[0]).strip()
        if not first:
            return self.name
        return first if " " in first else f"{self.name}: {first}"

    @property
    def origin(self) -> ParsedCall | None:
        """The last call in BEC or user code, or the last call if there is none."""
        own = [call for call in self.calls if not call.is_library]
        return (own or self.calls or [None])[-1]


def parse_traceback(text: str) -> list[ParsedException]:
    """
    Parse the text of a traceback, as made by ``traceback.format_exception``.

    Args:
        text(str): The traceback.

    Returns:
        list[ParsedException]: The exceptions, the one raised last first. Empty if the text is
            not a traceback, or a traceback of an exception group.
    """
    exceptions: list[ParsedException] = []
    calls: list[ParsedCall] | None = None  # None outside of the calls of a traceback
    for line in text.splitlines():
        if line == TRACEBACK_START and (not exceptions or exceptions[-1].relation):
            calls = []
        elif line in CHAIN_MARKERS and exceptions:
            exceptions[-1].relation = CHAIN_MARKERS[line]
        elif calls is None:
            if exceptions and not exceptions[-1].relation:
                exceptions[-1].message += f"\n{line}"
        elif match := _CALL.match(line):
            calls.append(ParsedCall(match["file"], int(match["line"]), match["function"] or ""))
        elif line.startswith("    "):
            # Only the first line of a call: the others mark the position in it.
            if calls and not calls[-1].code:
                calls[-1].code = line.strip()
        elif match := _EXCEPTION.match(line):
            # An error in the wrapper itself, e.g. for missing arguments, has no other call.
            calls = [call for call in calls if not call.is_wrapper] or calls
            exceptions.append(ParsedException(match["type"], match["message"] or "", calls))
            calls = None
    for exception in exceptions:
        exception.message = exception.message.strip()
    return exceptions[::-1]
