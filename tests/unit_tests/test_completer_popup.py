import pytest
from qtpy.QtWidgets import QComboBox, QCompleter

from bec_widgets.utils import completer_popup
from bec_widgets.utils.colors import apply_theme


@pytest.mark.parametrize("theme", ["dark", "light"])
def test_popup_fill_follows_the_theme(qtbot, qapp, monkeypatch, theme):
    """On macOS the list window is translucent, so the fill needs the theme's colour and radius."""
    monkeypatch.setattr(completer_popup.sys, "platform", "darwin")
    completer = QCompleter(["samx", "samy"])
    completer_popup.style_completer_popup(completer)
    qtbot.addWidget(completer.popup())
    apply_theme(theme)
    monkeypatch.setitem(qapp.theme._radii, "POPUP_RADIUS", 11)
    qapp.theme.theme_changed.emit(theme)
    style = completer.popup().viewport().styleSheet()
    assert qapp.theme.color("CARD_BG").name() in style
    assert "border-radius: 11px" in style


def test_popup_opens_below_the_whole_combo_box(qtbot):
    """In an editable combo box the list clears the box's frame and is as wide as the box."""
    combo = QComboBox()
    combo.setEditable(True)
    combo.addItems(["samx", "samy", "samz"])
    completer = QCompleter(combo.model(), combo)
    completer_popup.style_completer_popup(completer)
    combo.setCompleter(completer)
    qtbot.addWidget(combo)
    combo.resize(280, 32)
    combo.show()
    qtbot.waitExposed(combo)

    completer.setCompletionPrefix("sam")
    completer.complete()
    popup = completer.popup()
    qtbot.waitUntil(popup.isVisible)

    bottom_left = combo.mapToGlobal(combo.rect().bottomLeft())
    assert popup.geometry().top() == bottom_left.y() + 1 + completer_popup.POPUP_GAP
    assert popup.geometry().left() == bottom_left.x()
    assert popup.width() == combo.width()
    popup.hide()
