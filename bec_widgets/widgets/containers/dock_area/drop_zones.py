"""Generous drop zones for dock drags.

Qt-ADS only docks a dragged dock when the cursor is released exactly on one of its small drop
indicator icons; anywhere else the dock turns into a floating window. :class:`DockDropZones`
widens the targets while keeping the icons as hints:

* the outer quarter (at least 40 px) of each side of a dock area docks to that side, the rest of
  the area docks as a tab, and the title bar still docks as a tab;
* a 24 px band along the window edges docks to that side of the window (title bars still win,
  so the top row of docks keeps its tab target);
* when the window holds a single dock area, its quarters dock to the window sides and its middle
  docks as a tab.

ADS decides where a dock lands by hit-testing the cursor against the indicator icons
(``CDockOverlayCross::cursorLocation``). Before ADS handles a drag move or the final release,
the icon of the zone under the cursor is grown around its own centre until it contains the
cursor. The icon is drawn centred, so nothing moves on screen. ADS then previews and performs
the drop through its own code, exactly as if the icon had been hit: no extra floating window,
and the saved layout stays a plain ADS layout.
"""

from __future__ import annotations

from typing import Iterable

import shiboken6
from qtpy.QtCore import QEvent, QObject, QPoint, QRect, Qt, QTimer
from qtpy.QtGui import QCursor
from qtpy.QtWidgets import QLabel

import bec_widgets.widgets.containers.qt_ads as QtAds

Area = QtAds.DockWidgetArea
SIDES = (
    Area.LeftDockWidgetArea,
    Area.RightDockWidgetArea,
    Area.TopDockWidgetArea,
    Area.BottomDockWidgetArea,
)
CENTER = Area.CenterDockWidgetArea

ZONE_FRACTION = 0.25
ZONE_MIN_PX = 40
EDGE_BAND_PX = 24


def _side_distances(rect: QRect, pos: QPoint) -> dict:
    return {
        Area.LeftDockWidgetArea: pos.x() - rect.left(),
        Area.RightDockWidgetArea: rect.right() - pos.x(),
        Area.TopDockWidgetArea: pos.y() - rect.top(),
        Area.BottomDockWidgetArea: rect.bottom() - pos.y(),
    }


def area_zone(
    rect: QRect,
    pos: QPoint,
    allowed: Iterable,
    fraction: float = ZONE_FRACTION,
    min_px: int = ZONE_MIN_PX,
):
    """
    Return the drop area of a dock area for a cursor position.

    The outer ``fraction`` of each side (at least ``min_px``, at most a third) docks to that
    side; in a corner the side the cursor is relatively closer to wins. The rest is the centre.

    Args:
        rect(QRect): The dock area (or single-area window) in global coordinates.
        pos(QPoint): The cursor in global coordinates.
        allowed: The ``DockWidgetArea`` values the target accepts.
        fraction(float): Share of the width/height that docks to a side.
        min_px(int): Minimum side band in pixels.

    Returns:
        DockWidgetArea | None: The area, or None when the cursor is outside or nothing fits.
    """
    allowed = list(allowed)
    if rect.isEmpty() or not rect.contains(pos):
        return None
    band_x = min(max(rect.width() * fraction, min_px), rect.width() / 3)
    band_y = min(max(rect.height() * fraction, min_px), rect.height() / 3)
    bands = {
        Area.LeftDockWidgetArea: band_x,
        Area.RightDockWidgetArea: band_x,
        Area.TopDockWidgetArea: band_y,
        Area.BottomDockWidgetArea: band_y,
    }
    hits = [
        (distance / bands[side], side)
        for side, distance in _side_distances(rect, pos).items()
        if side in allowed and distance < bands[side]
    ]
    if hits:
        return min(hits, key=lambda hit: hit[0])[1]
    return CENTER if CENTER in allowed else None


def edge_zone(rect: QRect, pos: QPoint, allowed: Iterable, band: int = EDGE_BAND_PX):
    """
    Return the window side whose edge band holds the cursor.

    Args:
        rect(QRect): The window's dock container in global coordinates.
        pos(QPoint): The cursor in global coordinates.
        allowed: The ``DockWidgetArea`` values the window accepts.
        band(int): Width of the edge band in pixels.

    Returns:
        DockWidgetArea | None: The closest side within the band, or None.
    """
    allowed = list(allowed)
    if rect.isEmpty() or not rect.contains(pos):
        return None
    hits = [
        (distance, side)
        for side, distance in _side_distances(rect, pos).items()
        if side in allowed and distance < band
    ]
    return min(hits, key=lambda hit: hit[0])[1] if hits else None


