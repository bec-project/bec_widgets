"""Give completer popups the theme's popup look, shared with menus and combo box lists."""

from __future__ import annotations

import sys
import weakref

from bec_qthemes import theme_colors
from qtpy.QtCore import QObject, QRect, Qt
from qtpy.QtWidgets import QAbstractItemView, QApplication, QComboBox, QCompleter, QListView

from bec_widgets.utils.theme_utils import connect_theme_change

#: Gap in pixels between a field and the popup list it opens.
POPUP_GAP = 2


class _RoundedPopupFill(QObject):
    """
    Paints the rounded background of a translucent completer popup in the theme's card colour.

    A translucent top-level list does not paint its stylesheet background, so the fill goes on
    its viewport, which has no theme rule of its own. Lives as a child of the popup.
    """

    def __init__(self, popup: QAbstractItemView):
        super().__init__(popup)
        self._popup = popup
        self.refresh()
        connect_theme_change(self, self.refresh)

    def refresh(self, *_args) -> None:
        """Repaint the fill in the colour and corner radius of the current theme."""
        theme = getattr(QApplication.instance(), "theme", None)
        radius = 0 if theme is None else theme.radius("POPUP_RADIUS")
        self._popup.viewport().setStyleSheet(
            f"background: {theme_colors()['card'].name()}; border-radius: {radius}px;"
        )


class _FieldPopup(QListView):
    """
    Completer popup that opens next to the whole field instead of over its frame.

    QCompleter lines its popup up with the widget it completes. In an editable combo box that is
    the line edit inside the box, so the list would cover the box's lower edge and be narrower
    than the box. The placement is in the popup's own event handlers: Qt does not call Python
    overrides while the popup is being destroyed, unlike an event filter.
    """

    def __init__(self, completer: QCompleter):
        super().__init__()
        self._completer = weakref.ref(completer)
        self._placing = False

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._place()

    def moveEvent(self, event):  # noqa: N802
        super().moveEvent(event)
        self._place()

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._place()

    def _place(self) -> None:
        completer = self._completer()
        widget = completer.widget() if completer is not None else None
        if widget is None or self._placing or not self.isVisible():
            return
        parent = widget.parentWidget()
        field = parent if isinstance(parent, QComboBox) else widget
        top_left = field.mapToGlobal(field.rect().topLeft())
        geometry = QRect(self.geometry())
        geometry.setLeft(top_left.x())
        geometry.setWidth(max(field.width(), self.width()))
        if geometry.top() >= top_left.y():  # opened below the field (else above, no room below)
            geometry.moveTop(top_left.y() + field.height() + POPUP_GAP)
        else:
            geometry.moveBottom(top_left.y() - POPUP_GAP - 1)
        if geometry != self.geometry():
            self._placing = True
            self.setGeometry(geometry)
            self._placing = False


def style_completer_popup(completer: QCompleter) -> None:
    """
    Give a completer the theme's popup list: the edge and corners of every popup.

    Call it before anything else uses the completer's popup: the popup is replaced.

    The theme styles lists marked ``popup="true"``. On macOS the popup window is made translucent,
    as the macOS style does for menus and combo box lists, so the rounded corners show and macOS
    draws the window edge along them. The popup opens just below (or above) the whole field,
    clear of its frame.

    Args:
        completer(QCompleter): The completer whose popup to mark.
    """
    completer.setPopup(_FieldPopup(completer))
    popup = completer.popup()
    popup.setProperty("popup", True)
    if sys.platform == "darwin":
        popup.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        _RoundedPopupFill(popup)
