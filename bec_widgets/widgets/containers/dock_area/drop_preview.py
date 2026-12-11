"""Animated drop preview for dock drags.

Qt-ADS marks the drop target of a dragged dock with a flat rectangle that jumps between
positions. :class:`DockDropPreview` paints its own preview instead: a rounded, translucent slot
with a short label ("Left of Waveform", "Tab in Waveform", "Bottom of window") that glides to the
new target and fades in and out.

The preview is purely visual. ADS still decides where the dock lands, so the preview follows
``visibleDropAreaUnderCursor()`` of the two ADS overlays, which is exactly what ADS drops on.
ADS's own rectangle is hidden by swallowing the overlays' paint events. ``enableDropPreview`` is
left alone on purpose: ADS resets it on every mouse move and its drop logic reads it.
"""

from __future__ import annotations

from qtpy.QtCore import (
    QEasingCurve,
    QEvent,
    QObject,
    QPoint,
    QPointF,
    QPropertyAnimation,
    QRect,
    QRectF,
    Qt,
    QTimer,
    QVariantAnimation,
)
from qtpy.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen
from qtpy.QtWidgets import QApplication, QWidget

import bec_widgets.widgets.containers.qt_ads as QtAds

_SIDES = {
    QtAds.DockWidgetArea.LeftDockWidgetArea: "Left",
    QtAds.DockWidgetArea.RightDockWidgetArea: "Right",
    QtAds.DockWidgetArea.TopDockWidgetArea: "Top",
    QtAds.DockWidgetArea.BottomDockWidgetArea: "Bottom",
}
_CENTER = QtAds.DockWidgetArea.CenterDockWidgetArea


def drop_rect(target: QRect, area, container: bool) -> QRect | None:
    """
    Return the part of ``target`` a dock dropped on ``area`` will take.

    Uses the split ADS itself previews: a third of the window for the outer edges, half of a dock
    area for its sides, the whole target for a tab (a window with a single dock area offers that
    in its own overlay).

    Args:
        target(QRect): The overlay's target in global coordinates (window or dock area).
        area: The ADS ``DockWidgetArea`` under the cursor.
        container(bool): True for the window-edge overlay, False for the dock-area overlay.

    Returns:
        QRect | None: The preview rect in global coordinates, or None when nothing is dropped.
    """
    factor = 3 if container else 2
    r = QRect(target)
    if area == QtAds.DockWidgetArea.LeftDockWidgetArea:
        r.setWidth(round(target.width() / factor))
    elif area == QtAds.DockWidgetArea.RightDockWidgetArea:
        r.setLeft(target.left() + round(target.width() * (1 - 1 / factor)))
    elif area == QtAds.DockWidgetArea.TopDockWidgetArea:
        r.setHeight(round(target.height() / factor))
    elif area == QtAds.DockWidgetArea.BottomDockWidgetArea:
        r.setTop(target.top() + round(target.height() * (1 - 1 / factor)))
    elif area == _CENTER:
        pass
    else:
        return None
    return r


def drop_label(area, target_title: str | None, container: bool) -> str | None:
    """
    Return the short label shown on the preview, e.g. "Left of Waveform" or "Tab in Waveform".

    Args:
        area: The ADS ``DockWidgetArea`` under the cursor.
        target_title(str | None): Title of the dock the drop goes into (used for tabs and for
            the sides of a dock area).
        container(bool): True for the window-edge overlay.

    Returns:
        str | None: The label, or None when nothing is dropped.
    """
    name = target_title or "dock"
    if area == _CENTER:
        return f"Tab in {name}"
    if container:
        side = _SIDES.get(area)
        return f"{side} of window" if side else None
    side = _SIDES.get(area)
    return f"{side} of {name}" if side else None


class _DropPreviewWidget(QWidget):
    """Frameless, click-through window painting the rounded drop slot and its label."""

    RADIUS = 8  # matches the card corners (bec_qthemes CARD_RADIUS)
    INSET = 3
    LABEL_MARGIN = 10

    def __init__(self, parent: QWidget):
        # A window owned by the dock manager, so it is deleted together with it
        super().__init__(
            parent,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.NoDropShadowWindowHint,
        )
        self.setObjectName("DockDropPreview")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.label = ""
        self._fade = 0.0

    def set_fade(self, value: float) -> None:
        self._fade = float(value)
        self.update()

    @staticmethod
    def _color(name: str, fallback: QColor) -> QColor:
        theme = getattr(QApplication.instance(), "theme", None)
        try:
            return QColor(theme.color(name)) if theme is not None else QColor(fallback)
        except Exception:  # unknown token in a custom theme
            return QColor(fallback)

    def paintEvent(self, _event):  # noqa: N802
        if self._fade <= 0.0:
            return
        primary = self._color("PRIMARY", self.palette().highlight().color())
        on_primary = self._color("ON_PRIMARY", QColor("#ffffff"))
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.setOpacity(self._fade)

        rect = QRectF(self.rect()).adjusted(self.INSET, self.INSET, -self.INSET, -self.INSET)
        fill = QColor(primary)
        fill.setAlpha(46)
        p.setBrush(fill)
        p.setPen(QPen(primary, 1.5))
        p.drawRoundedRect(rect, self.RADIUS, self.RADIUS)

        if self.label:
            font = QFont(self.font())
            font.setWeight(QFont.Weight.DemiBold)
            metrics = QFontMetrics(font)
            text_w = metrics.horizontalAdvance(self.label)
            pill = QRectF(0, 0, text_w + 20, metrics.height() + 8)
            if pill.width() < rect.width() - 2 * self.LABEL_MARGIN:
                # Top left: the ADS drop cross sits in the middle of the target
                pill.moveTopLeft(rect.topLeft() + QPointF(self.LABEL_MARGIN, self.LABEL_MARGIN))
                path = QPainterPath()
                path.addRoundedRect(pill, pill.height() / 2, pill.height() / 2)
                p.fillPath(path, primary)
                p.setFont(font)
                p.setPen(on_primary)
                p.drawText(pill, Qt.AlignmentFlag.AlignCenter, self.label)
        p.end()


