"""Give completer popups the theme's popup look, shared with menus and combo box lists."""

from __future__ import annotations

import sys

from bec_qthemes import theme_colors
from qtpy.QtCore import QObject, Qt
from qtpy.QtWidgets import QAbstractItemView, QApplication, QCompleter

from bec_widgets.utils.theme_utils import connect_theme_change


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


def style_completer_popup(completer: QCompleter) -> None:
    """
    Mark a completer's popup list so the theme gives it the edge and corners of every popup.

    The theme styles lists marked ``popup="true"``. On macOS the popup window is made translucent,
    as the macOS style does for menus and combo box lists, so the rounded corners show and macOS
    draws the window edge along them.

    Args:
        completer(QCompleter): The completer whose popup to mark.
    """
    popup = completer.popup()
    popup.setProperty("popup", True)
    if sys.platform == "darwin":
        popup.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        _RoundedPopupFill(popup)
