import ast
from pathlib import Path

import pytest
import shiboken6
from qtpy.QtWidgets import QWidget

import bec_widgets
from bec_widgets.utils.colors import apply_theme
from bec_widgets.utils.theme_utils import connect_theme_change


class _Recorder(QWidget):
    def __init__(self):
        super().__init__()
        self.themes = []

    def record(self, theme: str):
        self.themes.append(theme)


def test_connect_theme_change_calls_the_slot_until_the_owner_is_gone(qtbot):
    owner = _Recorder()
    connect_theme_change(owner, owner.record)
    apply_theme("dark")
    apply_theme("light")
    assert owner.themes == ["dark", "light"]

    owner.deleteLater()
    qtbot.waitUntil(lambda: not shiboken6.isValid(owner), timeout=1000)
    apply_theme("dark")


def test_buttons_get_icons_that_follow_the_theme():
    """``setIcon(material_icon(...))`` freezes the colour: material_icon returns a pixmap."""
    frozen = []
    for path in Path(bec_widgets.__file__).parent.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call) or getattr(node.func, "attr", "") != "setIcon":
                continue
            for arg in node.args:
                if isinstance(arg, ast.Call) and getattr(arg.func, "id", "") == "material_icon":
                    keywords = {keyword.arg: keyword.value for keyword in arg.keywords}
                    as_pixmap = keywords.get("convert_to_pixmap")
                    if as_pixmap is None or getattr(as_pixmap, "value", None) is not False:
                        frozen.append(f"{path.name}:{arg.lineno}")
    assert not frozen, f"Use theme_icon() for: {frozen}"


def _icon_tokens() -> dict[str, str]:
    """Every token written as ``theme_icon(name, "TOKEN")`` or ``token="TOKEN"``, and where."""
    tokens = {}
    for path in Path(bec_widgets.__file__).parent.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            args = [keyword.value for keyword in node.keywords if keyword.arg == "token"]
            if getattr(node.func, "id", "") == "theme_icon":
                args += node.args[1:2]
            for constant in (child for arg in args for child in ast.walk(arg)):
                if isinstance(constant, ast.Constant) and isinstance(constant.value, str):
                    tokens[constant.value] = f"{path.name}:{node.lineno}"
    return tokens


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_every_icon_token_exists_in_the_theme(qapp, theme):
    tokens = _icon_tokens()
    assert {"ACCENT_SUCCESS", "ACCENT_WARNING", "ACCENT_EMERGENCY"} <= tokens.keys()
    apply_theme(theme)
    unknown = {token: place for token, place in tokens.items() if token not in qapp.theme.colors}
    assert not unknown, f"Not in the {theme} theme: {unknown}"
