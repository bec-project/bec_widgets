import pytest
from qtpy.QtCore import QRect

import bec_widgets.widgets.containers.qt_ads as QtAds
from bec_widgets.widgets.containers.dock_area.drop_preview import (
    DockDropPreview,
    drop_label,
    drop_rect,
)

Area = QtAds.DockWidgetArea
TARGET = QRect(100, 50, 600, 300)


@pytest.mark.parametrize(
    "area, container, expected",
    [
        (Area.LeftDockWidgetArea, False, QRect(100, 50, 300, 300)),
        (Area.RightDockWidgetArea, False, QRect(400, 50, 300, 300)),
        (Area.TopDockWidgetArea, False, QRect(100, 50, 600, 150)),
        (Area.BottomDockWidgetArea, False, QRect(100, 200, 600, 150)),
        (Area.CenterDockWidgetArea, False, TARGET),
        (Area.LeftDockWidgetArea, True, QRect(100, 50, 200, 300)),
        (Area.RightDockWidgetArea, True, QRect(500, 50, 200, 300)),
        (Area.TopDockWidgetArea, True, QRect(100, 50, 600, 100)),
        (Area.BottomDockWidgetArea, True, QRect(100, 250, 600, 100)),
        (Area.CenterDockWidgetArea, True, TARGET),
    ],
)
def test_drop_rect_matches_the_ads_split(area, container, expected):
    assert drop_rect(TARGET, area, container) == expected


@pytest.mark.parametrize(
    "area, container",
    [
        (Area.InvalidDockWidgetArea, False),
        (Area.InvalidDockWidgetArea, True),
        (Area.LeftAutoHideArea, False),
    ],
)
def test_drop_rect_is_none_without_a_drop(area, container):
    assert drop_rect(TARGET, area, container) is None
    assert drop_label(area, "Waveform", container) is None


@pytest.mark.parametrize(
    "area, title, container, expected",
    [
        (Area.LeftDockWidgetArea, "Waveform", False, "Left of Waveform"),
        (Area.BottomDockWidgetArea, "Waveform", False, "Bottom of Waveform"),
        (Area.CenterDockWidgetArea, "Waveform", False, "Tab in Waveform"),
        (Area.RightDockWidgetArea, None, False, "Right of dock"),
        (Area.TopDockWidgetArea, None, True, "Top of window"),
        (Area.BottomDockWidgetArea, "ignored", True, "Bottom of window"),
        (Area.CenterDockWidgetArea, "Waveform", True, "Tab in Waveform"),
    ],
)
def test_drop_label(area, title, container, expected):
    assert drop_label(area, title, container) == expected


def test_drop_preview_idles_without_a_drag_and_cleans_up(qtbot):
    host = QtAds.CDockManager(None)
    qtbot.addWidget(host)
    preview = DockDropPreview(host)

    assert not preview._timer.isActive()
    assert preview.current_target() is None

    preview.cleanup()
    assert not preview._timer.isActive()
