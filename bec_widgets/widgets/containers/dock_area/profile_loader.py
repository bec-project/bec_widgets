"""
Step-by-step loading of dock area profiles.

Building the widgets first and restoring the layout around them is slow, because every plot lays
itself out again as the docks move. `ProfileLoadJob` turns this around: it creates the docks with
light placeholders, restores the saved layout, and then builds the real widgets one by one into
their docks. The layout is visible right away and the GUI keeps responding between two widgets.
"""

# The job is the dock area's own helper and drives its private dock-building methods.
# pylint: disable=protected-access
from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

from bec_lib import bec_logger
from bec_qthemes import DPR_EVENTS, crisp_pixmap, theme_colors
from qtpy.QtCore import QEvent, QObject, QSettings, Qt, QTimer, Signal
from qtpy.QtGui import QPalette
from qtpy.QtWidgets import QApplication, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget
from shiboken6 import isValid

from bec_widgets.cli.designer_plugins import widget_icons
from bec_widgets.utils.error_popups import SafeConnect, SafeSlot
from bec_widgets.utils.name_utils import pascal_to_title
from bec_widgets.utils.rpc_register import RPCRegister
from bec_widgets.utils.rpc_widget_handler import widget_handler

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea

logger = bec_logger.logger

PlaceholderState = Literal["waiting", "loading", "failed"]

#: Pause between two widgets in milliseconds, long enough for the screen to show the last one.
STEP_INTERVAL_MS = 15


