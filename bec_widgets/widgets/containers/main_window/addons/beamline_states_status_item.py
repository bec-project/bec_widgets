"""
The beamline states pill for the main window status bar: whether the scan interlock is armed or
tripped and how many states are invalid or in warning.
"""

from __future__ import annotations

from typing import Callable

from bec_lib.endpoints import MessageEndpoints
from bec_lib.logger import bec_logger
from qtpy.QtCore import QObject, QSettings, QThreadPool, Signal
from qtpy.QtWidgets import QWidget

from bec_widgets.utils.bec_connector import Worker
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.widgets.containers.main_window.addons.status_pill import (
    PillStyle,
    StatusPillItem,
    ToolIndicator,
    ToolSeverity,
)

logger = bec_logger.logger

SETTINGS_PREFIX = "beamline_states_status"


def states_indicator(
    states: dict[str, str], watched: dict[str, list[str]], armed: bool
) -> ToolIndicator:
    """
    The pill indicator for the beamline states.

    Args:
        states(dict[str, str]): State name -> status (valid, warning, invalid, unknown).
        watched(dict[str, list[str]]): States of the scan interlock -> the statuses it accepts.
        armed(bool): Whether the scan interlock is on.
    """
    if not states:
        return ToolIndicator(summary="No beamline states", tooltip="No beamline states")
    blocking = [
        name for name, ok in watched.items() if armed and name in states and states[name] not in ok
    ]
    invalid = [name for name, status in states.items() if status == "invalid"]
    warning = [name for name, status in states.items() if status == "warning"]
    lines = []
    if blocking:
        lines.append(f"Scans blocked by {', '.join(blocking)}")
    elif armed:
        lines.append("Scan interlock armed, scans can run")
    if invalid:
        lines.append(f"Invalid: {', '.join(invalid)}")
    if warning:
        lines.append(f"Warning: {', '.join(warning)}")
    if not invalid and not warning:
        # a state is unknown until its first reading
        valid = sum(status == "valid" for status in states.values())
        lines.append(f"{valid} of {len(states)} states valid")
    severity = ToolSeverity.OK
    if blocking or invalid:
        severity = ToolSeverity.CRITICAL
    elif warning:
        severity = ToolSeverity.WARNING
    elif "valid" not in states.values():
        severity = ToolSeverity.INFO
    badge = f"{len(invalid)} invalid" if invalid else None
    if badge is None and warning:
        badge = f"{len(warning)} warning" + ("s" if len(warning) > 1 else "")
    return ToolIndicator(
        severity=severity,
        summary=lines[0],
        badge=badge,
        attention=bool(invalid),
        tooltip="\n".join(lines),
    )


class _StatesRead(QObject):
    """Carries what was read in the background to the GUI thread."""

    done = Signal(int, object)


def _read_states(connector, interlock, names: list[str] | None, number: int, result) -> None:
    """
    Read the interlock table and the last status of the states; runs in the thread pool and
    touches no widget.

    Args:
        names(list[str] | None): The states to read; None reads the available ones first.
        number(int): Number of the read; a newer one replaces it.
    """
    data = {"names": names, "statuses": {}, "watched": None}
    try:
        if names is None:
            msg = connector.get_last(MessageEndpoints.available_beamline_states(), key="data")
            data["names"] = [state.name for state in msg.states] if msg is not None else []
        for name in data["names"]:
            msg = connector.get_last(MessageEndpoints.beamline_state(name), key="data")
            if msg is not None:
                data["statuses"][name] = str(msg.status).lower()
        data["watched"] = dict(interlock.states_watched)
    except Exception as exc:  # pylint: disable=broad-except
        logger.warning(f"Could not read the beamline states for the status bar: {exc}")
    try:
        result.done.emit(number, data)
    except RuntimeError:
        pass  # the pill was deleted meanwhile