def pick_zone(
    pos: QPoint,
    area_rect: QRect | None,
    area_allowed: Iterable,
    container_rect: QRect | None,
    container_allowed: Iterable,
) -> tuple[bool, object] | None:
    """
    Choose the drop target for a cursor that is not on an indicator icon or a title bar.

    Window edges win over dock areas. A window with a single dock area (its overlay offers the
    centre) is split like a dock area.

    Args:
        pos(QPoint): The cursor in global coordinates.
        area_rect(QRect | None): Content rect of the dock area under the cursor, if any.
        area_allowed: Areas the dock-area overlay offers (empty when it shows no icons).
        container_rect(QRect | None): The window's dock container, if its overlay is shown.
        container_allowed: Areas the window overlay offers.

    Returns:
        tuple[bool, DockWidgetArea] | None: (True for the window overlay, area), or None.
    """
    container_allowed = list(container_allowed)
    area_allowed = list(area_allowed)
    if container_rect is not None and container_allowed:
        if CENTER in container_allowed:
            zone = area_zone(container_rect, pos, container_allowed)
        else:
            zone = edge_zone(container_rect, pos, container_allowed)
        if zone is not None:
            return True, zone
    if area_rect is not None and area_allowed:
        zone = area_zone(area_rect, pos, area_allowed)
        if zone is not None:
            return False, zone
    return None


def _global_rect(widget) -> QRect:
    return QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size())