class DockPlaceholder(QWidget):
    """
    Stands in a dock for a widget of the profile that is not built yet.

    It knows the class and the object name of that widget, so a profile saved in the meantime
    still lists it.

    Args:
        widget_class(str): Class name of the widget to build.
        object_name(str): Object name of the widget to build.
        parent(QWidget | None): Parent widget.
    """

    load_requested = Signal(str)

    _STATE_TEXT = {"waiting": "Waiting", "loading": "Loading…", "failed": "Could not be loaded"}
    _ICON_SIZE = 32

    def __init__(self, widget_class: str, object_name: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.profile_widget_class = widget_class
        self.state: PlaceholderState = "waiting"
        # Read by the dock area for the icon on the dock tab
        self.ICON_NAME = widget_icons.get(widget_class, "widgets")
        self.setObjectName(object_name)
        # Keeps the state manager from saving the placeholder instead of the widget
        self.setProperty("skip_settings", True)

        self._icon = QLabel(self)
        self._title = QLabel(pascal_to_title(widget_class), self)
        self._status = QLabel(self._STATE_TEXT["waiting"], self)
        self._status.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        self._status.setWordWrap(True)
        self._retry = QPushButton("Try again", self)
        self._retry.setProperty("variant", "outline")
        self._retry.clicked.connect(lambda: self.load_requested.emit(self.objectName()))
        self._retry.hide()

        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        layout.addStretch(1)
        for widget in (self._icon, self._title, self._status):
            widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
            # Never wider than the dock of the finished widget
            widget.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            layout.addWidget(widget)
        layout.addWidget(self._retry, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch(1)
        self._draw_icon()
        theme = getattr(QApplication.instance(), "theme", None)
        if theme is not None:
            SafeConnect(self, theme.theme_changed, self._update_theme)

    @SafeSlot(str)
    def _update_theme(self, _theme: str) -> None:
        self._draw_icon()

    def event(self, event: QEvent) -> bool:
        """Draw the icon again for another screen."""
        if event.type() in DPR_EVENTS:
            self._draw_icon()
        return super().event(event)

    def _draw_icon(self) -> None:
        color = theme_colors()["muted"]
        self._icon.setPixmap(crisp_pixmap(self.ICON_NAME, self._ICON_SIZE, color, widget=self))

    def set_state(self, state: PlaceholderState, message: str = "") -> None:
        """
        Show what happens with the widget.

        Args:
            state(PlaceholderState): The new state.
            message(str): Why the widget could not be built, shown in the failed state.
        """
        self.state = state
        text = self._STATE_TEXT[state]
        self._status.setText(f"{text}: {message}" if message else text)
        self._retry.setVisible(state == "failed")


class ProfileLoadJob(QObject):
    """
    Fills an empty dock area with the docks of a profile.

    Args:
        area(BECDockArea): The dock area; it must not have any docks.
        settings(QSettings): The profile.
        items(list[dict[str, Any]]): The docks of the profile, from `read_manifest`.
        state_keys(dict[str, str]): Settings keys of the layout, for `load_from_settings`.
    """

    finished = Signal()

    def __init__(
        self,
        area: BECDockArea,
        settings: QSettings,
        items: list[dict[str, Any]],
        state_keys: dict[str, str],
    ):
        super().__init__(area)
        self.settings = settings
        self._area = area
        self._items = items
        self._state_keys = state_keys
        self._queue: list[str] = []
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(STEP_INTERVAL_MS)
        self._timer.timeout.connect(self._step)

    @property
    def is_running(self) -> bool:
        """Whether docks are still being filled in the background."""
        return self._timer.isActive()

    def build_layout(self) -> None:
        """Create a dock with a placeholder for every widget and restore the saved layout."""
        area = self._area
        with area.dock_batch():
            for item in self._items:
                name = item["object_name"]
                if name in area.dock_map():
                    continue
                placeholder = DockPlaceholder(item["widget_class"], name, parent=area)
                placeholder.load_requested.connect(self.fill)
                floating_state = None
                if item["floating"]:
                    floating_state = {
                        "relative": item["floating_relative"],
                        "absolute": item["floating_absolute"],
                        "screen_name": item["floating_screen"],
                    }
                area._make_dock(
                    placeholder,
                    closable=item["closable"],
                    floatable=item["floatable"],
                    movable=item["movable"],
                    start_floating=item["floating"],
                    floating_state=floating_state,
                )
            area.load_from_settings(self.settings, keys=self._state_keys)
        # The placeholders are skipped, so this restores the dock area itself
        area.state_manager.load_state(settings=self.settings)
        # Docks in view first, then hidden tabs and closed docks
        docks = area.dock_map()
        self._queue = sorted(
            (item["object_name"] for item in self._items),
            key=lambda name: docks[name].isClosed() or not docks[name].isCurrentTab(),
        )

    def start(self) -> None:
        """Fill the docks in the background, one at a time."""
        self._announce_next()
        self._timer.start()

    def run_to_completion(self) -> None:
        """Fill all remaining docks before returning."""
        self._timer.stop()
        with RPCRegister.delayed_broadcast():
            while self._queue:
                self.fill(self._queue[0])
        self.finished.emit()

    def cancel(self) -> None:
        """Stop filling docks. Call this before the docks are removed."""
        self._timer.stop()
        self._queue.clear()

    def pending_names(self) -> set[str]:
        """Return the names of the docks that hold no widget yet."""
        return {
            name
            for name, dock in self._area.dock_map().items()
            if isinstance(dock.widget(), DockPlaceholder)
        }

    def fill(self, name: str) -> None:
        """
        Build the widget of a dock and put it in the place of its placeholder.

        Args:
            name(str): Object name of the dock.
        """
        if name in self._queue:
            self._queue.remove(name)
        placeholder = self._placeholder(name)
        if placeholder is None:  # the user closed the dock in the meantime
            return
        placeholder.set_state("loading")
        try:
            widget = widget_handler.create_widget(
                widget_type=placeholder.profile_widget_class, parent=self._area
            )
        except Exception as exc:  # pylint: disable=broad-exception-caught
            # One broken widget must not take the rest of the profile with it
            logger.exception(f"Could not create {placeholder.profile_widget_class} '{name}'")
            placeholder.set_state("failed", str(exc) or type(exc).__name__)
            return
        widget.setObjectName(name)
        self._area._replace_dock_widget(self._area.dock_map()[name], widget)
        try:
            self._area.state_manager.load_widget_state(widget, self.settings)
        except Exception:  # pylint: disable=broad-exception-caught
            # The widget works with its defaults, and the docks after it still have to be filled
            logger.exception(f"Could not restore the settings of '{name}'")

    def _placeholder(self, name: str) -> DockPlaceholder | None:
        dock = self._area.dock_map().get(name)
        widget = dock.widget() if dock is not None and isValid(dock) else None
        return widget if isinstance(widget, DockPlaceholder) else None

    def _announce_next(self) -> None:
        """Mark the next dock as loading, so this is on screen while its widget is built."""
        placeholder = self._placeholder(self._queue[0]) if self._queue else None
        if placeholder is not None:
            placeholder.set_state("loading")

    def _step(self) -> None:
        if self._queue:
            with RPCRegister.delayed_broadcast():
                self.fill(self._queue[0])
        if self._queue:
            self._announce_next()
            self._timer.start()
        else:
            self.finished.emit()