class BeamlineStatesStatusItem(StatusPillItem):
    """
    Status-bar pill with the beamline states: a shield that is red while a state is invalid or
    the scan interlock blocks scans, and the number of states that are invalid or in warning.
    """

    PILL_STYLE = PillStyle.ICON
    DOCK_WIDGET = "BeamlineStateManager"

    interlock_enabled_changed = Signal(bool)

    def __init__(
        self,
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
        self._names: list[str] = []
        self._statuses: dict[str, str] = {}
        self._watched: dict[str, list[str]] = {}
        self._interlock = self.client.builtin_actors.scan_interlock
        self._armed = False
        self._read_number = 0
        self._closed = False
        self._read = _StatesRead()
        self._read.done.connect(self._on_read)

        self.bec_dispatcher.connect_slot(
            self.on_available_states, MessageEndpoints.available_beamline_states()
        )
        self.bec_dispatcher.connect_slot(
            self.on_interlock_table,
            MessageEndpoints.builtin_actor_update_notif("ScanInterlockActor"),
        )
        self.interlock_enabled_changed.connect(self._on_interlock_enabled)
        self._enabled_config = getattr(self._interlock, "_enabled", None)
        if self._enabled_config is not None and hasattr(self._enabled_config, "subscribe"):
            self._armed = self._enabled_config.value is True
            self._enabled_config.subscribe(self._on_interlock_enabled_stream)
        self.apply_sizes()
        self._update_indicator()
        self._start_read(None)

    ################################################################################
    # Data
    ################################################################################

    def _start_read(self, names: list[str] | None) -> None:
        self._read_number += 1
        worker = Worker(
            _read_states,
            self.client.connector,
            self._interlock,
            names,
            self._read_number,
            self._read,
        )
        QThreadPool.globalInstance().start(worker)

    @SafeSlot(int, object)
    def _on_read(self, number: int, data: dict) -> None:
        if self._closed or number != self._read_number:
            return  # closed, or a newer read is on its way
        if data["names"] is not None:
            self._set_names(data["names"])
        # what arrived live since is newer than the stored status
        self._statuses = {**data["statuses"], **self._statuses}
        if data["watched"] is not None:
            self._watched = data["watched"]
        self._update_indicator()

    def _set_names(self, names: list[str]) -> None:
        for name in set(self._names) - set(names):
            self.bec_dispatcher.disconnect_slot(
                self.on_state, MessageEndpoints.beamline_state(name)
            )
            self._statuses.pop(name, None)
        for name in names:
            if name not in self._names:
                self.bec_dispatcher.connect_slot(
                    self.on_state, MessageEndpoints.beamline_state(name)
                )
        self._names = list(names)

    @SafeSlot(dict, dict)
    def on_available_states(self, content: dict, _metadata: dict) -> None:
        """Follow the states that were added or removed."""
        self._set_names([state.name for state in content.get("states", [])])
        self._update_indicator()
        self._start_read(self._names)

    @SafeSlot(dict, dict)
    def on_interlock_table(self, _content: dict, _metadata: dict) -> None:
        """Read again which states the scan interlock watches."""
        self._start_read(self._names)

    @SafeSlot(dict, dict)
    def on_state(self, content: dict, _metadata: dict) -> None:
        """Take over the new status of one state."""
        name = content.get("name")
        if name in self._names:
            self._statuses[name] = str(content.get("status", "unknown")).lower()
            self._update_indicator()

    def _on_interlock_enabled_stream(self, enabled: bool) -> None:
        """Runs in the connector thread: only passes the value on to the GUI thread."""
        self.interlock_enabled_changed.emit(bool(enabled))

    @SafeSlot(bool)
    def _on_interlock_enabled(self, enabled: bool) -> None:
        self._armed = enabled
        self._update_indicator()

    ################################################################################
    # Pill
    ################################################################################

    def _update_indicator(self) -> None:
        states = {name: self._statuses.get(name, "unknown") for name in self._names}
        self.set_indicator(states_indicator(states, self._watched, self._armed))

    def pill_text(self) -> str:
        """The label; the details are in the badge and the tooltip."""
        return "States"

    def pill_icon(self) -> tuple[str, str, bool]:
        """A shield in the colour of the severity."""
        return {
            ToolSeverity.OK: ("verified_user", "ok", False),
            ToolSeverity.WARNING: ("shield", "warn", False),
            ToolSeverity.CRITICAL: ("gpp_bad", "bad", False),
        }.get(self.indicator.severity, ("shield", "muted", False))

    def cleanup(self):
        """Unsubscribe from the interlock; the dispatcher slots go with the widget."""
        self._closed = True
        if self._enabled_config is not None:
            self._enabled_config.unsubscribe(self._on_interlock_enabled_stream)
            self._enabled_config = None
        super().cleanup()
