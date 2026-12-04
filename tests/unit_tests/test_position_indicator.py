from unittest import mock

import pytest
from qtpy.QtGui import QColor
from qtpy.QtWidgets import QApplication

from bec_widgets.widgets.control.device_control.position_indicator.position_indicator import (
    PositionIndicator,
)


@pytest.fixture
def position_indicator(qtbot):
    """Fixture for PositionIndicator widget"""
    pi = PositionIndicator()
    qtbot.addWidget(pi)
    qtbot.waitExposed(pi)
    return pi


def test_position_indicator_set_range(position_indicator):
    """
    Test set_range method of PositionIndicator
    """
    position_indicator.set_range(0, 20)
    assert position_indicator.minimum == 0
    assert position_indicator.maximum == 20


def test_position_indicator_set_value(position_indicator):
    """
    Test set_value method of PositionIndicator and the correct mapping of the value
    within the paintEvent method
    """
    # pylint: disable=protected-access
    position_indicator.set_value(50)
    assert position_indicator.position == 50

    position_indicator.paintEvent(None)
    assert position_indicator._current_indicator_position == 50

    position_indicator.set_value(100)
    position_indicator.paintEvent(None)
    assert position_indicator._draw_position == position_indicator.width()

    position_indicator.vertical = True
    position_indicator.paintEvent(None)
    assert position_indicator._draw_position == position_indicator.height()


def test_position_indicator_track_uses_the_theme_track_color(position_indicator):
    """The track must stay visible on the tinted panels, so it follows the theme's TRACK_BG."""
    # pylint: disable=protected-access
    theme = QApplication.instance().theme
    with mock.patch.object(theme, "color", return_value=QColor("#123456")) as color:
        brush = position_indicator._get_background_brush()
    color.assert_called_with("TRACK_BG", mock.ANY)
    assert brush.color() == QColor("#123456")

    position_indicator.use_color_palette = False
    position_indicator.background_color = QColor("#abcdef")
    assert position_indicator._get_background_brush().color() == QColor("#abcdef")