class DockDropZones(QObject):
    """
    Generous drop zones for one ``CDockManager``.

    Only active while ADS shows its drop overlays: the drag sources are filtered when an overlay is
    shown and released once both are hidden again.

    Args:
        dock_manager: The ``CDockManager`` whose drags get the zones.
        parent(QObject | None): Qt parent.
    """

    _RELEASE_EVENTS = (QEvent.Type.MouseButtonRelease, QEvent.Type.NonClientAreaMouseButtonRelease)

    def __init__(self, dock_manager, parent: QObject | None = None):
        super().__init__(parent)
        self._dock_manager = dock_manager
        self._area_overlay = dock_manager.dockAreaOverlay()
        self._container_overlay = dock_manager.containerOverlay()
        self._overlays = (self._area_overlay, self._container_overlay)
        self._sources: list[QObject] = []  # widgets a drag can be driven from, filtered per drag
        self._floating: list[QObject] = []
        self._grown: tuple[QLabel, QRect, QRect] | None = None  # label, native, grown geometry
        self._deferred = QTimer(self)
        self._deferred.setSingleShot(True)
        self._deferred.setInterval(0)
        self._deferred.timeout.connect(self.steer)
        for overlay in self._overlays:
            overlay.installEventFilter(self)

    # ------------------------------------------------------------------ events

    def eventFilter(self, obj, event):  # noqa: N802
        kind = event.type()
        if obj is self._area_overlay or obj is self._container_overlay:
            if kind == QEvent.Type.Show:
                self._attach()
            elif kind == QEvent.Type.Hide:
                QTimer.singleShot(0, self._check_drag_finished)
        elif kind in self._RELEASE_EVENTS:
            self.steer(release=True)
        elif kind == QEvent.Type.MouseMove or (
            # A floating window dragged by its native title bar updates ADS on move events
            kind == QEvent.Type.Move
            and any(obj is floating for floating in self._floating)
        ):
            self.steer()
            # Once ADS has handled the move (and maybe switched target), steer again
            self._deferred.start()
        return super().eventFilter(obj, event)

    def _attach(self) -> None:
        """
        Filter the widgets a drag can come from: dock tabs, dock-area title bars and floating
        windows. Their own event handlers drive ADS, so these filters run right before ADS.

        Deliberately not an application-wide filter: a Python filter on QApplication is handed
        every object, including half-destroyed ones, and wrapping those crashes PySide.
        """
        if self._sources:
            return
        sources, floating = [], []
        for dock in self._dock_manager.dockWidgets():
            sources.append(dock.tabWidget())
            area = dock.dockAreaWidget()
            if area is not None and area.titleBar() is not None:
                sources.append(area.titleBar())
        for widget in self._dock_manager.floatingWidgets():
            floating.append(widget)
        seen = set()
        for obj in sources + floating:
            if obj is None or id(obj) in seen:
                continue
            seen.add(id(obj))
            obj.installEventFilter(self)
            self._sources.append(obj)
        self._floating = floating

    def _detach(self) -> None:
        for obj in self._sources:
            if shiboken6.isValid(obj):
                obj.removeEventFilter(self)
        self._sources = []
        self._floating = []

    def _check_drag_finished(self) -> None:
        if any(overlay.isVisible() for overlay in self._overlays):
            return
        self._stop()

    def _stop(self) -> None:
        self._deferred.stop()
        self._detach()
        self._restore()

    # ------------------------------------------------------------------ crosses

    def _crosses(self):
        """Return (area cross, container cross) of this dock manager's overlays."""
        area_cross = container_cross = None
        for cross in self._dock_manager.findChildren(
            QtAds.CDockOverlayCross, "", Qt.FindChildOption.FindDirectChildrenOnly
        ):
            layout = cross.layout()
            if layout is None:
                continue
            # The window cross puts its top icon in grid row 0, the dock-area cross in row 1
            if layout.itemAtPosition(0, 2) is not None:
                container_cross = cross
            else:
                area_cross = cross
        return area_cross, container_cross

    @staticmethod
    def _icons(cross) -> dict:
        """Visible (allowed) indicator icons of a cross, by DockWidgetArea."""
        if cross is None or not cross.isVisible():
            return {}
        icons = {}
        for label in cross.findChildren(
            QLabel, "DockWidgetAreaLabel", Qt.FindChildOption.FindDirectChildrenOnly
        ):
            area = label.property("dockWidgetArea")
            if label.isVisible() and area is not None:
                icons[Area(area)] = label
        return icons

    def _area_widget(self):
        """The dock area the dock-area overlay currently covers."""
        rect = _global_rect(self._area_overlay)
        for dock in self._dock_manager.dockWidgets():
            area = dock.dockAreaWidget()
            if area is not None and area.isVisible() and _global_rect(area) == rect:
                return area
        return None

    def _area_content_rect(self) -> QRect:
        """The dock-area overlay's target without the title bar (which docks as a tab)."""
        rect = _global_rect(self._area_overlay)
        area = self._area_widget()
        if area is None or area.titleBar() is None or area.titleBar().isHidden():
            return rect
        bar = area.titleBarGeometry()
        if bar.top() <= 0:
            rect.setTop(rect.top() + bar.bottom() + 1)
        elif bar.bottom() >= area.height() - 1:
            rect.setBottom(rect.top() + bar.top() - 1)
        return rect

    # ------------------------------------------------------------------ steering

    def current_zone(self, pos: QPoint) -> tuple[bool, object] | None:
        """
        The zone ADS should drop on for ``pos`` when ADS itself finds no target there.

        Returns None when an indicator icon or a title bar is under the cursor (ADS handles those
        natively) or when the cursor is in no zone.
        """
        area_cross, container_cross = self._crosses()
        area_icons = self._icons(area_cross) if self._area_overlay.isVisible() else {}
        container_icons = (
            self._icons(container_cross) if self._container_overlay.isVisible() else {}
        )
        for cross, icons in ((area_cross, area_icons), (container_cross, container_icons)):
            local = cross.mapFromGlobal(pos) if icons else None
            if any(label.geometry().contains(local) for label in icons.values()):
                return None  # on an icon: ADS's own answer
        area_visible = self._area_overlay.isVisible()
        if area_visible and self._area_overlay.dropAreaUnderCursor() != Area.InvalidDockWidgetArea:
            # A title bar docks as a tab. It wins over the window edge band, which would
            # otherwise swallow the title bars of the top row of docks.
            return None
        container_rect = (
            _global_rect(self._container_overlay) if self._container_overlay.isVisible() else None
        )
        return pick_zone(
            pos,
            self._area_content_rect() if area_visible else None,
            area_icons,
            container_rect,
            container_icons,
        )

    def steer(self, release: bool = False) -> None:
        """Grow the icon of the zone under the cursor so ADS's hit-test lands on it."""
        self._restore()
        if not any(overlay.isVisible() for overlay in self._overlays):
            return
        try:
            pos = QCursor.pos()
            zone = self.current_zone(pos)
            if zone is None:
                return
            container, area = zone
            area_cross, container_cross = self._crosses()
            cross = container_cross if container else area_cross
            label = self._icons(cross).get(area)
            if label is None:
                return
            self._grow(label, cross.mapFromGlobal(pos))
            if release:
                # The drop reads these flags; make them match the zone like a move over the icon
                chosen = self._container_overlay if container else self._area_overlay
                other = self._area_overlay if container else self._container_overlay
                chosen.enableDropPreview(True)
                other.enableDropPreview(False)
        except RuntimeError:  # overlay or icon deleted mid-drag (e.g. palette change)
            self._grown = None

    def _grow(self, label: QLabel, local: QPoint) -> None:
        native = label.geometry()
        grow_x = max(0, native.left() - local.x(), local.x() - native.right()) + 1
        grow_y = max(0, native.top() - local.y(), local.y() - native.bottom()) + 1
        grown = native.adjusted(-grow_x, -grow_y, grow_x, grow_y)
        # Grown symmetrically and centred, the icon stays exactly where it was
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setGeometry(grown)
        self._grown = (label, native, grown)

    def _restore(self) -> None:
        if self._grown is None:
            return
        label, native, grown = self._grown
        self._grown = None
        try:
            # If ADS re-laid out the cross meanwhile, the icon is already back in place
            if label.geometry() == grown:
                label.setGeometry(native)
        except RuntimeError:
            pass

    # ------------------------------------------------------------------ lifecycle

    def cleanup(self) -> None:
        """Stop steering, put the icons back and detach from the overlays."""
        self._stop()
        for overlay in self._overlays:
            try:
                overlay.removeEventFilter(self)
            except RuntimeError:  # overlay already deleted with its dock manager
                pass
