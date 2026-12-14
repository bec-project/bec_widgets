import pytest
from qtpy.QtCore import QPointF, Qt
from qtpy.QtWidgets import QApplication

from bec_widgets.utils.colors import apply_theme
from bec_widgets.widgets.utility.toggle.toggle import ToggleSwitch


@pytest.fixture
def toggle(qtbot):
    widget = ToggleSwitch()
    qtbot.addWidget(widget)
    qtbot.waitExposed(widget)
    yield widget


def test_toggle(toggle):
    toggle.checked = False
    assert toggle.checked is False

    assert toggle.thumb_pos == QPointF(3, 2)

    toggle.checked = True
    assert toggle.checked is True

    assert toggle.thumb_pos == QPointF(22, 2)


def test_toggle_click(qtbot, toggle):
    init_state = toggle.checked

    qtbot.mouseClick(toggle, Qt.LeftButton)
    toggle.paintEvent(None)
    assert toggle.checked is not init_state

    init_state = toggle.checked

    qtbot.mouseClick(toggle, Qt.LeftButton)
    toggle.paintEvent(None)
    assert toggle.checked is not init_state


def test_toggle_disabled_state_blocks_clicks_and_restores_colors(qtbot, toggle):
    toggle.checked = True
    assert toggle._track_color == toggle.active_track_color
    assert toggle._thumb_color == toggle.active_thumb_color

    toggle.setEnabled(False)

    assert toggle._track_color == toggle._disabled_track_color
    assert toggle._thumb_color == toggle._disabled_thumb_color

    qtbot.mouseClick(toggle, Qt.LeftButton)

    assert toggle.checked is True
    assert toggle._track_color == toggle._disabled_track_color
    assert toggle._thumb_color == toggle._disabled_thumb_color

    toggle.setEnabled(True)

    assert toggle.checked is True
    assert toggle._track_color == toggle.active_track_color
    assert toggle._thumb_color == toggle.active_thumb_color


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_toggle_off_track_uses_the_theme_switch_colour(toggle, theme):
    apply_theme(theme)
    toggle.checked = False

    expected = QApplication.instance().theme.color("SWITCH_OFF_BG")
    image = toggle.grab().toImage()
    right_of_thumb = image.pixelColor(int(image.width() * 0.75), image.height() // 2)

    assert right_of_thumb.name() == expected.name()
