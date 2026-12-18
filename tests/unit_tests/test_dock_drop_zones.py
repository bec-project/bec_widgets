import pytest
from qtpy.QtCore import QEvent, QPoint, QPointF, QRect, Qt
from qtpy.QtGui import QCursor, QMouseEvent
from qtpy.QtWidgets import QApplication, QLabel, QMainWindow, QWidget

import bec_widgets.applications  # noqa: F401  # the ADS config flags bec-app runs with
import bec_widgets.widgets.containers.qt_ads as QtAds
from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.utils.colors import apply_theme
from bec_widgets.widgets.containers.dock_area.basic_dock_area import DockAreaWidget
from bec_widgets.widgets.containers.dock_area.drop_zones import (
    DockDropZones,
    area_zone,
    edge_zone,
    pick_zone,
)

Area = QtAds.DockWidgetArea
LEFT, RIGHT = Area.LeftDockWidgetArea, Area.RightDockWidgetArea
TOP, BOTTOM = Area.TopDockWidgetArea, Area.BottomDockWidgetArea
CENTER = Area.CenterDockWidgetArea
ALL = (LEFT, RIGHT, TOP, BOTTOM, CENTER)
OUTER = (LEFT, RIGHT, TOP, BOTTOM)

# 400 x 200 dock area: side bands are 100 px wide (25 %) and 50 px high (25 %)
DOCK = QRect(100, 100, 400, 200)


@pytest.mark.parametrize(
    "pos, expected",
    [
        (QPoint(110, 200), LEFT),
        (QPoint(199, 200), LEFT),
        (QPoint(201, 200), CENTER),
        (QPoint(490, 200), RIGHT),
        (QPoint(300, 105), TOP),
        (QPoint(300, 295), BOTTOM),
        (QPoint(300, 200), CENTER),
        # corner: relatively closer to the top (5/50) than to the left (90/100)
        (QPoint(190, 105), TOP),
        # corner: relatively closer to the left (10/100) than to the top (40/50)
        (QPoint(110, 140), LEFT),
        (QPoint(99, 200), None),
    ],
)
def test_area_zone_splits_quarters_and_centre(pos, expected):
    assert area_zone(DOCK, pos, ALL) == expected


def test_area_zone_uses_the_minimum_band_on_small_docks():
    small = QRect(0, 0, 300, 120)  # 25 % of the height is 30 px, the minimum is 40 px
    assert area_zone(small, QPoint(150, 35), ALL) == TOP
    assert area_zone(small, QPoint(150, 45), ALL) == CENTER


def test_area_zone_keeps_a_centre_on_tiny_docks():
    tiny = QRect(0, 0, 90, 90)  # bands are capped at a third
    assert area_zone(tiny, QPoint(45, 45), ALL) == CENTER
    assert area_zone(tiny, QPoint(5, 45), ALL) == LEFT


def test_area_zone_respects_allowed_areas():
    assert area_zone(DOCK, QPoint(110, 200), (RIGHT, CENTER)) == CENTER
    assert area_zone(DOCK, QPoint(300, 200), OUTER) is None


@pytest.mark.parametrize(
    "pos, expected",
    [
        (QPoint(105, 200), LEFT),
        (QPoint(123, 200), LEFT),
        (QPoint(124, 200), None),
        (QPoint(495, 200), RIGHT),
        (QPoint(300, 101), TOP),
        (QPoint(300, 280), BOTTOM),
        (QPoint(300, 200), None),
        # corner: the closer edge wins
        (QPoint(102, 110), LEFT),
        (QPoint(110, 102), TOP),
    ],
)
def test_edge_zone_is_a_band_along_the_window_edges(pos, expected):
    assert edge_zone(DOCK, pos, OUTER) == expected


def test_pick_zone_prefers_window_edges_over_dock_areas():
    window = QRect(0, 0, 1000, 600)
    dock = QRect(0, 30, 500, 570)
    assert pick_zone(QPoint(10, 300), dock, ALL, window, OUTER) == (True, LEFT)
    assert pick_zone(QPoint(60, 300), dock, ALL, window, OUTER) == (False, LEFT)
    assert pick_zone(QPoint(250, 300), dock, ALL, window, OUTER) == (False, CENTER)
    assert pick_zone(QPoint(250, 300), None, (), window, OUTER) is None


def test_pick_zone_splits_a_single_area_window_like_a_dock():
    window = QRect(0, 0, 1000, 600)
    assert pick_zone(QPoint(900, 300), None, (), window, ALL) == (True, RIGHT)
    assert pick_zone(QPoint(500, 300), None, (), window, ALL) == (True, CENTER)


