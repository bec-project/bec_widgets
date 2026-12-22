"""Qt model of one positioner, fed by the DataAPI: what every view of the positioner grid shows."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, Sequence

import shiboken6
from bec_lib.callback_handler import EventType
from bec_lib.data_api import SubscriptionUpdate
from bec_lib.device import Positioner
from bec_lib.endpoints import MessageEndpoints
from bec_lib.messages import VariableMessage
from qtpy.QtCore import QObject, QTimer, Signal

if TYPE_CHECKING:  # pragma: no cover
    from bec_lib.client import BECClient
    from bec_lib.devicemanager import DeviceContainer

    from bec_widgets.utils.bec_dispatcher import BECDispatcher
    from bec_widgets.utils.qt_data_subscription import QtDataSubscription

#: Signal roles of a positioner, by the name of the ophyd component that plays them.
_ROLES = ("setpoint", "user_setpoint", "motor_done_move", "motor_is_moving")
#: Integer digits assumed for the column width of a device without limits.
_UNBOUNDED_DIGITS = 4
#: How long a requested target is shown when the motor does not start moving.
_REQUEST_TIMEOUT_MS = 5000


class PositionerModel(QObject):
    """
    State and commands of one positioner.

    The readback, setpoint and moving flag come from a scan-less DataAPI subscription
    (``scan=None``, last value only), the limits from their own endpoint, units and precision from
    the device config.
    Views only read the attributes below and connect to :attr:`changed` and, when the model can
    switch to another device (:meth:`set_device`), to :attr:`device_changed`.
    """

    #: Emitted on the Qt thread whenever a value the views show changed.
    changed = Signal()
    #: Emitted after :meth:`set_device`, once name, units, limits and step are those of the device.
    device_changed = Signal()
    #: Emitted when the config of the device shown changed: units, precision or limits.
    config_changed = Signal()
    #: Emitted with the step size whenever it changes.
    step_changed = Signal(float)
    #: Emitted with every readback that arrives.
    position_update = Signal(float)

    def __init__(
        self,
        client: BECClient,
        dispatcher: BECDispatcher,
        name: str = "",
        parent: QObject | None = None,
    ):
        """
        Args:
            client (BECClient): The widget's BEC client.
            dispatcher (BECDispatcher): Holds the DataAPI subscription; :meth:`close` ends it.
            name (str): Device name; it must be a positioner of the current session. Empty for a
                model that gets its device later.
            parent (QObject | None): Qt parent.
        """
        super().__init__(parent)
        self.client = client
        self._dispatcher = dispatcher
        # Target of the last move request: shown at once, before the scan server answers.
        self.requested: float | None = None
        self._relative_request = False
        # the setpoint shows that the motor has taken the request; only a motion after that is its own
        self._request_taken = False
        self._seen_moving = False
        # A stopped motor may keep the setpoint it did not reach: no step may start from that one.
        self._abandoned_setpoint: float | None = None
        self._request_timer = QTimer(self)
        self._request_timer.setSingleShot(True)
        self._request_timer.setInterval(_REQUEST_TIMEOUT_MS)
        self._request_timer.timeout.connect(self._drop_request)
        self._subscription: QtDataSubscription | None = None
        self._entries: list[str] = []
        self._watcher: SessionWatcher | None = None
        self._load(name)

    def set_device(self, name: str) -> None:
        """
        Show another device, or none.

        Args:
            name (str): Device name; it must be a positioner of the current session, or empty.
        """
        if name == self.name:
            return
        self.close()
        self._load(name)
        self.device_changed.emit()
        self.changed.emit()

    def _load(self, name: str) -> None:
        """Take name, units, limits and step from the device and subscribe to its signals."""
        self.name = name
        self.device = self.client.device_manager.devices[name] if name else None
        self.value: float | None = None
        self.setpoint: float | None = None
        self.moving = False
        self.requested = None
        self._abandoned_setpoint = None
        self._request_timer.stop()
        self.units = device_units(self.device) if self.device is not None else ""
        self.precision = self._read_precision()
        self._set_limits(self.device.limits if self.device is not None else None)
        self._step = 10.0 ** -min(self.precision, 6) * 10
        self._roles = self._read_roles()
        if self.device is None:
            return
        self._dispatcher.connect_slot(self._on_stop, MessageEndpoints.stop_devices())
        self._dispatcher.connect_slot(self._on_limits, MessageEndpoints.device_limits(name))
        self._watcher = SessionWatcher(self.client, self)
        self._watcher.devices_changed.connect(self._refresh_config)
        self._subscribe()

    def _subscribe(self) -> None:
        """Follow the readback, setpoint and moving flag of the device."""
        self._dispatcher.disconnect_data_subscription(self._subscription)
        self._subscription = None
        self._entries = list(dict.fromkeys([*self.device._hints, *self._roles.values()]))
        if self._entries:
            self._subscription = self._dispatcher.connect_data_subscription(
                self._on_update,
                sources=[(self.name, entry) for entry in self._entries],
                scan=None,
                max_buffer_size=1,
            )

    def _refresh_config(self) -> None:
        """Take over a changed config of the device; what the user set or typed stays."""
        if self.name not in self.client.device_manager.devices:
            self.config_changed.emit()  # it left the session: keep what is known of it
            self.changed.emit()
            return
        self.device = self.client.device_manager.devices[self.name]
        self.units = device_units(self.device)
        precision = self._read_precision()
        if precision != self.precision:
            self.precision = precision
            self.step = 10.0 ** -min(precision, 6) * 10
        self._set_limits(self.device.limits)
        self._roles = self._read_roles()
        if self._entries != list(dict.fromkeys([*self.device._hints, *self._roles.values()])):
            self._subscribe()
        self.config_changed.emit()
        self.changed.emit()

    # --- device config ---------------------------------------------------------------------
    def _read_precision(self) -> int:
        try:
            return max(0, int(getattr(self.device, "precision", 3)))
        except (TypeError, ValueError):
            return 3

    def _set_limits(self, limits: Sequence[float] | None) -> None:
        """Take over the limits; two equal ones (or None) stand for a device without limits."""
        self.low, self.high = sorted(float(limit) for limit in limits or (0, 0))
        self.has_limits = self.low != self.high

    def _on_limits(self, content: dict, _metadata: dict) -> None:
        """The limits of the device changed, in BEC or on the hardware."""
        old = self.low, self.high
        signals = content["signals"]
        self._set_limits([signals.get(end, {}).get("value", 0) for end in ("low", "high")])
        if old != (self.low, self.high):
            self.config_changed.emit()
            self.changed.emit()

    def _read_roles(self) -> dict[str, str]:
        roles = {}
        if self.device is None:
            return roles
        # pylint: disable=protected-access
        for component, info in self.device._info.get("signals", {}).items():
            role = info.get("component_name", component)
            if role in _ROLES and info.get("obj_name"):
                roles[role] = info["obj_name"]
        return roles

    # --- DataAPI -----------------------------------------------------------------------------
    def _on_update(self, update: SubscriptionUpdate) -> None:
        latest = {
            entry: source.values[-1]
            for (device, entry), source in update.sources.items()
            if device == self.name and len(source.values)
        }
        if not latest:
            return
        hints = self.device._hints  # pylint: disable=protected-access
        if len(hints) == 1 and hints[0] in latest:
            self.value = float(latest[hints[0]])
            self.position_update.emit(self.value)
        for role in ("setpoint", "user_setpoint"):
            entry = self._roles.get(role)
            if entry in latest:
                self._take_setpoint(float(latest[entry]))
                break
        if self._roles.get("motor_done_move") in latest:
            self.moving = not bool(latest[self._roles["motor_done_move"]])
        elif self._roles.get("motor_is_moving") in latest:
            self.moving = bool(latest[self._roles["motor_is_moving"]])
        if self.moving:
            self._seen_moving = True
        elif self._seen_moving and (self._request_taken or not self._has_setpoint()):
            self._drop_request()
            return
        self.changed.emit()

    def _has_setpoint(self) -> bool:
        return "setpoint" in self._roles or "user_setpoint" in self._roles

    def _take_setpoint(self, setpoint: float) -> None:
        """Store the setpoint and note whether it is the one of the last request."""
        changed = setpoint != self.setpoint
        self.setpoint = setpoint
        if changed:
            self._abandoned_setpoint = None
        if self.requested is None or self._request_taken:
            return
        tolerance = 0.5 * 10.0**-self.precision
        if math.isclose(setpoint, self.requested, abs_tol=tolerance) or (
            changed and self._relative_request
        ):
            self.requested = setpoint
            self._abandoned_setpoint = None
            self._request_taken = True
            self._seen_moving = self.moving

    def _request(self, target: float, relative: bool) -> None:
        """Show ``target`` at once and wait for the motor to take it."""
        self.requested = target
        self._relative_request = relative
        self._request_taken = False
        self._seen_moving = False
        self._request_timer.start()
        self.changed.emit()

    def _on_stop(self, content: dict, _metadata: dict) -> None:
        """Devices were stopped, from here or from anywhere else (None: all of them)."""
        names = content.get("value")
        if names is None or self.name in names:
            self._abandon()

    def _abandon(self) -> None:
        self._abandoned_setpoint = self.setpoint
        self._drop_request()

    def _drop_request(self) -> None:
        self.requested = None
        self._seen_moving = False
        self._request_timer.stop()
        self.changed.emit()

    # --- what the views read -----------------------------------------------------------------
    @property
    def unavailable(self) -> str:
        """Why the device takes no moves, in one or two words; empty if it does."""
        if self.device is None:
            return "No positioner"
        if self.name not in self.client.device_manager.devices:
            return "Not loaded"
        if not getattr(self.device, "enabled", True):
            return "Disabled"
        if getattr(self.device, "read_only", False):
            return "Read-only"
        return ""

    @property
    def step(self) -> float:
        """Step size of the arrows, shared by every view of the device."""
        return self._step

    @step.setter
    def step(self, value: float):
        if value != self._step:
            self._step = value
            self.step_changed.emit(value)

    @property
    def target(self) -> float | None:
        """Where the motor is heading: the last request, else its setpoint while it moves."""
        if self.requested is not None:
            return self.requested
        return self._current_setpoint() if self.moving else None

    def _current_setpoint(self) -> float | None:
        """The setpoint, unless the motor was stopped on the way to it."""
        return None if self.setpoint == self._abandoned_setpoint else self.setpoint

    @property
    def at_limit(self) -> bool:
        if not self.has_limits or self.value is None:
            return False
        tolerance = 10.0**-self.precision
        return self.value <= self.low + tolerance or self.value >= self.high - tolerance

    def within_limits(self, position: float) -> bool:
        """Whether ``position`` is one the device may be sent to."""
        return not self.has_limits or self.low <= position <= self.high

    def limits_text(self) -> str:
        """The limits with their units, or an empty text for a device without limits."""
        if not self.has_limits:
            return ""
        return f"{self.fmt(self.low)} … {self.fmt(self.high)} {self.units}".rstrip()

    def fmt(self, value: float | None = None) -> str:
        """Format ``value`` (default: the readback) with the device precision."""
        value = self.value if value is None else value
        return "–" if value is None else f"{value:.{self.precision}f}"

    def fraction(self, value: float | None = None) -> float:
        """Position of ``value`` between the limits, 0..1 (0.5 without limits or data)."""
        value = self.value if value is None else value
        if not self.has_limits or value is None:
            return 0.5
        return min(1.0, max(0.0, (value - self.low) / (self.high - self.low)))

    def widest_text(self) -> str:
        """The longest readback this device can show, for column widths."""
        if self.has_limits:
            return max(self.fmt(self.low), self.fmt(self.high), key=len)
        return self.fmt(-(10.0**_UNBOUNDED_DIGITS) + 1)

    # --- commands ----------------------------------------------------------------------------
    def move_to(self, target: float) -> None:
        """Absolute move through the scan server."""
        if self.device is None:
            return
        self._request(float(target), relative=False)
        self.client.scans.mv(self.device, float(target), relative=False)

    def tweak(self, sign: int, step: float | None = None) -> None:
        """
        Move by one step from where the motor is heading.

        The base is the pending request, else the subscribed setpoint, so quick clicks add up
        without a blocking device read on the GUI thread. Without a setpoint, or after a stop
        on the way to it, the move is relative to the position.
        """
        distance = sign * (self.step if step is None else step)
        base = self._step_base()
        if base is None:
            self.move_by(distance)
            return
        target = base + distance
        if self.has_limits and self.can_move_by(distance):
            # a sum such as 9.99 + 0.01 may end a rounding error past the limit
            target = min(max(target, self.low), self.high)
        self.move_to(target)

    def _step_base(self) -> float | None:
        """Where the next step starts: the last request, else the setpoint if it still counts."""
        return self.requested if self.requested is not None else self._current_setpoint()

    def can_move_by(self, distance: float) -> bool:
        """Whether a step of ``distance`` from where the motor is heading stays in the limits."""
        return not self.unavailable and self._limit_in_the_way(distance) is None

    def _limit_in_the_way(self, distance: float) -> float | None:
        """The limit that a step of ``distance`` would end beyond, or None."""
        base = self._step_base()
        base = self.value if base is None else base
        if base is None or not self.has_limits:
            return None
        tolerance = 0.5 * 10.0**-self.precision
        if base + distance > self.high + tolerance:
            return self.high
        if base + distance < self.low - tolerance:
            return self.low
        return None

    def step_text(self, distance: float) -> str:
        """What a step of ``distance`` does: its size, or what is in the way."""
        if self.unavailable:
            return self.unavailable
        limit = self._limit_in_the_way(distance)
        if limit is None:
            return f"{distance:+g} {self.units}".rstrip()
        return f"Limit at {self.fmt(limit)} {self.units}".rstrip()

    def move_by(self, distance: float) -> None:
        """Move relative to the position the motor has when the scan server starts the move."""
        if self.device is None:
            return
        if self.value is not None:
            self._request(self.value + distance, relative=True)
        self.client.scans.mv(self.device, distance, relative=True)

    def stop(self) -> None:
        """Stop this device (the scan queue is left alone)."""
        if self.device is None:
            return
        self._abandon()
        self.client.connector.send(
            MessageEndpoints.stop_devices(), VariableMessage(value=[self.name])
        )

    def close(self) -> None:
        """Close the DataAPI subscription and stop what waits on it (idempotent)."""
        self._dispatcher.disconnect_data_subscription(self._subscription)
        self._subscription = None
        self._dispatcher.disconnect_slot(self._on_stop)
        self._dispatcher.disconnect_slot(self._on_limits)
        if self._watcher is not None:
            self._watcher.close()
            self._watcher.deleteLater()
            self._watcher = None
        self._request_timer.stop()
        if self.moving or self.requested is not None:
            # nothing reports the end of the move any more: the views stop showing one
            self.moving = False
            self.requested = None
            self._seen_moving = False
            self.changed.emit()


class SessionWatcher(QObject):
    """Tells the Qt thread when the devices of the session or their config changed."""

    #: Emitted on the Qt thread after devices were added, removed, reloaded or reconfigured, or
    #: became enabled, disabled, writable or read-only.
    devices_changed = Signal()

    def __init__(self, client: BECClient, parent: QObject | None = None):
        """
        Args:
            client (BECClient): The widget's BEC client.
            parent (QObject | None): Qt parent.
        """
        super().__init__(parent)
        self._client = client
        self._callback_id = client.callbacks.register(EventType.DEVICE_UPDATE, self._on_update)

    def _on_update(self, action: str, content: dict) -> None:
        # called from a thread of the client; the signal brings it to the Qt thread
        if self._callback_id is None or not shiboken6.isValid(self):
            return
        if action in ("add", "remove", "reload") or any(
            key in changes
            for changes in content.values()
            for key in ("deviceConfig", "enabled", "readOnly")
        ):
            self.devices_changed.emit()

    def close(self) -> None:
        """Stop listening (idempotent)."""
        if self._callback_id is not None:
            callback_id, self._callback_id = self._callback_id, None
            self._client.callbacks.remove(callback_id)


def is_positioner(devices: DeviceContainer, name: str) -> bool:
    """Whether ``name`` is a positioner of the session."""
    return name in devices and isinstance(devices[name], Positioner)


def enabled_positioners(devices: DeviceContainer) -> list[str]:
    """Sorted names of the enabled positioners of the session."""
    return [
        name for name in sorted(devices) if is_positioner(devices, name) and devices[name].enabled
    ]


def device_units(device: Positioner) -> str:
    """The engineering units of a positioner; empty if it has none."""
    units = device.egu()
    return "" if units in (None, "None") else str(units)


def describe_device(device: Positioner) -> str:
    """Limits and units of a positioner in one line. Reads the limits from Redis."""
    units = device_units(device)
    low, high = sorted(device.limits or (0, 0))
    return units if low == high else f"{low:g} … {high:g} {units}".rstrip()


def stop_devices(client: BECClient, names: list[str]) -> None:
    """Stop several devices with one message."""
    if names:
        client.connector.send(MessageEndpoints.stop_devices(), VariableMessage(value=list(names)))
