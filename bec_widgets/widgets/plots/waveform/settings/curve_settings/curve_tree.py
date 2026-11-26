from __future__ import annotations

import json
from typing import TYPE_CHECKING

from bec_lib.logger import bec_logger
from bec_material_icons import material_icon
from qtpy.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QToolButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from bec_widgets import SafeSlot
from bec_widgets.utils.bec_connector import ConnectionConfig
from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.colors import Colors
from bec_widgets.utils.entry_validator import EntryValidator
from bec_widgets.utils.toolbars.actions import WidgetAction
from bec_widgets.utils.toolbars.bundles import ToolbarBundle
from bec_widgets.utils.toolbars.toolbar import MaterialIconAction, ModularToolBar
from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import DeviceComboBox
from bec_widgets.widgets.control.device_input.signal_combobox.signal_combobox import SignalComboBox
from bec_widgets.widgets.dap.dap_combo_box.dap_combo_box import DapComboBox
from bec_widgets.widgets.plots.waveform.curve import CurveConfig, DeviceSignal
from bec_widgets.widgets.utility.scan_index_combobox.scan_index_combobox import ScanIndexComboBox
from bec_widgets.widgets.utility.visual.color_button_native.color_button_native import (
    ColorButtonNative,
)
from bec_widgets.widgets.utility.visual.colormap_widget.colormap_widget import BECColorMapWidget

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.plots.waveform.waveform import Waveform


logger = bec_logger.logger


def _normalize_dap_selection(
    dap_value: str | list[str] | tuple[str, ...] | None,
) -> tuple[str, list[str]]:
    """Map serialized DAP config to the curve-tree UI state."""
    if isinstance(dap_value, (list, tuple)):
        models = [model for model in dap_value if model]
        if models:
            primary_model = models[0]
            extras = [model for model in models[1:] if model != primary_model]
            return primary_model, extras
        return "GaussianModel", []
    if isinstance(dap_value, str) and dap_value:
        return dap_value, []
    return "GaussianModel", []


def _show_text_start(combo: QComboBox) -> None:
    """Keep the start of an editable combo's text in view.

    The line edit scrolls to keep its cursor (at the end of the text) visible; while the cell is
    still narrow during the first layout that hides the start of a long name for good.
    """
    line_edit = combo.lineEdit()
    if line_edit is not None:
        line_edit.setCursorPosition(0)


