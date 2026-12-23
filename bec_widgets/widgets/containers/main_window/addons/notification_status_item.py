"""
The notification pill for the main window status bar: a bell with the number of notifications
that nobody has looked at yet.
"""

from __future__ import annotations

from typing import Callable

from qtpy.QtCore import QSettings
from qtpy.QtWidgets import QWidget

from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.widgets.containers.main_window.addons.notification_center.notification_banner import (
    NotificationCentre,
    SeverityKind,
)
from bec_widgets.widgets.containers.main_window.addons.status_pill import (
    PillStyle,
    StatusPillItem,
    ToolIndicator,
    ToolSeverity,
)

SETTINGS_PREFIX = "notification_status"

KIND_SEVERITY = {
    SeverityKind.INFO: ToolSeverity.INFO,
    SeverityKind.WARNING: ToolSeverity.WARNING,
    SeverityKind.MINOR: ToolSeverity.WARNING,
    SeverityKind.MAJOR: ToolSeverity.CRITICAL,
}


def notification_indicator(unread: list[SeverityKind], total: int) -> ToolIndicator:
    """
    The pill indicator for the notifications.

    Args:
        unread(list[SeverityKind]): Kind of every notification that was not seen yet.
        total(int): How many notifications there are.
    """
    if not total:
        return ToolIndicator(ToolSeverity.OK, "No notifications", tooltip="No notifications")
    if not unread:
        text = "1 notification" if total == 1 else f"{total} notifications"
        return ToolIndicator(ToolSeverity.OK, f"{text}, all read", tooltip=f"{text}, all read")
    severities = {KIND_SEVERITY[SeverityKind(kind)] for kind in unread}
    severity = next(
        s
        for s in (ToolSeverity.CRITICAL, ToolSeverity.WARNING, ToolSeverity.INFO)
        if s in severities
    )
    text = f"{len(unread)} unread"
    return ToolIndicator(severity, text, tooltip=f"{text} of {total}")


class NotificationStatusItem(StatusPillItem):
    """Status-bar pill with the notifications of a NotificationCentre that were not seen yet."""

    PILL_STYLE = PillStyle.ICON

    def __init__(
        self,
        centre: NotificationCentre,
        parent: QWidget | None = None,
        client=None,
        settings: Callable[[], QSettings] | None = None,
        **kwargs,
    ):
        super().__init__(
            parent=parent,
            client=client,
            settings=settings,
            settings_prefix=SETTINGS_PREFIX,
            **kwargs,
        )
        self.centre = centre
        self._read_ids: set[str] = set()
        self._watching = False
        self.centre.counts_updated.connect(self._update)
        self.apply_sizes()
        self._update()

    @property
    def watching(self) -> bool:
        """Whether the list of notifications is on screen, so that new ones count as read."""
        return self._watching

    def set_watching(self, watching: bool) -> None:
        """Mark the list of notifications as shown or hidden; shown notifications are read."""
        if watching != self._watching:
            self._watching = watching
            self._update()

    @SafeSlot()
    def _update(self, *_args) -> None:
        toasts = self.centre.toasts
        ids = {toast.notification_id for toast in toasts}
        self._read_ids = ids if self._watching else self._read_ids & ids
        unread = [t.kind for t in toasts if t.notification_id not in self._read_ids]
        self.set_indicator(notification_indicator(unread, len(toasts)))

    def pill_text(self) -> str:
        """The number of unread notifications, only the bell without any."""
        indicator = self.indicator
        return indicator.summary if indicator.severity != ToolSeverity.OK else ""

    def pill_icon(self) -> tuple[str, str, bool]:
        """A bell, with an exclamation mark for an unread error."""
        return {
            ToolSeverity.INFO: ("notifications", "primary", False),
            ToolSeverity.WARNING: ("notifications", "warn", False),
            ToolSeverity.CRITICAL: ("notification_important", "bad", False),
        }.get(self.indicator.severity, ("notifications", "muted", False))
