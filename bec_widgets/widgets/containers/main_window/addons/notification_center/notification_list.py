"""
The notifications of a window as a list that stays: every message with its time, its details and a
button to remove it, filtered by kind.
"""

from __future__ import annotations

from bec_qthemes import crisp_pixmap, css, theme_colors
from qtpy.QtCore import Qt
from qtpy.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.widgets.containers.main_window.addons.notification_center.notification_banner import (
    NotificationCentre,
    NotificationToast,
    SeverityKind,
)
from bec_widgets.widgets.services.bec_queue.queue_ui import IconButton

# kind -> (material icon, theme colour key)
KIND_ICONS = {
    SeverityKind.INFO: ("info", "run"),
    SeverityKind.WARNING: ("warning", "warn"),
    SeverityKind.MINOR: ("report", "warn"),
    SeverityKind.MAJOR: ("dangerous", "bad"),
}

# label of a filter -> the kinds it shows; None shows all
FILTERS: dict[str, tuple[SeverityKind, ...] | None] = {
    "All": None,
    "Errors": (SeverityKind.MAJOR, SeverityKind.MINOR),
    "Warnings": (SeverityKind.WARNING,),
    "Info": (SeverityKind.INFO,),
}


class NotificationRow(QFrame):
    """One notification: icon, title, time and text, with the details of an error on request."""

    DETAILS_HEIGHT = 180

    def __init__(self, toast: NotificationToast, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("notification_row")
        self.toast = toast
        self.kind = SeverityKind(toast.kind)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 6, 8)
        layout.setSpacing(10)

        self._icon = QLabel(self)
        layout.addWidget(self._icon, 0, Qt.AlignmentFlag.AlignTop)

        column = QVBoxLayout()
        column.setSpacing(3)
        header = QHBoxLayout()
        header.setSpacing(6)
        self._title = QLabel(toast.title, self)
        self._title.setTextFormat(Qt.TextFormat.PlainText)
        self._title.setWordWrap(True)
        self._title.setStyleSheet("font-weight: 600;")
        self._time = QLabel(toast.created.strftime("%H:%M"), self)
        self._time.setToolTip(toast.created.strftime("%Y-%m-%d %H:%M:%S"))
        self.close_button = IconButton("close", "Remove this notification", parent=self)
        self.close_button.clicked.connect(toast.close)
        header.addWidget(self._title, 1)
        header.addWidget(self._time)
        header.addWidget(self.close_button)
        column.addLayout(header)

        self._body = QLabel(toast.body, self)
        self._body.setTextFormat(Qt.TextFormat.PlainText)
        self._body.setWordWrap(True)
        self._body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self._body.setVisible(bool(toast.body))
        column.addWidget(self._body)

        self.details_button = QPushButton("Show details", self)
        self.details_button.setProperty("variant", "title")
        self.details_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.details_button.setVisible(bool(toast.traceback))
        self.details_button.clicked.connect(self.toggle_details)
        column.addWidget(self.details_button, 0, Qt.AlignmentFlag.AlignLeft)
        self.details: QPlainTextEdit | None = None
        self._column = column
        layout.addLayout(column, 1)
        self.refresh_style()

    @SafeSlot()
    def toggle_details(self, *_args) -> None:
        """Show or hide the traceback; it is built the first time."""
        if self.details is None:
            self.details = QPlainTextEdit(self.toast.traceback, self)
            self.details.setReadOnly(True)
            self.details.setFixedHeight(self.DETAILS_HEIGHT)
            self.details.hide()
            self._column.addWidget(self.details)
        show = self.details.isHidden()
        self.details.setVisible(show)
        self.details_button.setText("Hide details" if show else "Show details")

    def refresh_style(self) -> None:
        """Re-read the theme colours."""
        colors = theme_colors()
        icon, key = KIND_ICONS[self.kind]
        self._icon.setPixmap(crisp_pixmap(icon, 20, colors[key], filled=True, widget=self))
        self.setStyleSheet(
            "#notification_row { background: qlineargradient(x1:0, y1:0, x2:1, y2:0,"
            f" stop:0 {css(colors[key], 0.16)}, stop:0.6 {css(colors[key], 0.0)});"
            f" border: 1px solid {css(colors['border'])}; border-radius: 8px; }}"
        )
        for label in (self._time, self._body):
            label.setStyleSheet(f"color: {css(colors['muted'])};")
        self.close_button.refresh_style()


