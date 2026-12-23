"""The settings of the curve that is selected in the curve settings."""

from __future__ import annotations

from typing import TYPE_CHECKING

from bec_qthemes import css, theme_colors, theme_icon
from qtpy.QtCore import QPointF, QRectF, QSignalBlocker, QSize, Qt, Signal
from qtpy.QtGui import QColor, QPainter, QPainterPath, QPen
from qtpy.QtWidgets import (
    QAbstractButton,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.eliding_label import ElidingLabel
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.utils.theme_utils import connect_theme_change
from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import DeviceComboBox
from bec_widgets.widgets.control.device_input.signal_combobox.signal_combobox import SignalComboBox
from bec_widgets.widgets.dap.dap_combo_box.dap_combo_box import DapComboBox
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_list import (
    paint_line,
    paint_sample,
    paint_symbol,
)
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_settings_model import (
    SWATCH_COUNT,
    CurveSettingsModel,
    color_name,
)
from bec_widgets.widgets.utility.scan_index_combobox.scan_index_combobox import ScanIndexComboBox
from bec_widgets.widgets.utility.visual.color_button_native.color_button_native import (
    ColorButtonNative,
)

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.plots.waveform.curve import CurveConfig

LINE_NAMES = {"solid": "Solid", "dash": "Dashed", "dot": "Dotted", "dashdot": "Dash-dot"}
#: Symbols of pyqtgraph by their name, None draws the line only
SYMBOL_NAMES = {
    None: "No symbol",
    "o": "Circle",
    "s": "Square",
    "t": "Triangle",
    "d": "Diamond",
    "star": "Star",
    "+": "Plus",
    "x": "Cross",
}


def set_combo_device(combo: DeviceComboBox, device: str) -> None:
    """Show a device in the field, also one that is not loaded."""
    combo.setCurrentText(device)
    combo.lineEdit().setCursorPosition(0)  # the start of a long name


def set_combo_signal(combo: SignalComboBox, device: str, signal: str) -> None:
    """Show a signal, given by its object name, in the field, also one the device does not have."""
    combo.set_device(device)
    if not signal or not combo.set_to_obj_name(signal):
        combo.setCurrentText(signal)
    combo.lineEdit().setCursorPosition(0)


class CurveSample(QWidget):
    """A sample of the curve on the background of a field."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedSize(64, 40)
        self._config: CurveConfig | None = None

    def set_config(self, config: CurveConfig) -> None:
        """Draw this curve."""
        self._config = config
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        """Paint the background and the sample."""
        colors = theme_colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setPen(QPen(colors["border"], 1))
        painter.setBrush(colors["field"])
        painter.drawRoundedRect(rect, 6, 6)
        if self._config is not None:
            paint_sample(painter, rect.adjusted(12, 11, -12, -11), self._config)


class SwatchButton(QAbstractButton):
    """A round color to choose, with a ring around the chosen one."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(24, 24)
        self.color = "#888888"

    def set_color(self, color: str) -> None:
        """Offer this color."""
        self.color = color
        self.setToolTip(color)
        self.setAccessibleName(f"Color {color}")
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802
        """Paint the color and, if it is chosen or under the mouse, its ring."""
        colors = theme_colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect())
        if self.isChecked() or self.underMouse():
            painter.setPen(QPen(colors["fg"] if self.isChecked() else colors["muted"], 1.5))
            painter.drawEllipse(rect.adjusted(1.5, 1.5, -1.5, -1.5))
        # The edge keeps a color visible that is close to the background
        painter.setPen(QPen(colors["border"], 1))
        painter.setBrush(QColor(self.color))
        painter.drawEllipse(rect.adjusted(5, 5, -5, -5))


