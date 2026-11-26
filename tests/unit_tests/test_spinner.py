from unittest import mock

import pytest
from qtpy.QtGui import QColor
from qtpy.QtWidgets import QApplication

from bec_widgets.utils.colors import apply_theme
from bec_widgets.widgets.utility.spinner.spinner import SpinnerWidget


@pytest.fixture
def spinner_widget(qtbot):
    apply_theme("light")
    spinner = SpinnerWidget()
    qtbot.addWidget(spinner)
    qtbot.waitExposed(spinner)
    yield spinner
    spinner.close()


def test_spinner_widget_paint_event(spinner_widget, qtbot):
    spinner_widget.paintEvent(None)


def test_spinnner_with_float_angle(spinner_widget, qtbot):
    spinner_widget.start()
    spinner_widget.angle = 0.123453453453453
    spinner_widget.paintEvent(None)


def test_idle_ring_uses_the_theme_track_colour(spinner_widget):
    spinner_widget.resize(40, 40)
    theme = QApplication.instance().theme
    with mock.patch.object(theme, "color", return_value=QColor("#123456")) as color:
        image = spinner_widget.grab().toImage()
    color.assert_any_call("TRACK_BG", mock.ANY)
    # The idle ring is drawn in the theme's track colour; its left side runs through x=5
    ring = image.pixelColor(int(5 * image.devicePixelRatio()), image.height() // 2)
    assert ring.name() == "#123456"
