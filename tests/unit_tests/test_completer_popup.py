import pytest
from qtpy.QtWidgets import QCompleter

from bec_widgets.utils import completer_popup
from bec_widgets.utils.colors import apply_theme


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_popup_fill_follows_the_theme(qtbot, qapp, monkeypatch, theme):
    """On macOS the list window is translucent, so the fill needs the theme's colour and radius."""
    monkeypatch.setattr(completer_popup.sys, "platform", "darwin")
    completer = QCompleter(["samx", "samy"])
    qtbot.addWidget(completer.popup())
    completer_popup.style_completer_popup(completer)
    apply_theme(theme)
    monkeypatch.setitem(qapp.theme._radii, "POPUP_RADIUS", 11)
    qapp.theme.theme_changed.emit(theme)
    style = completer.popup().viewport().styleSheet()
    assert qapp.theme.color("CARD_BG").name() in style
    assert "border-radius: 11px" in style