# ---------------------------------------------------------------------- a real drag through ADS


@pytest.fixture
def three_docks(qtbot):
    win = QMainWindow()
    win.resize(1200, 800)
    manager = QtAds.CDockManager(win)
    win.setCentralWidget(manager)
    docks = {}
    for name, where, relative_to in (("A", LEFT, None), ("B", RIGHT, None), ("C", BOTTOM, "B")):
        dock = QtAds.CDockWidget(manager, name)
        dock.setWidget(QLabel(name))
        target = docks[relative_to].dockAreaWidget() if relative_to else None
        manager.addDockWidget(where, dock, target)
        docks[name] = dock
    qtbot.addWidget(win)
    win.show()
    qtbot.waitExposed(win)
    zones = DockDropZones(manager, win)
    yield manager, docks
    zones.cleanup()


def _mouse(widget, kind, pos, buttons):
    QCursor.setPos(pos)
    button = Qt.MouseButton.NoButton if kind == QEvent.Type.MouseMove else Qt.MouseButton.LeftButton
    event = QMouseEvent(
        kind,
        QPointF(widget.mapFromGlobal(pos)),
        QPointF(pos),
        button,
        buttons,
        Qt.KeyboardModifier.NoModifier,
    )
    QApplication.sendEvent(widget, event)
    QApplication.processEvents()


def _drag_tab(dock, target: QPoint):
    tab = dock.tabWidget()
    start = tab.mapToGlobal(tab.rect().center())
    left = Qt.MouseButton.LeftButton
    _mouse(tab, QEvent.Type.MouseButtonPress, start, left)
    for step in range(1, 11):
        _mouse(tab, QEvent.Type.MouseMove, start + (target - start) * (step / 10), left)
    _mouse(tab, QEvent.Type.MouseMove, target, left)
    _mouse(tab, QEvent.Type.MouseButtonRelease, target, Qt.MouseButton.NoButton)


def _global_rect(widget) -> QRect:
    return QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size())


def test_dropping_in_a_side_zone_docks_there(three_docks):
    manager, docks = three_docks
    area_b = _global_rect(docks["B"].dockAreaWidget())
    # well inside B's left quarter, far from every drop indicator icon
    _drag_tab(docks["A"], QPoint(area_b.left() + area_b.width() // 12, area_b.center().y() + 60))

    a, b = _global_rect(docks["A"]), _global_rect(docks["B"])
    assert not manager.floatingWidgets()
    assert a.right() < b.left()
    assert abs(a.top() - b.top()) < 5

    # the icons grown for the hit-test are back to their own size
    for cross in manager.findChildren(QtAds.CDockOverlayCross):
        for icon in cross.findChildren(QLabel):
            if not icon.isHidden() and not icon.pixmap().isNull():
                assert icon.size() == icon.pixmap().deviceIndependentSize().toSize()


def test_dropping_in_the_centre_zone_tabs_in(three_docks):
    manager, docks = three_docks
    area_b = _global_rect(docks["B"].dockAreaWidget())
    _drag_tab(docks["A"], QPoint(area_b.left() + area_b.width() // 3, area_b.center().y() + 60))

    assert not manager.floatingWidgets()
    assert docks["A"].dockAreaWidget() is docks["B"].dockAreaWidget()


def test_a_dropped_dock_stays_inside_its_card(qtbot, mocked_client):
    apply_theme("dark")
    dock_area = DockAreaWidget(client=mocked_client)
    qtbot.addWidget(dock_area)
    docks = {}
    for name, where in (("one", {"where": "left"}), ("two", {"where": "right"}), ("three", None)):
        content = QWidget()
        content.setObjectName(name)
        content.setMinimumSize(300, 120)
        docks[name] = dock_area.new(
            content, object_name=name, return_dock=True, **(where or {"tab_with": "one"})
        )
    dock_area.resize(1400, 800)
    dock_area.show()
    qtbot.waitExposed(dock_area)

    target = _global_rect(docks["two"].dockAreaWidget())
    _drag_tab(
        docks["three"], QPoint(target.left() + target.width() // 12, target.center().y() + 60)
    )
    assert len(dock_area.dock_manager.openedDockAreas()) == 3
    dock_area.resize(dock_area.minimumSizeHint())
    qtbot.wait(50)

    for dock in docks.values():
        assert dock.dockAreaWidget().contentsRect().contains(dock.geometry())