class SampleButton(QToolButton):
    """
    A button that shows a line style or a symbol.

    Args:
        name(str): Name of the choice for the tooltip.
        line(str | None): Pen style to show.
        symbol(str | None): Symbol to show when there is no line; None for no symbol.
        parent(QWidget | None): Parent widget.
    """

    def __init__(
        self,
        name: str,
        line: str | None = None,
        symbol: str | None = None,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self._line = line
        self._symbol = symbol
        self.setCheckable(True)
        self.setProperty("variant", "outline")
        self.setToolTip(name)
        self.setAccessibleName(name)
        self.setFixedSize(QSize(46 if line else 30, 30))

    def paintEvent(self, event) -> None:  # noqa: N802
        """Paint the button of the theme and the sample in the text color."""
        super().paintEvent(event)
        colors = theme_colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QRectF(self.rect()).center()
        if self._line is not None:
            path = QPainterPath(QPointF(9, center.y()))
            path.lineTo(self.width() - 9, center.y())
            paint_line(painter, path, colors["fg"], 2, self._line)
        elif self._symbol is not None:
            paint_symbol(painter, center, self._symbol, 11, colors["fg"])
        else:
            painter.setPen(QPen(colors["muted"], 1.5))
            painter.drawLine(center + QPointF(-5, 5), center + QPointF(5, -5))


class FitModelRow(QWidget):
    """
    One model of a fit.

    Signals:
        model_changed: Another model was chosen.
        remove_requested: The model should go.
    """

    model_changed = Signal()
    remove_requested = Signal()

    def __init__(self, model: str, client, parent: QWidget | None = None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.combo = DapComboBox(parent=self, client=client)
        self.combo.setAccessibleName("Fit model")
        self.combo.setCurrentText(model)  # also a model the fit service does not know
        self.combo.currentTextChanged.connect(self.model_changed)
        self.remove_button = QToolButton(self)
        self.remove_button.setIcon(theme_icon("close"))
        self.remove_button.setToolTip("Remove this model from the fit")
        self.remove_button.clicked.connect(self.remove_requested)
        layout.addWidget(self.combo, 1)
        layout.addWidget(self.remove_button)


class CurveEditor(QWidget):
    """
    Edits the selected curve of a :class:`CurveSettingsModel`.

    Args:
        model(CurveSettingsModel): The model to edit.
        parent(QWidget | None): Parent widget.
    """

    def __init__(self, model: CurveSettingsModel, parent: QWidget | None = None):
        super().__init__(parent)
        self._model = model
        self._client = model.waveform.client
        self._loading = False
        self.model_rows: list[FitModelRow] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(self._create_header())
        layout.addWidget(self._create_data_box())
        layout.addWidget(self._create_fit_box())
        layout.addWidget(self._create_style_box())
        layout.addStretch(1)

        model.changed.connect(self._refresh_header)
        model.selection_changed.connect(self.load)
        connect_theme_change(self, self._refresh_header)
        self.load()

    # ---- parts -------------------------------------------------------------------------------

    def _create_header(self) -> QWidget:
        header = QWidget(self)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        self.sample = CurveSample(header)
        self.title = ElidingLabel(header)
        font = self.title.font()
        font.setBold(True)
        self.title.setFont(font)
        self.subtitle = ElidingLabel(header)
        texts = QVBoxLayout()
        texts.setSpacing(2)
        texts.addWidget(self.title)
        texts.addWidget(self.subtitle)
        self.add_fit_button = QPushButton("Add fit", header)
        self.add_fit_button.setIcon(theme_icon("monitoring"))
        self.add_fit_button.clicked.connect(self._add_fit)
        self.remove_button = QToolButton(header)
        self.remove_button.setIcon(theme_icon("delete", "ACCENT_EMERGENCY"))
        self.remove_button.clicked.connect(self._remove)
        layout.addWidget(self.sample)
        layout.addLayout(texts, 1)
        layout.addWidget(self.add_fit_button)
        layout.addWidget(self.remove_button)
        return header

    def _create_data_box(self) -> QGroupBox:
        self.data_box = QGroupBox("Data", self)
        self.device_combo = DeviceComboBox(parent=self, client=self._client, autocomplete=True)
        self.signal_combo = SignalComboBox(parent=self, client=self._client, autocomplete=True)
        self.signal_combo.include_config_signals = False
        self.scan_combo = ScanIndexComboBox(parent=self, client=self._client)
        self.scan_combo.setToolTip("Follow the live scan or show an earlier one")
        self.device_combo.currentTextChanged.connect(self._on_device_changed)
        self.signal_combo.currentTextChanged.connect(self._on_source_changed)
        self.scan_combo.currentTextChanged.connect(self._on_source_changed)
        grid = QGridLayout(self.data_box)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(4)
        for column, (text, field) in enumerate(
            (
                ("Device", self.device_combo),
                ("Signal", self.signal_combo),
                ("Scan", self.scan_combo),
            )
        ):
            label = QLabel(text, self.data_box)
            label.setBuddy(field)
            grid.addWidget(label, 0, column)
            grid.addWidget(field, 1, column)
            field.setAccessibleName(text)
        for column, stretch in enumerate((3, 3, 2)):
            grid.setColumnStretch(column, stretch)
        return self.data_box

    def _create_fit_box(self) -> QGroupBox:
        self.fit_box = QGroupBox("Fit", self)
        layout = QVBoxLayout(self.fit_box)
        layout.setSpacing(6)
        self._models_layout = QVBoxLayout()
        self._models_layout.setSpacing(6)
        self.add_model_button = QPushButton("Add model", self.fit_box)
        self.add_model_button.setIcon(theme_icon("add"))
        self.add_model_button.setToolTip("Fit the sum of several models")
        self.add_model_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.add_model_button.clicked.connect(self._add_model)
        layout.addLayout(self._models_layout)
        layout.addWidget(self.add_model_button)
        return self.fit_box

    def _create_style_box(self) -> QGroupBox:
        self.style_box = QGroupBox("Appearance", self)
        grid = QGridLayout(self.style_box)
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)

        self.swatches = [SwatchButton(self.style_box) for _ in range(SWATCH_COUNT)]
        for swatch in self.swatches:
            swatch.clicked.connect(lambda _=False, chosen=swatch: self._set_color(chosen.color))
        self.color_button = ColorButtonNative(parent=self.style_box)
        self.color_button.setToolTip("Choose any color")
        self.color_button.color_changed.connect(self._set_color)
        self._add_style_row(grid, "Color", self.swatches, self.color_button, spacing=0)

        self.line_buttons = {
            style: SampleButton(name, line=style, parent=self.style_box)
            for style, name in LINE_NAMES.items()
        }
        self._connect_choices(self.line_buttons, "pen_style")
        self.width_spin = self._size_spin("pen_width", "Line width")
        self._add_style_row(grid, "Line", self.line_buttons.values(), self.width_spin)

        self.symbol_buttons = {
            symbol: SampleButton(name, symbol=symbol, parent=self.style_box)
            for symbol, name in SYMBOL_NAMES.items()
        }
        self._connect_choices(self.symbol_buttons, "symbol")
        self.symbol_spin = self._size_spin("symbol_size", "Symbol size")
        self._add_style_row(grid, "Symbol", self.symbol_buttons.values(), self.symbol_spin)
        return self.style_box

    def _add_style_row(self, grid: QGridLayout, text: str, choices, field, spacing: int = 4):
        row = grid.rowCount()
        layout = QHBoxLayout()
        layout.setSpacing(spacing)
        for choice in choices:
            layout.addWidget(choice)
        layout.addStretch(1)
        field.setFixedWidth(84)
        grid.addWidget(QLabel(text, self.style_box), row, 0)
        grid.addLayout(layout, row, 1)
        grid.addWidget(field, row, 2)
        grid.setColumnStretch(1, 1)

    def _connect_choices(self, buttons: dict, key: str) -> None:
        for value, button in buttons.items():
            button.clicked.connect(lambda _=False, chosen=value: self._set_style(key, chosen))

    def _size_spin(self, key: str, name: str) -> QSpinBox:
        spin = QSpinBox(self.style_box)
        spin.setRange(1, 20)
        spin.setSuffix(" px")
        spin.setToolTip(name)
        spin.setAccessibleName(name)
        spin.valueChanged.connect(lambda value: self._set_style(key, value))
        return spin

    # ---- showing the selected curve ----------------------------------------------------------

    @SafeSlot()
    def load(self) -> None:
        """Fill all fields from the selected curve."""
        draft = self._model.selected
        self.setVisible(draft is not None)
        if draft is None:
            return
        self._loading = True
        try:
            self.data_box.setVisible(draft.kind == "device")
            self.fit_box.setVisible(draft.kind == "dap")
            self.add_fit_button.setVisible(draft.kind != "dap")
            self.remove_button.setToolTip("Remove fit" if draft.kind == "dap" else "Remove curve")
            if draft.kind == "device":
                set_combo_device(self.device_combo, draft.device)
                set_combo_signal(self.signal_combo, draft.device, draft.signal)
                self.scan_combo.refresh_scan_indices()
                self.scan_combo.set_scan_id(draft.config.scan_id)
                if draft.config.scan_id and self.scan_combo.scan_id != draft.config.scan_id:
                    self.scan_combo.setCurrentText(str(draft.config.scan_number))
            elif draft.kind == "dap":
                self._load_models(draft.models)
            self._load_style(draft.config)
        finally:
            self._loading = False
        self._refresh_header()

    def _load_models(self, models: list[str]) -> None:
        while self.model_rows:
            row = self.model_rows.pop()
            self._models_layout.removeWidget(row)
            row.hide()
            row.combo.close()
            row.deleteLater()
        for index, model in enumerate(models):
            row = FitModelRow(model, self._client, self.fit_box)
            row.remove_button.setVisible(len(models) > 1)
            row.model_changed.connect(self._on_models_changed)
            row.remove_requested.connect(lambda chosen=index: self._remove_model(chosen))
            self._models_layout.addWidget(row)
            self.model_rows.append(row)
        self.add_model_button.setEnabled(bool(self._model.available_models()))

    def _load_style(self, config: CurveConfig) -> None:
        color = color_name(config.color)
        for swatch, offered in zip(self.swatches, self._model.swatches()):
            swatch.set_color(color_name(offered))
            swatch.setChecked(swatch.color == color)
        self.color_button.set_color(color)
        for style, button in self.line_buttons.items():
            button.setChecked(style == (config.pen_style or "solid"))
        for symbol, button in self.symbol_buttons.items():
            button.setChecked(symbol == config.symbol)
        for spin, value in (
            (self.width_spin, config.pen_width),
            (self.symbol_spin, config.symbol_size),
        ):
            with QSignalBlocker(spin):
                spin.setValue(value or 1)
        self.symbol_spin.setEnabled(config.symbol is not None)

    @SafeSlot()
    @SafeSlot(str)
    def _refresh_header(self, _theme: str | None = None) -> None:
        draft = self._model.selected
        if draft is None:
            return
        problem = self._model.problem(draft)
        colors = theme_colors()
        self.sample.set_config(draft.config)
        self.title.setText(draft.title)
        self.subtitle.setText(problem or draft.subtitle)
        self.subtitle.setStyleSheet(f"color: {css(colors['bad' if problem else 'muted'])};")

    # ---- editing -----------------------------------------------------------------------------

    @SafeSlot()
    def _add_fit(self) -> None:
        self._model.add_fit(self._model.selected)

    @SafeSlot()
    def _remove(self) -> None:
        self._model.remove(self._model.selected)

    @SafeSlot(str)
    def _on_device_changed(self, device: str) -> None:
        if self._loading:
            return
        self._loading = True  # the signal field changes several times until it has its new signal
        try:
            self.signal_combo.set_device(device)
            self.signal_combo.lineEdit().setCursorPosition(0)  # the start of a long name
        finally:
            self._loading = False
        self._on_source_changed()

    @SafeSlot()
    @SafeSlot(str)
    def _on_source_changed(self, _text: str = "") -> None:
        if self._loading:
            return
        if self.scan_combo.is_valid_input:
            scan_id, scan_number = self.scan_combo.scan_id, self.scan_combo.scan_number
        else:
            # Kept as typed, so that the model finds no such scan
            scan_id, scan_number = self.scan_combo.currentText() or "none", None
        self._model.set_source(
            self._model.selected,
            self.device_combo.currentText(),
            self.signal_combo.get_signal_name(),
            scan_id,
            scan_number,
        )

    @SafeSlot()
    def _on_models_changed(self) -> None:
        self._model.set_models(
            self._model.selected, [row.combo.currentText() for row in self.model_rows]
        )

    @SafeSlot()
    def _add_model(self) -> None:
        draft = self._model.selected
        available = self._model.available_models()
        model = next((model for model in available if model not in draft.models), available[0])
        self._model.set_models(draft, [*draft.models, model])
        self._load_models(draft.models)

    def _remove_model(self, index: int) -> None:
        draft = self._model.selected
        models = [model for other, model in enumerate(draft.models) if other != index]
        self._model.set_models(draft, models)
        self._load_models(models)

    @SafeSlot(str)
    def _set_color(self, color: str) -> None:
        self._set_style("color", color)

    def _set_style(self, key: str, value: str | int | None) -> None:
        if self._loading:
            return
        draft = self._model.selected
        self._model.set_style(draft, **{key: value})
        self._loading = True
        try:
            self._load_style(draft.config)
        finally:
            self._loading = False
