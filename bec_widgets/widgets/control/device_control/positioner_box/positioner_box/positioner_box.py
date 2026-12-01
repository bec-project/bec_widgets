"""Module for a PositionerBox widget to control a positioner device."""

from __future__ import annotations

import os

from bec_lib.device import Positioner
from bec_lib.logger import bec_logger
from bec_material_icons import material_icon
from qtpy.QtCore import QEvent, Qt, Signal
from qtpy.QtGui import QDoubleValidator
from qtpy.QtWidgets import QDoubleSpinBox

from bec_widgets.utils.colors import apply_theme
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.utils.ui_loader import UILoader
from bec_widgets.widgets.control.device_control.positioner_box.positioner_box_base import (
    DeviceUpdateUIComponents,
    PositionerBoxBase,
)

logger = bec_logger.logger

MODULE_PATH = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))


class PositionerBox(PositionerBoxBase):
    """Simple Widget to control a positioner in box form"""

    ui_file = "positioner_box.ui"
    dimensions = (234, 224)

    PLUGIN = True
    RPC = True

    USER_ACCESS = ["set_positioner", "attach", "detach", "screenshot"]
    device_changed = Signal(str, str)
    # Signal emitted to inform listeners about a position update
    position_update = Signal(float)

    def __init__(self, parent=None, device: Positioner | str | None = None, **kwargs):
        """Initialize the PositionerBox widget.

        Args:
            parent: The parent widget.
            device (Positioner): The device to control.
        """
        super().__init__(parent=parent, **kwargs)

        self._device = ""
        self._limits = None
        self._hide_device_selection = False
        if self.current_path == "":
            self.current_path = os.path.dirname(__file__)

        self.init_ui()
        self.device = device

    def _fit_device_box(self) -> None:
        """Give the device box its designed size, grown to the size its content needs.

        The content needs more room when the group box style insets it further (a title inside
        the panel), when the platform's fields are taller or when a device widens the fields.
        """
        db = self.ui.device_box
        needed = db.minimumSizeHint()
        width = max(self.dimensions[1], needed.width())
        height = max(self.dimensions[0], needed.height())
        if (db.minimumWidth(), db.minimumHeight()) != (width, height) or db.maximumSize() != (
            db.minimumSize()
        ):
            db.setFixedSize(width, height)

    def eventFilter(self, watched, event):  # pylint: disable=invalid-name
        """Refit the device box whenever its layout changes (theme, fonts, device).

        Hidden widgets get no layout requests, so it also refits when the box is shown.
        """
        if watched is self.ui.device_box and event.type() in (
            QEvent.Type.LayoutRequest,
            QEvent.Type.Show,
        ):
            self._fit_device_box()
        return super().eventFilter(watched, event)

    def init_ui(self):
        """Init the ui"""
        self.device_changed.connect(self.on_device_change)

        self.ui = UILoader(self).loader(os.path.join(self.current_path, self.ui_file))

        self.main_layout.addWidget(self.ui)
        self.main_layout.setSpacing(0)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignHCenter)
        ui_min_size = self.ui.minimumSize()
        ui_min_hint = self.ui.minimumSizeHint()
        self.setMinimumSize(
            max(ui_min_size.width(), ui_min_hint.width()),
            max(ui_min_size.height(), ui_min_hint.height()),
        )

        # Fix the size of the device box, but never below what its content needs
        self._fit_device_box()
        self.ui.device_box.installEventFilter(self)

        self.ui.step_size.setStepType(QDoubleSpinBox.AdaptiveDecimalStepType)
        # the button stops the motor and leaves the scan queue alone
        self.ui.stop.device_stop = True
        self.ui.stop.button.clicked.connect(self.on_stop)
        self.ui.stop.setToolTip("Stop")
        self.ui.tweak_right.clicked.connect(self.on_tweak_right)
        self.ui.tweak_right.setToolTip("Tweak right")
        self.ui.tweak_left.clicked.connect(self.on_tweak_left)
        self.ui.tweak_left.setToolTip("Tweak left")
        self.ui.setpoint.returnPressed.connect(self.on_setpoint_change)

        self.setpoint_validator = QDoubleValidator()
        self.ui.setpoint.setValidator(self.setpoint_validator)
        self.ui.spinner_widget.start()
        self.ui.tool_button.clicked.connect(self._open_dialog_selection(self.set_positioner))
        icon = material_icon(icon_name="edit_note", size=(16, 16), convert_to_pixmap=False)
        self.ui.tool_button.setIcon(icon)

    def force_update_readback(self):
        self._init_device(self.device, self.position_update.emit, self.update_limits)

    @SafeProperty(str)
    def device(self):
        """Property to set the device"""
        return self._device

    @device.setter
    def device(self, value: str):
        """Setter, checks if device is a string"""
        if not isinstance(value, str):
            return
        if value and not self._check_device_is_valid(value):
            return
        old_device = self._device
        self._device = value
        self.device_changed.emit(old_device, value)

    @SafeProperty(bool)
    def hide_device_selection(self):
        """Hide the device selection"""
        return self._hide_device_selection

    @hide_device_selection.setter
    def hide_device_selection(self, value: bool):
        """Set the device selection visibility"""
        self._hide_device_selection = value
        self.ui.tool_button.setVisible(not value)

    @SafeSlot(bool)
    def show_device_selection(self, value: bool):
        """Show the device selection

        Args:
            value (bool): Show the device selection
        """
        self.hide_device_selection = not value

    @SafeSlot(str)
    def set_positioner(self, positioner: str | Positioner):
        """Set the device

        Args:
            positioner (Positioner | str) : Positioner to set, accepts str or the device
        """
        if isinstance(positioner, Positioner):
            positioner = positioner.name
        self.device = positioner

    @SafeSlot(str, str)
    def on_device_change(self, old_device: str, new_device: str):
        """Upon changing the device, a check will be performed if the device is a Positioner.

        Args:
            old_device (str): The old device name.
            new_device (str): The new device name.
        """
        if new_device and not self._check_device_is_valid(new_device):
            return
        self._on_device_change(
            old_device,
            new_device,
            self.position_update.emit,
            self.update_limits,
            self._device_ui_components(new_device),
        )

    def _device_ui_components(self, device: str) -> DeviceUpdateUIComponents:
        return {
            "spinner": self.ui.spinner_widget,
            "position_indicator": self.ui.position_indicator,
            "readback": self.ui.readback,
            "setpoint": self.ui.setpoint,
            "step_size": self.ui.step_size,
            "device_box": self.ui.device_box,
            "stop": self.ui.stop,
            "tweak_increase": self.ui.tweak_right,
            "tweak_decrease": self.ui.tweak_left,
            "units": self.ui.units,
        }

    def update_limits(self, limits: tuple):
        """Update limits

        Args:
            limits (tuple): Limits of the positioner
        """
        if limits == self._limits:
            return
        self._limits = limits
        self._update_limits_ui(limits, self.ui.position_indicator, self.setpoint_validator)

    @SafeSlot()
    def on_stop(self):
        self._stop_device(self.device)

    @property
    def step_size(self):
        """Step size for tweak"""
        return self.ui.step_size.value()

    @SafeSlot()
    def on_tweak_right(self):
        """Tweak motor right"""
        setpoint = self._get_setpoint()
        if setpoint is None:
            self.scans.mv(self.dev[self.device], self.step_size, relative=True)
            return
        target = setpoint + self.step_size
        self.scans.mv(self.dev[self.device], target, relative=False)

    @SafeSlot()
    def on_tweak_left(self):
        """Tweak motor left"""
        setpoint = self._get_setpoint()
        if setpoint is None:
            self.scans.mv(self.dev[self.device], -self.step_size, relative=True)
            return
        target = setpoint - self.step_size
        self.scans.mv(self.dev[self.device], target, relative=False)

    def _get_setpoint(self) -> float | None:
        """
        The setpoint the motor has now, read from the device.

        A tweak is an absolute move from this value, so it must be the current one. The
        value of the subscription is what the box displays; it can be behind the device.

        Returns:
            float | None: The setpoint, or None when the device has none or it cannot be
                read (the tweak then is a relative move).
        """
        if not self.device or self.device not in self.dev:
            return None
        device = self.dev[self.device]
        signals = device._info.get("signals", {})
        for role in ("setpoint", "user_setpoint"):
            # The attribute of the signal that plays the role; by default it has its name.
            names = [
                component
                for component, info in signals.items()
                if info.get("component_name", component) == role
            ] or [role]
            signal = getattr(device, names[0], None)
            if signal is None:
                continue
            try:
                return float(signal.get())
            except Exception:  # pylint: disable=broad-except
                return None
        return None

    @SafeSlot()
    def on_setpoint_change(self):
        """Change the setpoint for the motor"""
        self.ui.setpoint.clearFocus()
        setpoint = self.ui.setpoint.text()
        self.scans.mv(self.dev[self.device], float(setpoint), relative=False)
        self.ui.tweak_left.setToolTip(f"Tweak left by {self.step_size}")
        self.ui.tweak_right.setToolTip(f"Tweak right by {self.step_size}")


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtWidgets import QApplication  # pylint: disable=ungrouped-imports

    app = QApplication(sys.argv)
    apply_theme("dark")
    widget = PositionerBox(device="bpm4i")

    widget.show()
    sys.exit(app.exec_())
