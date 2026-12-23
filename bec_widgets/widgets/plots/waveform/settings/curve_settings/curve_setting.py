"""The settings of a waveform's curves: x axis, list of curves and the selected curve."""

from __future__ import annotations

from typing import TYPE_CHECKING

from bec_qthemes import css, theme_colors, theme_icon
from qtpy.QtCore import QSize, Qt, QTimer, Signal
from qtpy.QtGui import QKeyEvent
from qtpy.QtWidgets import (
    QAbstractSpinBox,
    QButtonGroup,
    QComboBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.utils.settings_dialog import SettingWidget
from bec_widgets.utils.theme_utils import connect_theme_change
from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import DeviceComboBox
from bec_widgets.widgets.control.device_input.signal_combobox.signal_combobox import SignalComboBox
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_editor import (
    CurveEditor,
    set_combo_device,
    set_combo_signal,
)
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_list import CurveList
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_settings_model import (
    CurveSettingsModel,
)
from bec_widgets.widgets.utility.visual.colormap_widget.colormap_widget import BECColorMapWidget

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.plots.waveform.waveform import Waveform

#: Name and explanation of each x axis mode
X_MODE_TEXTS = {
    "auto": ("Auto", "The motor of the scan, or the point number if there is none"),
    "index": ("Index", "The number of each point"),
    "timestamp": ("Time", "The time each point was read"),
    "device": ("Device", "A signal of your choice"),
}


class AddCurveField(DeviceComboBox):
    """
    A device field that hands over the chosen device and is empty again for the next one.

    Signals:
        device_chosen: Name of the chosen device.
    """

    PLUGIN = False
    RPC = False

    device_chosen = Signal(str)

    def __init__(self, parent: QWidget | None = None, client=None):
        super().__init__(parent=parent, client=client, autocomplete=True)
        self.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.lineEdit().setPlaceholderText("Add a device…")
        self.lineEdit().addAction(theme_icon("add"), QLineEdit.ActionPosition.LeadingPosition)
        self.setAccessibleName("Add a curve")
        self.setCurrentIndex(-1)
        # One choice sends several signals, and the completer writes its text after them
        self._hand_over_timer = QTimer(self)
        self._hand_over_timer.setSingleShot(True)
        self._hand_over_timer.timeout.connect(self._hand_over)
        self.activated.connect(lambda _index: self._hand_over_timer.start(0))
        self.lineEdit().returnPressed.connect(lambda: self._hand_over_timer.start(0))

    @SafeSlot()
    def _hand_over(self) -> None:
        if self.is_valid_input:
            device = self.currentText()
            self.setCurrentIndex(-1)
            self.clearEditText()
            self.device_chosen.emit(device)

    def _update_validity_style(self, is_valid: bool) -> None:
        """An empty field is no mistake."""
        super()._update_validity_style(is_valid or not self.currentText())


class CurveSetting(SettingWidget):
    """
    Settings of the curves of a waveform. Edits reach the waveform with :meth:`accept_changes`.

    Args:
        parent(QWidget | None): Parent widget.
        target_widget(Waveform): The waveform to edit.
    """

    LIST_WIDTH = 280

    def __init__(self, parent=None, target_widget: Waveform = None, *args, **kwargs):
        super().__init__(parent=parent, *args, **kwargs)
        self.setProperty("skip_settings", True)
        self.target_widget = target_widget
        self.model = CurveSettingsModel(target_widget, parent=self)
        self._loading = False
        self._x_sources: list[tuple[str, str]] | None = None

        self.layout = QVBoxLayout(self)
        self.layout.addWidget(self._create_x_box())
        body = QHBoxLayout()
        body.addWidget(self._create_list_box())
        body.addWidget(self._create_editor(), 1)
        self.layout.addLayout(body, 1)

        self.model.x_axis_changed.connect(self._load_x_axis)
        self.model.changed.connect(self._on_curves_changed)
        self.model.selection_changed.connect(self._show_empty_text)
        connect_theme_change(self, self._refresh_hints)
        self._load_x_axis()
        self._on_curves_changed()
        self._show_empty_text()

    def sizeHint(self) -> QSize:
        """
        Returns the size hint for the settings widget.
        """
        return QSize(860, 540)

    def hasHeightForWidth(self) -> bool:  # noqa: N802
        """
        Whether the height follows the width. The wrapped hints would replace the size hint by the
        least height that fits.
        """
        return False

    # ---- x axis ------------------------------------------------------------------------------

    def _create_x_box(self) -> QGroupBox:
        self.x_axis_box = QGroupBox("X Axis", self)
        layout = QHBoxLayout(self.x_axis_box)
        layout.setSpacing(6)
        self.x_mode_buttons: dict[str, QPushButton] = {}
        group = QButtonGroup(self)
        for mode, (name, explanation) in X_MODE_TEXTS.items():
            button = QPushButton(name, self.x_axis_box)
            button.setCheckable(True)
            button.setProperty("variant", "outline")
            button.setToolTip(explanation)
            button.clicked.connect(lambda _=False, chosen=mode: self._choose_x_mode(chosen))
            group.addButton(button)
            layout.addWidget(button)
            self.x_mode_buttons[mode] = button
        client = self.target_widget.client
        self.device_x = DeviceComboBox(parent=self, client=client, autocomplete=True)
        self.device_x.setAccessibleName("X device")
        self.signal_x = SignalComboBox(parent=self, client=client, autocomplete=True)
        self.signal_x.setAccessibleName("X signal")
        self.signal_x.include_config_signals = False
        self.device_x.currentTextChanged.connect(self._on_x_device_changed)
        self.signal_x.currentTextChanged.connect(self._on_x_signal_changed)
        self.x_hint = QLabel(self.x_axis_box)
        self.x_hint.setWordWrap(True)
        layout.addSpacing(8)
        layout.addWidget(self.device_x, 2)
        layout.addWidget(self.signal_x, 2)
        layout.addWidget(self.x_hint, 3)
        return self.x_axis_box

    def _choose_x_mode(self, mode: str) -> None:
        self.model.set_x_axis(mode, self.model.x_device, self.model.x_signal)
        if mode == "device" and not self.model.x_device:
            self.device_x.setFocus()

    @SafeSlot()
    def _load_x_axis(self) -> None:
        self._loading = True
        try:
            self.x_mode_buttons[self.model.x_mode].setChecked(True)
            device_mode = self.model.x_mode == "device"
            self.device_x.setVisible(device_mode)
            self.signal_x.setVisible(device_mode)
            if device_mode:
                self._offer_x_devices()
                if self.device_x.currentText() != self.model.x_device:
                    set_combo_device(self.device_x, self.model.x_device)
                if self.signal_x.get_signal_name() != self.model.x_signal:
                    set_combo_signal(self.signal_x, self.model.x_device, self.model.x_signal)
        finally:
            self._loading = False
        self._refresh_hints()
        self.can_apply_changed.emit()

    def _offer_x_devices(self) -> None:
        """Offer only devices that can be aligned with the live curves."""
        sources = self.model.live_sources()
        if sources == self._x_sources:
            return
        self._x_sources = sources
        compatible = self.target_widget.compatible_x_devices(sources)
        if compatible is None:
            self.device_x.apply_filter = True
        else:
            self.device_x.set_available_devices(compatible)

    @SafeSlot(str)
    def _on_x_device_changed(self, device: str) -> None:
        if self._loading:
            return
        self._loading = True  # the signal field changes several times until it has its new signal
        try:
            self.signal_x.set_device(device)
            self.signal_x.lineEdit().setCursorPosition(0)  # the start of a long name
        finally:
            self._loading = False
        self._on_x_signal_changed()

    @SafeSlot()
    @SafeSlot(str)
    def _on_x_signal_changed(self, _text: str = "") -> None:
        if not self._loading:
            self.model.set_x_axis(
                "device", self.device_x.currentText(), self.signal_x.get_signal_name()
            )

    # ---- curves ------------------------------------------------------------------------------

    def _create_list_box(self) -> QGroupBox:
        self.curves_box = QGroupBox("Curves", self)
        self.curves_box.setFixedWidth(self.LIST_WIDTH)
        layout = QVBoxLayout(self.curves_box)
        layout.setSpacing(8)
        self.add_curve_field = AddCurveField(parent=self, client=self.target_widget.client)
        self.add_curve_field.device_chosen.connect(self.model.add_curve)
        self.curve_list = CurveList(self.model, self.curves_box)
        self.color_map_widget = BECColorMapWidget(parent=self.curves_box, cmap=self.model.color_map)
        self.color_map_widget.setToolTip("Choose a color map to color all curves with it")
        self.color_map_widget.colormap_changed_signal.connect(self.model.set_color_map)
        layout.addWidget(self.add_curve_field)
        layout.addWidget(self.curve_list, 1)
        layout.addWidget(self.color_map_widget)
        return self.curves_box

    def _create_editor(self) -> QWidget:
        self.editor = CurveEditor(self.model, self)
        self.empty_text = QLabel("Add a device on the left to plot its signal.", self)
        self.empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_text.setWordWrap(True)
        content = QWidget(self)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.editor)
        layout.addWidget(self.empty_text, 1)
        area = QScrollArea(self)
        area.setWidgetResizable(True)
        area.setFrameShape(QFrame.Shape.NoFrame)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area.setWidget(content)
        return area

    @SafeSlot()
    def _on_curves_changed(self) -> None:
        if self.model.x_mode == "device":
            self._offer_x_devices()
        self._refresh_hints()
        self.can_apply_changed.emit()

    @SafeSlot()
    def _show_empty_text(self) -> None:
        self.empty_text.setVisible(self.model.selected is None)

    @SafeSlot()
    @SafeSlot(str)
    def _refresh_hints(self, _theme: str | None = None) -> None:
        problem = self.model.x_axis_problem()
        text = problem or X_MODE_TEXTS[self.model.x_mode][1]
        if self.model.x_mode == "device" and not problem:
            apart = self.model.x_device not in self.device_x.devices
            text = "Not recorded together with the curves, they show the index" if apart else ""
        colors = theme_colors()
        self.x_hint.setText(text)
        self.x_hint.setVisible(bool(text))
        self.x_hint.setStyleSheet(f"color: {css(colors['bad' if problem else 'muted'])};")
        self.empty_text.setStyleSheet(f"color: {css(colors['muted'])};")

    # ---- dialog ------------------------------------------------------------------------------

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        """Enter finishes the text of a field; it does not press OK of the dialog."""
        enter = event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
        if enter and isinstance(self.focusWidget(), (QAbstractSpinBox, QComboBox)):
            event.accept()
            return
        super().keyPressEvent(event)

    def can_apply(self) -> bool:
        """Whether every changed curve and the x axis can be plotted."""
        return self.model.can_apply()

    @SafeSlot(popup_error=True)
    def accept_changes(self):
        """
        Accepts the changes made in the settings widget and applies them to the target widget.
        """
        self.model.apply()

    @SafeSlot()
    def refresh(self):
        """Read the settings from the waveform again, e.g. after it was changed from the client."""
        self.model.load()

    def cleanup(self):
        """Clean up the fields that follow the device configuration."""
        for widget in self.findChildren(BECWidget):
            widget.close()
            widget.deleteLater()
