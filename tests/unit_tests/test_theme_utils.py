from unittest import mock

import shiboken6
from qtpy.QtCore import QSize
from qtpy.QtGui import QColor, QIcon
from qtpy.QtWidgets import QApplication, QWidget

from bec_widgets.utils.colors import apply_theme
from bec_widgets.utils.theme_utils import (
    connect_theme_change,
    crisp_icon,
    crisp_pixmap,
    css,
    theme_colors,
)


def test_crisp_icons_render_at_the_device_pixel_ratio(qtbot):
    host = QWidget()
    qtbot.addWidget(host)
    with mock.patch.object(host, "devicePixelRatioF", return_value=2.0):
        pixmap = crisp_pixmap("delete", 18, QColor("red"), widget=host)
        icon = crisp_icon("delete", 18, QColor("red"), widget=host)
    assert pixmap.size() == QSize(36, 36)
    assert pixmap.devicePixelRatio() == 2.0
    assert QSize(36, 36) in icon.availableSizes(QIcon.Mode.Normal)
    normal = icon.pixmap(QSize(18, 18), 2.0, QIcon.Mode.Normal).toImage()
    disabled = icon.pixmap(QSize(18, 18), 2.0, QIcon.Mode.Disabled).toImage()
    assert normal.size() == QSize(36, 36)
    assert normal != disabled


def test_crisp_pixmap_applies_the_ratio_once_on_hidpi_applications(qtbot):
    """The icon keeps its logical size when the application itself runs at ratio 2."""
    host = QWidget()
    qtbot.addWidget(host)
    app = QApplication.instance()
    with (
        mock.patch.object(host, "devicePixelRatioF", return_value=2.0),
        mock.patch.object(app, "devicePixelRatio", return_value=2.0),
    ):
        pixmap = crisp_pixmap("check_circle", 16, QColor("green"), filled=True, widget=host)
    assert pixmap.size() == QSize(32, 32)
    assert pixmap.deviceIndependentSize().toSize() == QSize(16, 16)


def test_theme_colors_and_css(qtbot):
    colors = theme_colors()
    for key in ("fg", "muted", "bg", "card", "border", "primary", "on_primary", "ok", "bad"):
        assert isinstance(colors[key], QColor)
    assert colors["muted"].alphaF() < 1
    assert css(QColor(10, 20, 30)) == "rgba(10, 20, 30, 255)"
    assert css(QColor(10, 20, 30), 0.5) == "rgba(10, 20, 30, 128)"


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
