"""Settings of the VolumePlot widget: devices, scan and colours."""

from __future__ import annotations

from typing import TYPE_CHECKING

from qtpy.QtWidgets import QGridLayout, QGroupBox, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout

from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.utils.settings_dialog import SettingWidget
from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import DeviceComboBox
from bec_widgets.widgets.control.device_input.signal_combobox.signal_combobox import SignalComboBox
from bec_widgets.widgets.plots.plot_base import connect_alignment_filter
from bec_widgets.widgets.utility.scan_index_combobox.scan_index_combobox import ScanIndexComboBox
from bec_widgets.widgets.utility.visual.colormap_widget.colormap_widget import BECColorMapWidget

if TYPE_CHECKING:  # pragma: no cover
    from qtpy.QtWidgets import QWidget

    from bec_widgets.widgets.plots.volume_plot.volume_plot import VolumePlot

#: Source of the plot -> its caption.
_SOURCES = {"x": "X axis", "y": "Y axis", "z": "Z axis", "value": "Value"}


class VolumePlotSettings(SettingWidget):
    """
    Choose what a VolumePlot shows: three positioners, a signal, a scan and the colours.

    Args:
        parent (QWidget | None): Parent widget.
        target_widget (VolumePlot | None): The plot to set up.
    """

    def __init__(self, parent: QWidget | None = None, target_widget: VolumePlot | None = None):
        super().__init__(parent=parent)
        # mirrors the plot, so it must not be saved and restored on its own
        self.setProperty("skip_settings", True)
        self.target_widget = target_widget
        self.device_combos: dict[str, DeviceComboBox] = {}
        self.signal_combos: dict[str, SignalComboBox] = {}

        sources = QGroupBox("Devices", self)
        grid = QGridLayout(sources)
        grid.addWidget(QLabel("Device", sources), 0, 1)
        grid.addWidget(QLabel("Signal", sources), 0, 2)
        for row, (name, caption) in enumerate(_SOURCES.items(), start=1):
            device, signal = DeviceComboBox(parent=sources), SignalComboBox(parent=sources)
            device.setObjectName(f"device_{name}")
            signal.setObjectName(f"signal_{name}")
            device.set_first_element_as_empty = True
            device.device_reset.connect(signal.reset_selection)
            device.currentTextChanged.connect(signal.set_device)
            grid.addWidget(QLabel(caption, sources), row, 0)
            grid.addWidget(device, row, 1)
            grid.addWidget(signal, row, 2)
            self.device_combos[name], self.signal_combos[name] = device, signal
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)

        display = QGroupBox("Display", self)
        row_layout = QHBoxLayout(display)
        self.scan_index = ScanIndexComboBox(parent=display)
        self.scan_index.setToolTip("Show one finished scan, or 'live' to follow new scans.")
        self.color_map = BECColorMapWidget(parent=display)
        self.opacity = QSpinBox(display)
        self.opacity.setRange(0, 100)
        self.opacity.setSuffix(" %")
        self.opacity.setToolTip("Opacity of the brightest part of the volume.")
        for caption, widget in (
            ("Scan", self.scan_index),
            ("Colours", self.color_map),
            ("Opacity", self.opacity),
        ):
            row_layout.addWidget(QLabel(caption, display))
            row_layout.addWidget(widget, 1)

        layout = QVBoxLayout(self)
        layout.addWidget(sources)
        layout.addWidget(display)
        layout.addStretch(1)

        self.fetch_all_properties()
        # the other sources offer only devices that are read out together with x
        connect_alignment_filter(
            self.target_widget,
            self.device_combos["x"],
            [self.device_combos[name] for name in ("y", "z", "value")],
            anchor_signal_combo=self.signal_combos["x"],
        )
        self.device_combos["x"].setFocus()

    @SafeSlot()
    def fetch_all_properties(self):
        """Show what the plot is set to."""
        plot = self.target_widget
        for name in _SOURCES:
            device = getattr(plot, f"device_{name}")
            if device:
                self.device_combos[name].set_device(device)
                self.signal_combos[name].set_to_obj_name(getattr(plot, f"signal_{name}"))
        self.scan_index.refresh_scan_indices()
        self.scan_index.set_scan_id(plot.history_scan_id)
        self.color_map.colormap = plot.color_map
        self.opacity.setValue(round(100 * plot.opacity))

    @SafeSlot(popup_error=True)
    def accept_changes(self):
        """Apply the settings to the plot."""
        plot = self.target_widget
        if self.color_map.colormap != plot.color_map:
            plot.color_map = self.color_map.colormap
        if self.opacity.value() != round(100 * plot.opacity):
            plot.opacity = self.opacity.value() / 100
        devices = {f"device_{n}": combo.currentText() for n, combo in self.device_combos.items()}
        if not any(devices.values()):
            return  # only the display was set, for example of the demo
        missing = [_SOURCES[n] for n in _SOURCES if not devices[f"device_{n}"]]
        if missing:
            raise ValueError(f"Choose a device for: {', '.join(missing)}.")
        signals = {
            f"signal_{n}": combo.get_signal_name() for n, combo in self.signal_combos.items()
        }
        chosen = {**devices, **signals}
        scan_id = self.scan_index.scan_id
        if scan_id == plot.history_scan_id and all(
            value == getattr(plot, name) for name, value in chosen.items()
        ):
            return  # the same data: keep camera, cut and pinned cuts
        plot.plot(**chosen, scan_id=scan_id)

    def cleanup(self):
        """Close the BEC widgets of the form."""
        for widget in (*self.device_combos.values(), *self.signal_combos.values(), self.scan_index):
            widget.close()
            widget.deleteLater()
