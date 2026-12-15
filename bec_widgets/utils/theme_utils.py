"""
React to theme changes in plain Qt widgets and helper objects.
"""

from __future__ import annotations

from typing import Callable

from qtpy.QtCore import QObject
from qtpy.QtWidgets import QApplication

from bec_widgets.utils.error_popups import SafeConnect


def connect_theme_change(owner: QObject, slot: Callable[..., object]) -> None:
    """
    Call ``slot`` after every theme change, for as long as ``owner`` exists.

    Icons, style sheets and pens made from theme colours keep the colour they were made with;
    rebuild them in ``slot``. BECWidget subclasses get the same through ``apply_theme``; this is
    for plain Qt widgets and helper objects. The connection holds ``owner`` and ``slot`` weakly
    and drops itself once ``owner`` is deleted.

    Args:
        owner(QObject): The object whose lifetime bounds the connection.
        slot(Callable): Usually a method of ``owner``; called with the new theme name.
    """
    theme = getattr(QApplication.instance(), "theme", None)
    if theme is not None:
        SafeConnect(owner, theme.theme_changed, slot)