class NotificationList(BECWidget, QWidget):
    """
    The notifications of a NotificationCentre as a list, newest first. The centre stays the only
    owner: removing a notification here removes it in every window, as closing its popup does.
    """

    RPC = False
    PLUGIN = False

    def __init__(self, centre: NotificationCentre, parent: QWidget | None = None, **kwargs):
        super().__init__(parent=parent, **kwargs)
        self.centre = centre
        self._rows: dict[str, NotificationRow] = {}
        self._filter = "All"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.bar = QWidget(self)
        bar = QHBoxLayout(self.bar)
        bar.setContentsMargins(10, 8, 8, 2)
        bar.setSpacing(4)
        self._group = QButtonGroup(self)
        self.filter_buttons: dict[str, QPushButton] = {}
        for name in FILTERS:
            button = QPushButton(name, self.bar)
            button.setCheckable(True)
            button.setProperty("variant", "ghost")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setChecked(name == self._filter)
            button.clicked.connect(lambda _checked=False, n=name: self.set_filter(n))
            self._group.addButton(button)
            self.filter_buttons[name] = button
            bar.addWidget(button)
        bar.addStretch(1)
        self.clear_button = QPushButton("Clear all", self.bar)
        self.clear_button.setProperty("variant", "ghost")
        self.clear_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_button.setToolTip("Remove all notifications, in every window")
        self.clear_button.clicked.connect(self.centre.clear_all_across_app)
        bar.addWidget(self.clear_button)
        layout.addWidget(self.bar)

        self.scroll = QScrollArea(self)
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.content = QWidget(self.scroll)
        self._rows_layout = QVBoxLayout(self.content)
        self._rows_layout.setContentsMargins(10, 6, 10, 10)
        self._rows_layout.setSpacing(8)
        self._rows_layout.addStretch(1)
        self.scroll.setWidget(self.content)
        self.empty = QLabel("No notifications.", self)
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.scroll, 1)
        layout.addWidget(self.empty, 1)

        self.centre.counts_updated.connect(self.refresh)
        self.apply_theme("")
        self.refresh()

    @SafeSlot()
    def refresh(self, *_args) -> None:
        """Take over the notifications of the centre; rows that stay are not touched."""
        toasts = {toast.notification_id: toast for toast in self.centre.toasts}
        for key in [key for key in self._rows if key not in toasts]:
            row = self._rows.pop(key)
            row.hide()
            row.deleteLater()
        # the centre holds the newest first: insert from the oldest so that every new one is on top
        for key, toast in reversed(toasts.items()):
            if key not in self._rows:
                self._rows[key] = NotificationRow(toast, self.content)
                self._rows_layout.insertWidget(0, self._rows[key])
        self._apply_filter()

    def set_filter(self, name: str) -> None:
        """Show only the notifications of a filter (All, Errors, Warnings or Info)."""
        self._filter = name
        self.filter_buttons[name].setChecked(True)
        self._apply_filter()

    def _apply_filter(self) -> None:
        kinds = [row.kind for row in self._rows.values()]
        for name, shown in FILTERS.items():
            count = len(kinds) if shown is None else sum(kind in shown for kind in kinds)
            self.filter_buttons[name].setText(f"{name} {count}" if count else name)
            # a filter without a match would only show an empty list
            self.filter_buttons[name].setVisible(shown is None or count > 0)
            if not count and name == self._filter and shown is not None:
                self.set_filter("All")
                return
        shown = FILTERS[self._filter]
        for row in self._rows.values():
            row.setVisible(shown is None or row.kind in shown)
        self.bar.setVisible(bool(kinds))
        self.scroll.setVisible(bool(kinds))
        self.empty.setVisible(not kinds)

    @property
    def rows(self) -> list[NotificationRow]:
        """The rows from top to bottom, hidden ones included."""
        items = [self._rows_layout.itemAt(i).widget() for i in range(self._rows_layout.count())]
        return [widget for widget in items if widget in self._rows.values()]

    def apply_theme(self, theme: str):
        """Restyle after a theme change."""
        self.empty.setStyleSheet(f"color: {css(theme_colors()['muted'])};")
        for row in self._rows.values():
            row.refresh_style()
