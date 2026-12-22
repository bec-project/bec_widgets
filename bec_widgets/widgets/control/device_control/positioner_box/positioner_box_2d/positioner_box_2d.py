"""Module for a PositionerBox2D widget to control two positioner devices."""

from __future__ import annotations

from typing import Literal

from bec_lib.device import Positioner
from bec_lib.logger import bec_logger
from bec_qthemes import theme_icon
from qtpy.QtCore import QSize, Qt, Signal
from qtpy.QtWidgets import (
    QBoxLayout,
    QGridLayout,
    QHBoxLayout,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.widgets.control.device_control.positioner_grid.parts import (
    DimLabel,
    PositionBar,
    PositionerCombo,
    StopButton,
)
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_grid import MARGIN
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_model import (
    PositionerModel,
    SessionWatcher,
    enabled_positioners,
    is_positioner,
    stop_devices,
)
from bec_widgets.widgets.control.device_control.positioner_grid.views import CardView

logger = bec_logger.logger

DeviceId = Literal["horizontal", "vertical"]


class _AxisBox(CardView):
    """The grid's positioner box for one axis: its position bar, moves and Stop are in the pad."""

    def __init__(self, motor: PositionerModel, axis: DeviceId, parent=None):
        """
        Args:
            motor (PositionerModel): The positioner of the axis.
            axis (DeviceId): "horizontal" or "vertical".
            parent (QWidget | None): Parent widget.
        """
        self.axis = axis
        self.selectable = True
        super().__init__(motor, parent)
        motor.device_changed.connect(self.close_selection)
        self.close_selection()

    def _finish_header(self, header):
        self.combo = PositionerCombo(f"{self.axis.capitalize()}…", self)
        self.combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.combo.setMinimumWidth(80)
        self.combo.cancelled.connect(self.close_selection)
        header.addWidget(self.combo, 1)
        header.addStretch(0)
        self.arrow = DimLabel("↔" if self.axis == "horizontal" else "↕", self)
        header.addWidget(self.arrow)
        self.change = QToolButton(self)
        self.change.setIcon(theme_icon("edit_note"))
        self.change.setAutoRaise(True)
        self.change.setFixedSize(24, 24)
        self.change.setToolTip("Change device")
        self.change.setAccessibleName(f"Change the {self.axis} device")
        self.change.clicked.connect(self.open_selection)
        header.addWidget(self.change)

    def _make_bar(self, lay):
        return PositionBar(self.motor, self.parentWidget(), vertical=self.axis == "vertical")

    def _add_controls(self, lay):
        row = QHBoxLayout()
        row.setSpacing(6)
        row.addWidget(DimLabel("Step", self))
        row.addWidget(self.step, 1)
        lay.addLayout(row)

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self.bar.set_show_limits(False)
        # without the bar and Stop of a grid box, the readback can take the free middle
        lay = self.layout()
        margins = lay.contentsMargins()
        width = self.width() - margins.left() - margins.right()
        free = self.height() - lay.minimumSize().height() + self.readback.minimumSizeHint().height()
        size = self.readback.fit_point_size(0.9 * width, 0.7 * free, low=13, high=160)
        self.readback.set_point_size(size)

    def can_change_device(self) -> bool:
        """A double-click on the name opens the selection, unless it is hidden."""
        return self.selectable

    def request_change_device(self):
        """Called on a double-click on the name."""
        self.open_selection()

    @SafeSlot()
    def open_selection(self):
        """Put the positioner combobox in place of the name."""
        self._show_selection(True)
        self.combo.setFocus(Qt.FocusReason.PopupFocusReason)

    @SafeSlot()
    def close_selection(self):
        """Show the name again; without a device the combobox stays."""
        self._show_selection(self.motor.device is None)

    def _show_selection(self, show: bool):
        show = show and self.selectable
        self.combo.setVisible(show)
        self.name.setVisible(not show)
        self.arrow.setVisible(not show)
        self.units.setVisible(not show and bool(self.motor.units))
        self.change.setVisible(not show and self.selectable)


class PositionerBox2D(BECWidget, QWidget):
    """
    Two positioners, one per axis, moved with an arrow pad.

    Each axis has a positioner box (readback, target, step size); the pad between the position
    bars moves both: a double arrow by the step size, a single arrow by a tenth of it, and Stop in
    the middle stops the two. In a wide slot the boxes sit next to the pad instead of above it.
    """

    PLUGIN = True
    RPC = True
    ICON_NAME = "switch_right"
    USER_ACCESS = [
        "set_positioner_hor",
        "set_positioner_ver",
        "attach",
        "detach",
        "screenshot",
        "enable_controls_hor",
        "enable_controls_hor.setter",
        "enable_controls_ver",
        "enable_controls_ver.setter",
    ]

    device_changed_hor = Signal(str, str)
    device_changed_ver = Signal(str, str)
    # Signals emitted to inform listeners about a position update
    position_update_hor = Signal(float)
    position_update_ver = Signal(float)

    #: Pad buttons: name, icon, row and column, direction and fraction of the step size.
    _PAD = {
        "horizontal": (
            ("step_decrease", "keyboard_double_arrow_left", (2, 0), -1.0),
            ("tweak_decrease", "keyboard_arrow_left", (2, 1), -0.1),
            ("tweak_increase", "keyboard_arrow_right", (2, 3), 0.1),
            ("step_increase", "keyboard_double_arrow_right", (2, 4), 1.0),
        ),
        "vertical": (
            ("step_increase", "keyboard_double_arrow_up", (0, 2), 1.0),
            ("tweak_increase", "keyboard_arrow_up", (1, 2), 0.1),
            ("tweak_decrease", "keyboard_arrow_down", (3, 2), -0.1),
            ("step_decrease", "keyboard_double_arrow_down", (4, 2), -1.0),
        ),
    }

    def __init__(
        self,
        parent=None,
        device_hor: Positioner | str | None = None,
        device_ver: Positioner | str | None = None,
        **kwargs,
    ):
        """Initialize the PositionerBox2D widget.

        Args:
            parent: The parent widget.
            device_hor (Positioner | str): The first device to control - assigned the horizontal axis.
            device_ver (Positioner | str): The second device to control - assigned the vertical axis.
        """
        super().__init__(parent=parent, **kwargs)
        self.get_bec_shortcuts()
        self._hide_device_selection = False
        self._hide_device_boxes = False
        self._enabled: dict[DeviceId, bool] = {"horizontal": True, "vertical": True}
        self._buttons: dict[DeviceId, dict[str, QPushButton]] = {}

        self._motors: dict[DeviceId, PositionerModel] = {
            axis: PositionerModel(self.client, self.bec_dispatcher, parent=self)
            for axis in self._PAD
        }
        self._boxes: dict[DeviceId, _AxisBox] = {
            axis: _AxisBox(motor, axis, self) for axis, motor in self._motors.items()
        }
        self._motors["horizontal"].position_update.connect(self.position_update_hor)
        self._motors["vertical"].position_update.connect(self.position_update_ver)
        self._boxes["horizontal"].combo.picked.connect(self.set_positioner_hor)
        self._boxes["vertical"].combo.picked.connect(self.set_positioner_ver)

        self._box_area = QWidget(self)
        self._box_layout = QBoxLayout(QBoxLayout.Direction.LeftToRight, self._box_area)
        self._box_layout.setContentsMargins(0, 0, 0, 0)
        self._box_layout.setSpacing(8)
        for box in self._boxes.values():
            self._box_layout.addWidget(box)
        self._outer = QBoxLayout(QBoxLayout.Direction.TopToBottom, self)
        self._outer.setContentsMargins(*[MARGIN] * 4)
        self._outer.setSpacing(8)
        self._outer.addWidget(self._box_area, 2)
        self._outer.addWidget(self._make_pad(), 3)

        for axis, motor in self._motors.items():
            motor.changed.connect(lambda axis=axis: self._apply_controls_enabled(axis))
            motor.config_changed.connect(lambda axis=axis: self._apply_controls_enabled(axis))
            motor.step_changed.connect(lambda _, axis=axis: self._apply_controls_enabled(axis))
            self._apply_controls_enabled(axis)
        self._watcher = SessionWatcher(self.client, self)
        self._watcher.devices_changed.connect(self._update_choices)
        self._update_choices()
        self.set_positioner_hor(device_hor or "")
        self.set_positioner_ver(device_ver or "")

    # --- pad -----------------------------------------------------------------------------------
    def _make_pad(self) -> QWidget:
        pad = QWidget(self)
        self.stop_button = StopButton(None, pad, text="Stop")
        self.stop_button.setAccessibleName("Stop both positioners")
        self.stop_button.setMaximumHeight(64)
        self.stop_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.stop_button.clicked.connect(self.on_stop)
        cross = QGridLayout()
        cross.setSpacing(6)
        cross.addWidget(self.stop_button, 2, 2)
        for axis, buttons in self._PAD.items():
            self._buttons[axis] = {
                name: self._make_button(pad, axis, name, icon, fraction)
                for name, icon, _, fraction in buttons
            }
            for name, _, (row, column), _ in buttons:
                cross.addWidget(self._buttons[axis][name], row, column)
        for i in range(5):
            cross.setRowStretch(i, 1)
            cross.setColumnStretch(i, 1)
        row = QHBoxLayout()
        row.setSpacing(6)
        row.addWidget(self._boxes["vertical"].bar)
        row.addLayout(cross, 1)
        lay = QVBoxLayout(pad)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.addWidget(self._boxes["horizontal"].bar)
        lay.addLayout(row, 1)
        return pad

    def _make_button(
        self, pad: QWidget, axis: DeviceId, name: str, icon: str, fraction: float
    ) -> QPushButton:
        button = QPushButton(pad)
        button.setObjectName(f"{name}_{axis}")
        button.setIcon(theme_icon(icon))
        button.setIconSize(QSize(20, 20))
        button.setMinimumSize(32, 28)
        button.setMaximumHeight(64)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        size = "step" if abs(fraction) == 1 else "tenth of a step"
        button.setAccessibleName(f"{size}, {axis} {name.split('_')[1]}")
        button.clicked.connect(lambda: self._move(axis, fraction))
        return button

    def _move(self, axis: DeviceId, fraction: float) -> None:
        motor = self._motors[axis]
        motor.move_by(fraction * motor.step)

    def _apply_controls_enabled(self, axis: DeviceId):
        motor = self._motors[axis]
        for name, _, _, fraction in self._PAD[axis]:
            distance = fraction * motor.step
            button = self._buttons[axis][name]
            button.setEnabled(self._enabled[axis] and motor.can_move_by(distance))
            button.setToolTip(motor.step_text(distance))
        self.stop_button.setEnabled(any(motor.name for motor in self._motors.values()))

    # --- devices -------------------------------------------------------------------------------
    def _set_device(self, axis: DeviceId, value: str, changed) -> None:
        """Show ``value`` on ``axis``; refused when it is no positioner or on the other axis."""
        if not isinstance(value, str):
            return
        other = self._motors["vertical" if axis == "horizontal" else "horizontal"].name
        if value and (not is_positioner(self.dev, value) or value == other):
            logger.info(f"Device {value} cannot be the {axis} positioner")
            return
        motor = self._motors[axis]
        old_device = motor.name
        motor.set_device(value)
        self._apply_controls_enabled(axis)
        self._update_choices()
        changed.emit(old_device, value)

    @SafeSlot()
    def _update_choices(self):
        """Offer the positioners that neither axis shows."""
        shown = {motor.name for motor in self._motors.values()}
        names = [name for name in enabled_positioners(self.dev) if name not in shown]
        for box in self._boxes.values():
            box.combo.set_entries(names)

    @SafeProperty(str)
    def device_hor(self):
        """SafeProperty to set the device"""
        return self._motors["horizontal"].name

    @device_hor.setter
    def device_hor(self, value: str):
        """Setter, checks if device is a string"""
        self._set_device("horizontal", value, self.device_changed_hor)

    @SafeProperty(str)
    def device_ver(self):
        """SafeProperty to set the device"""
        return self._motors["vertical"].name

    @device_ver.setter
    def device_ver(self, value: str):
        """Setter, checks if device is a string"""
        self._set_device("vertical", value, self.device_changed_ver)

    @SafeSlot(str)
    def set_positioner_hor(self, positioner: str | Positioner):
        """Set the device

        Args:
            positioner (Positioner | str) : Positioner to set, accepts str or the device
        """
        if isinstance(positioner, Positioner):
            positioner = positioner.name
        self.device_hor = positioner

    @SafeSlot(str)
    def set_positioner_ver(self, positioner: str | Positioner):
        """Set the device

        Args:
            positioner (Positioner | str) : Positioner to set, accepts str or the device
        """
        if isinstance(positioner, Positioner):
            positioner = positioner.name
        self.device_ver = positioner

    @SafeSlot()
    def on_stop(self):
        """Stop both positioners with one message; the scan queue is left alone."""
        stop_devices(self.client, [motor.name for motor in self._motors.values() if motor.name])

    # --- options -------------------------------------------------------------------------------
    @SafeProperty(bool)
    def hide_device_selection(self):
        """Hide the device selection"""
        return self._hide_device_selection

    @hide_device_selection.setter
    def hide_device_selection(self, value: bool):
        """Set the device selection visibility"""
        self._hide_device_selection = value
        for box in self._boxes.values():
            box.selectable = not value
            box.close_selection()

    @SafeSlot(bool)
    def show_device_selection(self, value: bool):
        """Show the device selection

        Args:
            value (bool): Show the device selection
        """
        self.hide_device_selection = not value

    @SafeProperty(bool)
    def hide_device_boxes(self):
        """Hide the two positioner boxes, so that only the pad with its position bars is left"""
        return self._hide_device_boxes

    @hide_device_boxes.setter
    def hide_device_boxes(self, value: bool):
        """Set the visibility of the positioner boxes"""
        self._hide_device_boxes = value
        self._box_area.setVisible(not value)

    @SafeProperty(float)
    def step_size_hor(self):
        """Step size for tweak"""
        return self._boxes["horizontal"].step.value()

    @step_size_hor.setter
    def step_size_hor(self, val: float):
        """Step size for tweak"""
        self._boxes["horizontal"].step.setValue(val)

    @SafeProperty(float)
    def step_size_ver(self):
        """Step size for tweak"""
        return self._boxes["vertical"].step.value()

    @step_size_ver.setter
    def step_size_ver(self, val: float):
        """Step size for tweak"""
        self._boxes["vertical"].step.setValue(val)

    @SafeProperty(bool)
    def enable_controls_hor(self) -> bool:
        """Persisted switch for horizontal control buttons (tweak/step)."""
        return self._enabled["horizontal"]

    @enable_controls_hor.setter
    def enable_controls_hor(self, value: bool):
        self._enabled["horizontal"] = value
        self._apply_controls_enabled("horizontal")

    @SafeProperty(bool)
    def enable_controls_ver(self) -> bool:
        """Persisted switch for vertical control buttons (tweak/step)."""
        return self._enabled["vertical"]

    @enable_controls_ver.setter
    def enable_controls_ver(self, value: bool):
        self._enabled["vertical"] = value
        self._apply_controls_enabled("vertical")

    def _device_ui_components_hv(self, device: DeviceId) -> dict[str, QWidget]:
        """The widgets of one axis by name, for plugin widgets that show only some of them."""
        if device not in self._boxes:
            raise ValueError(f"Device {device} is not represented by this UI")
        box = self._boxes[device]
        return {
            "spinner": box.dot,
            "position_indicator": box.bar,
            "readback": box.readback,
            "setpoint": box.target,
            "step_size": box.step,
            "device_box": box,
            "stop": self.stop_button,
            "tweak_increase": self._buttons[device]["tweak_increase"],
            "tweak_decrease": self._buttons[device]["tweak_decrease"],
            "units": box.units,
        }

    # --- layout --------------------------------------------------------------------------------
    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        width, height = self.width(), self.height()
        wide = width >= 480 and width > 1.4 * height
        # wide: the boxes next to the pad, one above the other when the height allows it
        box_height = self._boxes["horizontal"].minimumSizeHint().height()
        # the spare height keeps the stacked boxes from holding the widget at their own minimum
        stacked = wide and height >= 2 * box_height + 4 * self._box_layout.spacing()
        self._box_layout.setDirection(
            QBoxLayout.Direction.TopToBottom if stacked else QBoxLayout.Direction.LeftToRight
        )
        self._outer.setDirection(
            QBoxLayout.Direction.LeftToRight if wide else QBoxLayout.Direction.TopToBottom
        )

    def cleanup(self):
        """Close the DataAPI subscriptions of both axes and stop following the session."""
        self._watcher.close()
        for motor in self._motors.values():
            motor.close()
        super().cleanup()


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtWidgets import QApplication  # pylint: disable=ungrouped-imports

    from bec_widgets.utils.colors import apply_theme

    app = QApplication(sys.argv)
    apply_theme("dark")
    widget = PositionerBox2D(device_hor="samx", device_ver="samy")

    widget.show()
    sys.exit(app.exec())