class DockDropPreview(QObject):
    """
    Animated drop preview for one ``CDockManager``.

    It only runs while ADS shows its drop overlays: a 16 ms timer starts when an overlay is shown
    and stops once both are hidden again.

    Args:
        dock_manager: The ``CDockManager`` whose drags get the preview.
        parent(QObject | None): Qt parent.
    """

    TICK_MS = 16
    MOVE_MS = 150
    FADE_MS = 120

    def __init__(self, dock_manager, parent: QObject | None = None):
        super().__init__(parent)
        self._dock_manager = dock_manager
        self._area_overlay = dock_manager.dockAreaOverlay()
        self._container_overlay = dock_manager.containerOverlay()
        self._overlays = (self._area_overlay, self._container_overlay)
        self._target: tuple[QRect, str] | None = None

        self._widget = _DropPreviewWidget(dock_manager)
        self._move_anim = QPropertyAnimation(self._widget, b"geometry", self)
        self._move_anim.setDuration(self.MOVE_MS)
        self._move_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._fade_anim = QVariantAnimation(self)
        self._fade_anim.setDuration(self.FADE_MS)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._fade_anim.valueChanged.connect(self._widget.set_fade)
        self._fade_anim.finished.connect(self._on_fade_finished)

        self._timer = QTimer(self)
        self._timer.setInterval(self.TICK_MS)
        self._timer.timeout.connect(self._tick)

        for overlay in self._overlays:
            overlay.installEventFilter(self)

    # ------------------------------------------------------------------ events

    def eventFilter(self, obj, event):  # noqa: N802
        if obj in self._overlays:
            kind = event.type()
            if kind == QEvent.Type.Paint:
                return True  # hide ADS's own flat preview; the cross is a separate window
            if kind == QEvent.Type.Show and not self._timer.isActive():
                self._timer.start()
            elif kind == QEvent.Type.Hide:
                QTimer.singleShot(0, self._check_drag_finished)
        return super().eventFilter(obj, event)

    def _check_drag_finished(self) -> None:
        if not any(o.isVisible() for o in self._overlays):
            self._timer.stop()
            self._set_target(None)

    # ------------------------------------------------------------------ target

    def _area_title(self, overlay) -> str | None:
        """Title of the current dock in the area the dock-area overlay covers."""
        rect = QRect(overlay.mapToGlobal(QPoint(0, 0)), overlay.size())
        for dock in self._dock_manager.dockWidgets():
            area = dock.dockAreaWidget()
            if area is None or not area.isVisible():
                continue
            if QRect(area.mapToGlobal(QPoint(0, 0)), area.size()) == rect:
                current = area.currentDockWidget()
                return current.windowTitle() if current is not None else dock.windowTitle()
        return None

    def current_target(self) -> tuple[QRect, str] | None:
        """The (global rect, label) ADS would drop on right now, or None."""
        for overlay, container in ((self._area_overlay, False), (self._container_overlay, True)):
            if not overlay.isVisible():
                continue
            area = overlay.visibleDropAreaUnderCursor()
            if area == QtAds.DockWidgetArea.InvalidDockWidgetArea:
                continue
            target = QRect(overlay.mapToGlobal(QPoint(0, 0)), overlay.size())
            rect = drop_rect(target, area, container)
            # A window with one dock area tabs into that area, which the area overlay covers
            title_overlay = self._area_overlay if area == _CENTER else overlay
            title = None if container and area != _CENTER else self._area_title(title_overlay)
            label = drop_label(area, title, container)
            if rect is not None and label is not None:
                return rect, label
        return None

    def _tick(self) -> None:
        self._set_target(self.current_target())

    def _set_target(self, target: tuple[QRect, str] | None) -> None:
        if target == self._target:
            return
        previous, self._target = self._target, target
        widget = self._widget
        if target is None:
            self._fade_to(0.0)
            return
        rect, label = target
        widget.label = label
        if previous is None or not widget.isVisible():
            self._move_anim.stop()
            widget.setGeometry(rect)
            widget.show()
            widget.raise_()
            self._fade_to(1.0)
        else:
            self._move_anim.stop()
            self._move_anim.setStartValue(widget.geometry())
            self._move_anim.setEndValue(rect)
            self._move_anim.start()
            if self._fade_anim.endValue() != 1.0:
                self._fade_to(1.0)
        widget.update()

    def _fade_to(self, value: float) -> None:
        self._fade_anim.stop()
        self._fade_anim.setStartValue(self._widget._fade)
        self._fade_anim.setEndValue(value)
        self._fade_anim.start()

    def _on_fade_finished(self) -> None:
        if self._fade_anim.endValue() == 0.0:
            self._move_anim.stop()
            self._widget.hide()

    # ------------------------------------------------------------------ lifecycle

    def cleanup(self) -> None:
        """Stop the timer and animations, detach from the overlays and delete the window."""
        self._timer.stop()
        self._move_anim.stop()
        self._fade_anim.stop()
        for overlay in self._overlays:
            try:
                overlay.removeEventFilter(self)
            except RuntimeError:  # overlay already deleted with its dock manager
                pass
        self._widget.hide()
        self._widget.deleteLater()