class CompositeModelDialog(QDialog):
    """Dialog to choose additional fit models for a composite DAP fit."""

    def __init__(
        self,
        available_models: list[str],
        primary_model: str,
        selected_models: list[str] | None = None,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Composite Fit Models")
        self.setModal(True)
        self._primary_model = primary_model
        self._checkboxes: dict[str, QCheckBox] = {}

        selected_set = set(selected_models or [])
        layout = QVBoxLayout(self)

        form = QFormLayout()
        form.addRow("Primary model", QLabel(primary_model))
        layout.addLayout(form)

        layout.addWidget(QLabel("Additional models"))

        checkbox_container = QWidget(self)
        checkbox_layout = QVBoxLayout(checkbox_container)
        checkbox_layout.setContentsMargins(0, 0, 0, 0)
        checkbox_layout.setSpacing(6)

        for model in available_models:
            if model == primary_model:
                continue
            checkbox = QCheckBox(model, checkbox_container)
            checkbox.setChecked(model in selected_set)
            checkbox_layout.addWidget(checkbox)
            self._checkboxes[model] = checkbox

        checkbox_layout.addStretch(1)

        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(checkbox_container)
        scroll_area.setMinimumHeight(140)
        layout.addWidget(scroll_area)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel, parent=self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected_models(self) -> list[str]:
        """Return the additional models selected by the user."""
        return [model for model, checkbox in self._checkboxes.items() if checkbox.isChecked()]


class CurveRow(QTreeWidgetItem):
    DELETE_BUTTON_COLOR = "#CC181E"
    # Leads the Device cell of a DAP row: the row belongs to the curve above it
    DAP_CONNECTOR = "\u2514"
    """A unified row that can represent either a device or a DAP curve.

    Columns:
      0: Actions (delete or "Add DAP" if source=device)
      1..2: DeviceComboBox and QLineEdit if source=device, or "Model" label and DapComboBox if source=dap
      3: Scan selector if source=device/history, or Composite button if source=dap
      4: ColorButton
      5: Style QComboBox
      6: Pen width QSpinBox
      7: Symbol size QSpinBox
    """

    def __init__(
        self,
        tree: QTreeWidget,
        parent_item: QTreeWidgetItem | None = None,
        config: CurveConfig | None = None,
        device_manager=None,
    ):
        if parent_item:
            super().__init__(parent_item)
        else:
            # A top-level device row.
            super().__init__(tree)

        self.app = QApplication.instance()
        self.tree = tree
        self.parent_item = parent_item
        self.curve_tree = tree.parent()  # The CurveTree widget
        self.curve_tree.all_items.append(self)  # Track stable ordering

        # BEC user input
        self.device_edit = None
        self.dap_combo = None
        self.scan_index_combo = None
        self.composite_models: list[str] = []

        self.dev = device_manager
        self.entry_validator = EntryValidator(self.dev)

        self.config = config or CurveConfig()
        self.source = self.config.source
        self.dap_rows = []

        # Create column 0 (Actions)
        self._init_actions()
        # Create columns 1..2, depending on source
        self._init_source_ui()
        # Create columns 3..6 (color, style, width, symbol)
        self._init_scan_index_ui()
        self._init_style_controls()

    def _init_scan_index_ui(self):
        """Create the Scan # editable combobox in column 3."""
        if self.source not in ("device", "history"):
            return
        self.scan_index_combo = ScanIndexComboBox(parent=self.tree, client=self.curve_tree.client)
        # Select current based on existing config
        self.scan_index_combo.set_scan_id(self.config.scan_id)
        self.tree.setItemWidget(self, 3, self.scan_index_combo)

    def _init_actions(self):
        """Create the actions widget in column 0, including a delete button and maybe 'Add DAP'."""
        self.actions_widget = QWidget()
        actions_layout = QHBoxLayout(self.actions_widget)
        actions_layout.setContentsMargins(4, 0, 4, 0)
        actions_layout.setSpacing(0)

        # Delete button
        self.delete_button = QToolButton()
        self.delete_button.clicked.connect(lambda: self.remove_self())
        actions_layout.addWidget(self.delete_button)

        # If device row, add "Add DAP" button
        if self.source in ("device", "history"):
            self.add_dap_button = QToolButton()
            self.add_dap_button.setToolTip("Add DAP")
            self.add_dap_button.clicked.connect(lambda: self.add_dap_row())
            actions_layout.addWidget(self.add_dap_button)
        actions_layout.addStretch(1)
        self.update_icons()

        self.tree.setItemWidget(self, 0, self.actions_widget)

    def update_icons(self):
        """Paint the action icons in the current theme's colours; called again on theme changes."""
        self.delete_button.setIcon(
            material_icon(
                "delete",
                size=(20, 20),
                convert_to_pixmap=False,
                filled=False,
                color=self.DELETE_BUTTON_COLOR,
            )
        )
        if hasattr(self, "add_dap_button"):
            self.add_dap_button.setIcon(
                material_icon(
                    "monitoring",
                    size=(20, 20),
                    convert_to_pixmap=False,
                    filled=False,
                    color=self.app.theme.colors["FG"].toTuple(),
                )
            )

    def _init_source_ui(self):
        """Create columns 1 and 2. For device rows, we have device/entry edits; for dap rows, label/model combo."""
        if self.source in ("device", "history"):
            # Device row: columns 1..2 are device line edits
            self.device_edit = DeviceComboBox(parent=self.tree)
            self.device_edit.insertItem(0, "")
            self.device_edit.setEditable(True)
            self.entry_edit = SignalComboBox(parent=self.tree)
            self.entry_edit.include_config_signals = False
            self.entry_edit.insertItem(0, "")
            self.entry_edit.setEditable(True)
            self.device_edit.currentTextChanged.connect(self.entry_edit.set_device)
            self.device_edit.device_reset.connect(self.entry_edit.reset_selection)
            if self.config.signal:
                device_index = self.device_edit.findText(self.config.signal.device or "")
                if device_index >= 0:
                    self.device_edit.setCurrentIndex(device_index)
                    # Force the entry_edit to update based on the device name
                    self.device_edit.currentTextChanged.emit(self.device_edit.currentText())
                else:
                    # If the device name is not found, set the first enabled item
                    self.device_edit.setCurrentIndex(0)

                if not self.entry_edit.set_to_obj_name(self.config.signal.signal):
                    # If the entry is not found, try to set it to the first enabled item
                    if not self.entry_edit.set_to_first_enabled():
                        # If no enabled item is found, set to the first item
                        self.entry_edit.setCurrentIndex(0)

            _show_text_start(self.device_edit)
            _show_text_start(self.entry_edit)
            self.tree.setItemWidget(self, 1, self.device_edit)
            self.tree.setItemWidget(self, 2, self.entry_edit)
        else:
            # DAP row: column1= "Model" label (with a connector to its curve), column2= DapComboBox
            self.label_widget = QLabel(f"{self.DAP_CONNECTOR} Model")
            self.label_widget.setToolTip("Fit of the curve above")
            self.tree.setItemWidget(self, 1, self.label_widget)
            self.dap_combo = DapComboBox(parent=self.tree)
            self.dap_combo.populate_fit_model_combobox()
            self.dap_combo.currentTextChanged.connect(self._on_primary_model_changed)
            self.tree.setItemWidget(self, 2, self.dap_combo)
            self.composite_button = QPushButton()
            self.composite_button.setToolTip("Select additional fit models for a composite fit.")
            self.composite_button.clicked.connect(self._open_composite_dialog)
            self.tree.setItemWidget(self, 3, self.composite_button)

            dap_value = self.config.signal.dap if self.config.signal else None
            primary_model, composite_models = _normalize_dap_selection(dap_value)
            self.dap_combo.select_fit_model(primary_model)
            _show_text_start(self.dap_combo)
            self.composite_models = composite_models
            self._update_composite_button_text()

    def _init_style_controls(self):
        """Create columns 4..7: color button, style combo, width spin, symbol spin."""
        # Color in col 4
        self.color_button = ColorButtonNative(color=self.config.color)
        self.color_button.color_changed.connect(self._on_color_changed)
        self.tree.setItemWidget(self, 4, self.color_button)

        # Style in col 5
        self.style_combo = QComboBox()
        self.style_combo.addItems(["solid", "dash", "dot", "dashdot"])
        idx = self.style_combo.findText(self.config.pen_style)
        if idx >= 0:
            self.style_combo.setCurrentIndex(idx)
        self.tree.setItemWidget(self, 5, self.style_combo)

        # Pen width in col 6
        self.width_spin = QSpinBox()
        self.width_spin.setRange(1, 20)
        self.width_spin.setValue(self.config.pen_width)
        self.tree.setItemWidget(self, 6, self.width_spin)

        # Symbol size in col 7
        self.symbol_spin = QSpinBox()
        self.symbol_spin.setRange(1, 20)
        self.symbol_spin.setValue(self.config.symbol_size)
        self.tree.setItemWidget(self, 7, self.symbol_spin)

    def _update_composite_button_text(self):
        """Reflect the current composite selection in the button label."""
        if not hasattr(self, "composite_button"):
            return
        if self.composite_models:
            self.composite_button.setText(f"Composite ({len(self.composite_models) + 1})")
        else:
            self.composite_button.setText("Single")

    @SafeSlot(str)
    def _on_primary_model_changed(self, primary_model: str):
        """Keep additional composite models distinct from the primary selection."""
        self.composite_models = [model for model in self.composite_models if model != primary_model]
        self._update_composite_button_text()

    @SafeSlot()
    def _open_composite_dialog(self):
        """Open a dialog to select extra models for a composite fit."""
        if not hasattr(self, "dap_combo"):
            return
        primary_model = self.dap_combo.fit_model_combobox.currentText()
        dialog = CompositeModelDialog(
            available_models=self.dap_combo.available_models,
            primary_model=primary_model,
            selected_models=self.composite_models,
            parent=self.tree,
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.composite_models = dialog.selected_models()
            self._update_composite_button_text()
        dialog.deleteLater()

    @SafeSlot(str)
    def _on_color_changed(self, new_color: str):
        """
        Update configuration when the color button emits a change.

        Args:
            new_color (str): The new color in hex format.
        """
        self.config.color = new_color
        self.config.symbol_color = new_color

    def add_dap_row(self):
        """Create a new DAP row as a child. Only valid if source is 'device' or 'history'."""
        if self.source not in ("device", "history"):
            return
        curve_tree = self.tree.parent()
        parent_label = self.config.label

        # Inherit device name/entry
        dev_name = ""
        dev_entry = ""
        if self.config.signal:
            dev_name = self.config.signal.device
            dev_entry = self.config.signal.signal

        # Create a new config for the DAP row
        dap_cfg = CurveConfig(
            widget_class="Curve",
            source="dap",
            parent_label=parent_label,
            signal=DeviceSignal(device=dev_name, signal=dev_entry),
        )
        new_dap = CurveRow(self.tree, parent_item=self, config=dap_cfg, device_manager=self.dev)
        # Expand device row to show new child
        self.tree.expandItem(self)

        # Give the new row a color from the buffer:
        curve_tree._ensure_color_buffer_size()
        idx = len(curve_tree.all_items) - 1
        new_col = curve_tree.color_buffer[idx]
        new_dap.color_button.set_color(new_col)
        new_dap.config.color = new_col
        new_dap.config.symbol_color = new_col

    def remove_self(self):
        """Remove this row from the tree and from the parent's item list."""
        # Recursively remove all child rows first
        for i in reversed(range(self.childCount())):
            child = self.child(i)
            if isinstance(child, CurveRow):
                child.remove_self()

        # Clean up the widget references if they still exist
        if getattr(self, "device_edit", None) is not None:
            self.device_edit.close()
            self.device_edit.deleteLater()
            self.device_edit = None

        if getattr(self, "entry_edit", None) is not None:
            self.entry_edit.close()
            self.entry_edit.deleteLater()
            self.entry_edit = None

        if self.scan_index_combo is not None:
            self.scan_index_combo.close()
            self.scan_index_combo.deleteLater()
            self.scan_index_combo = None

        if getattr(self, "dap_combo", None) is not None:
            self.dap_combo.close()
            self.dap_combo.deleteLater()
            self.dap_combo = None
        if getattr(self, "composite_button", None) is not None:
            self.composite_button.close()
            self.composite_button.deleteLater()
            self.composite_button = None

        if getattr(self, "color_button", None) is not None:
            self.color_button.close()
            self.color_button.deleteLater()
            self.color_button = None

        # Remove the item from the tree widget
        index = self.tree.indexOfTopLevelItem(self)
        if index != -1:
            self.tree.takeTopLevelItem(index)
        elif self.parent_item:
            self.parent_item.removeChild(self)

        # Finally, remove self from the registration list in the curve tree
        curve_tree = self.tree.parent()
        if self in curve_tree.all_items:
            curve_tree.all_items.remove(self)

    def export_data(self) -> dict:
        """Collect data from the GUI widgets, update config, and return as a dict.

        Returns:
            dict: The serialized config based on the GUI state.
        """
        if self.source in ("device", "history"):
            # Gather device name/entry
            device_name = ""
            device_entry = ""

            ## TODO: Move this to itemData
            if hasattr(self, "device_edit"):
                device_name = self.device_edit.currentText()
            if hasattr(self, "entry_edit"):
                device_entry = self.entry_edit.currentText()
                index = self.entry_edit.findText(device_entry)
                if index > -1:
                    device_entry_info = self.entry_edit.itemData(index)
                    if device_entry_info:
                        device_entry = device_entry_info.get("obj_name", device_entry)
                else:
                    device_entry = self.entry_validator.validate_signal(
                        device=device_name, signal=device_entry
                    )

            self.config.signal = DeviceSignal(device=device_name, signal=device_entry)
            scan_number = self.scan_index_combo.scan_number
            if scan_number is None:
                self.config.scan_number = None
                self.config.scan_id = None
                self.config.source = "device"
                self.config.label = f"{device_name}-{device_entry}"
            else:
                self.config.scan_number = scan_number
                self.config.scan_id = self.scan_index_combo.scan_id
                self.config.source = "history"
                # Label history curves with scan number suffix
                self.config.label = f"{device_name}-{device_entry}-scan-{scan_number}"
        else:
            # DAP logic
            parent_conf_dict = {}
            if self.parent_item:
                parent_conf_dict = self.parent_item.export_data()
            parent_conf = CurveConfig(**parent_conf_dict)
            device = ""
            signal = ""
            if parent_conf.signal:
                device = parent_conf.signal.device
                signal = parent_conf.signal.signal
            # Dap from the DapComboBox
            new_dap: str | list[str] = "GaussianModel"
            if hasattr(self, "dap_combo"):
                selected_model = self.dap_combo.fit_model_combobox.currentText()
                composite_models = [
                    model for model in self.composite_models if model != selected_model
                ]
                new_dap = (
                    [selected_model, *composite_models] if composite_models else selected_model
                )
            # Keep the DAP settings the tree does not edit. Fit parameter overrides belong to
            # the selected model, so they only carry over while the model is unchanged.
            old_signal = self.config.signal
            dap_oversample = old_signal.dap_oversample if old_signal is not None else 1
            dap_parameters = None
            if old_signal is not None and old_signal.dap == new_dap:
                dap_parameters = old_signal.dap_parameters
            self.config.signal = DeviceSignal(
                device=device,
                signal=signal,
                dap=new_dap,
                dap_oversample=dap_oversample,
                dap_parameters=dap_parameters,
            )
            self.config.source = "dap"
            self.config.parent_label = parent_conf.label
            label_suffix = "+".join(new_dap) if isinstance(new_dap, list) else new_dap
            self.config.label = f"{parent_conf.label}-{label_suffix}"

        # Common style fields
        self.config.color = self.color_button.color
        self.config.symbol_color = self.color_button.color
        self.config.pen_style = self.style_combo.currentText()
        self.config.pen_width = self.width_spin.value()
        self.config.symbol_size = self.symbol_spin.value()

        return self.config.model_dump()

    def closeEvent(self, event) -> None:
        logger.info(f"CurveRow closeEvent: {self.config.label}")
        return super().closeEvent(event)


class CurveTree(BECWidget, QWidget):
    """A tree widget that manages device and DAP curves."""

    PLUGIN = False
    RPC = False

    def __init__(
        self,
        parent: QWidget | None = None,
        config: ConnectionConfig | None = None,
        client=None,
        gui_id: str | None = None,
        waveform: Waveform | None = None,
        **kwargs,
    ) -> None:
        if config is None:
            config = ConnectionConfig(widget_class=self.__class__.__name__)
        super().__init__(parent=parent, client=client, gui_id=gui_id, config=config, **kwargs)

        self.waveform = waveform
        if self.waveform and hasattr(self.waveform, "color_palette"):
            self.color_palette = self.waveform.color_palette
        else:
            self.color_palette = "plasma"

        self.get_bec_shortcuts()

        self.color_buffer = []
        self.all_items = []
        self.layout = QVBoxLayout(self)
        self._init_toolbar()
        self._init_tree()
        self.refresh_from_waveform()

    def _init_toolbar(self):
        """Initialize the toolbar with actions: add, send, refresh, expand, collapse, renormalize."""
        self.toolbar = ModularToolBar(parent=self, orientation="horizontal")
        self.toolbar.components.add_safe(
            "add",
            MaterialIconAction(
                icon_name="add", tooltip="Add new curve", checkable=False, parent=self
            ),
        )
        self.toolbar.components.add_safe(
            "expand",
            MaterialIconAction(
                icon_name="unfold_more", tooltip="Expand All DAP", checkable=False, parent=self
            ),
        )
        self.toolbar.components.add_safe(
            "collapse",
            MaterialIconAction(
                icon_name="unfold_less", tooltip="Collapse All DAP", checkable=False, parent=self
            ),
        )
        bundle = ToolbarBundle("curve_tree", self.toolbar.components)
        bundle.add_action("add")
        bundle.add_action("expand")
        bundle.add_action("collapse")
        self.toolbar.add_bundle(bundle)

        # Add colormap widget (not updating waveform's color_palette until Send is pressed)
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        self.toolbar.components.add_safe("spacer", WidgetAction(widget=spacer, adjust_size=False))
        bundle.add_action("spacer")

        # Renormalize colors button
        self.toolbar.components.add_safe(
            "renormalize_colors",
            MaterialIconAction(
                icon_name="palette", tooltip="Normalize All Colors", checkable=False, parent=self
            ),
        )
        bundle.add_action("renormalize_colors")
        renorm_action = self.toolbar.components.get_action("renormalize_colors")
        renorm_action.action.triggered.connect(lambda checked: self.renormalize_colors())

        self.colormap_widget = BECColorMapWidget(cmap=self.color_palette or "plasma")
        self.toolbar.components.add_safe(
            "colormap_widget", WidgetAction(widget=self.colormap_widget)
        )
        bundle.add_action("colormap_widget")
        self.colormap_widget.colormap_changed_signal.connect(self.handle_colormap_changed)

        add = self.toolbar.components.get_action("add")
        expand = self.toolbar.components.get_action("expand")
        collapse = self.toolbar.components.get_action("collapse")
        add.action.triggered.connect(lambda checked: self.add_new_curve())
        expand.action.triggered.connect(lambda checked: self.expand_all_daps())
        collapse.action.triggered.connect(lambda checked: self.collapse_all_daps())

        self.layout.addWidget(self.toolbar)

        self.toolbar.show_bundles(["curve_tree"])

    def _init_tree(self):
        """Initialize the QTreeWidget with 8 columns and compact widths."""
        self.tree = QTreeWidget()
        # A grid: the editors fill their cells (styled by the theme's variant="grid" rules)
        self.tree.setProperty("variant", "grid")
        # No branch strip and no indent: every row starts at the left edge, so the grid lines run
        # the full width and the actions line up. DAP rows show their nesting in the Device cell.
        self.tree.setRootIsDecorated(False)
        self.tree.setIndentation(0)
        self.tree.setColumnCount(8)
        self.tree.setHeaderLabels(
            ["Actions", "Device", "Signal", "Scan #", "Color", "Style", "Width", "Symbol"]
        )

        header = self.tree.header()
        for idx in range(self.tree.columnCount()):
            if idx in (1, 2):  # Device name and entry should stretch
                header.setSectionResizeMode(idx, QHeaderView.Stretch)
            elif idx == 0:  # Actions: as wide as its buttons (or its title), with a small gap
                header.setSectionResizeMode(idx, QHeaderView.ResizeToContents)
            else:
                header.setSectionResizeMode(idx, QHeaderView.Fixed)
        header.setStretchLastSection(False)
        self.tree.setColumnWidth(4, 84)
        self.tree.setColumnWidth(5, 90)
        self.tree.setColumnWidth(6, 50)
        self.tree.setColumnWidth(7, 50)

        self.layout.addWidget(self.tree)

    def _init_color_buffer(self, size: int):
        """
        Initializes the color buffer with a calculated set of colors based on the golden
        angle sequence.

        Args:
            size (int): The number of colors to be generated for the color buffer.
        """
        self.color_buffer = Colors.golden_angle_color(
            colormap=self.colormap_widget.colormap, num=size, format="HEX"
        )

    def _ensure_color_buffer_size(self):
        """
        Ensures that the color buffer size meets the required number of items.
        """
        current_count = len(self.color_buffer)
        color_list = Colors.golden_angle_color(
            colormap=self.color_palette, num=max(10, current_count + 1), format="HEX"
        )
        self.color_buffer = color_list

    def handle_colormap_changed(self, new_cmap: str):
        """
        Handles the updating of the color palette when the colormap is changed.

        Args:
            new_cmap: The new colormap to be set as the color palette.
        """
        self.color_palette = new_cmap

    def renormalize_colors(self):
        """Overwrite all existing rows with new colors from the buffer in their creation order."""
        total = len(self.all_items)
        self._ensure_color_buffer_size()
        for idx, item in enumerate(self.all_items):
            if hasattr(item, "color_button"):
                new_col = self.color_buffer[idx]
                item.color_button.set_color(new_col)
                if hasattr(item, "config"):
                    item.config.color = new_col
                    item.config.symbol_color = new_col

    def add_new_curve(self, device: str = None, signal: str = None):
        """Add a new device-type CurveRow with an assigned colormap color.

        Args:
            device (str, optional): Device name.
            signal (str, optional): Device entry.

        Returns:
            CurveRow: The newly created top-level row.
        """
        cfg = CurveConfig(
            widget_class="Curve",
            parent_id=self.waveform.gui_id,
            source="device",
            signal=DeviceSignal(device=device or "", signal=signal or ""),
        )
        new_row = CurveRow(self.tree, parent_item=None, config=cfg, device_manager=self.dev)

        # Assign color from the buffer ONLY to this new curve.
        total_items = len(self.all_items)
        self._ensure_color_buffer_size()
        color_idx = total_items - 1  # new row is last
        new_col = self.color_buffer[color_idx]
        new_row.color_button.set_color(new_col)
        new_row.config.color = new_col
        new_row.config.symbol_color = new_col

        return new_row

    def send_curve_json(self):
        """Send the tree's config as JSON to the waveform, applying a changed color palette too.

        Custom curves are not listed in the tree; the waveform keeps them when it loads the JSON,
        and the DAP curves fitted to them are passed through unchanged.
        """
        if self.waveform is not None and self.waveform.color_palette != self.color_palette:
            # The palette setter recolors every curve, so only apply an actual change
            self.waveform.color_palette = self.color_palette
        data = self.export_all_curves()
        if self.waveform is not None:
            custom_labels = {
                c.name() for c in self.waveform.configured_curves if c.config.source == "custom"
            }
            data.extend(
                c.config.model_dump()
                for c in self.waveform.configured_curves
                if c.config.source == "dap" and c.config.parent_label in custom_labels
            )
        json_data = json.dumps(data, indent=2)
        if self.waveform is not None:
            self.waveform.curve_json = json_data

    def export_all_curves(self) -> list:
        """Recursively export data from each row.

        Returns:
            list: A list of exported config dicts for every row (device and DAP).
        """
        curves = []
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            if isinstance(item, CurveRow):
                curves.append(item.export_data())
                for j in range(item.childCount()):
                    child = item.child(j)
                    if isinstance(child, CurveRow):
                        curves.append(child.export_data())
        return curves

    @SafeSlot(str)
    def apply_theme(self, theme: str):
        """Repaint the row icons, which carry the theme's text colour, in the new theme."""
        for item in self.all_items:
            item.update_icons()

    def expand_all_daps(self):
        """Expand all top-level rows to reveal child DAP rows."""
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            self.tree.expandItem(item)

    def collapse_all_daps(self):
        """Collapse all top-level rows, hiding child DAP rows."""
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            self.tree.collapseItem(item)

    def refresh_from_waveform(self):
        """Clear the tree and rebuild from the waveform's existing curves if any, else add sample rows.

        Each row works on a deep copy of its curve's config, so edits stay staged in the tree
        and only reach the waveform through :meth:`send_curve_json`.
        """
        if self.waveform is None:
            return
        self.tree.clear()
        self.all_items = []

        top_curves = [
            c for c in self.waveform.configured_curves if c.config.source in ("device", "history")
        ]
        dap_curves = [c for c in self.waveform.configured_curves if c.config.source == "dap"]
        for dev in top_curves:
            dr = CurveRow(
                self.tree,
                parent_item=None,
                config=dev.config.model_copy(deep=True),
                device_manager=self.dev,
            )
            for dap in dap_curves:
                if dap.config.parent_label == dev.config.label:
                    CurveRow(
                        self.tree,
                        parent_item=dr,
                        config=dap.config.model_copy(deep=True),
                        device_manager=self.dev,
                    )

    def cleanup(self):
        """Cleanup the widget."""
        all_items = list(self.all_items)
        for item in all_items:
            item.remove_self()
        super().cleanup()
