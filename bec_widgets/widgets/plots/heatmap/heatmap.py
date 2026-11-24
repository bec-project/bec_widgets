from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

import numpy as np
import pyqtgraph as pg
from bec_lib import bec_logger, messages
from bec_lib.data_api import ScanTarget, SourceKey, SubscriptionUpdate
from bec_lib.endpoints import MessageEndpoints
from bec_lib.utils.import_utils import lazy_import_from
from bec_qthemes import material_icon
from pydantic import BaseModel, Field, field_validator
from qtpy.QtCore import QObject, Qt, QThread, Signal
from qtpy.QtGui import QTransform
from qtpy.QtWidgets import QDialog, QPushButton, QVBoxLayout
from toolz import partition

from bec_widgets.utils.bec_connector import ConnectionConfig
from bec_widgets.utils.colors import Colors, get_accent_colors
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.utils.imported_scans import imported_scan_item
from bec_widgets.utils.qt_data_subscription import QtDataSubscription
from bec_widgets.utils.settings_dialog import SettingsDialog
from bec_widgets.utils.toolbars.actions import MaterialIconAction
from bec_widgets.widgets.plots.heatmap.settings.heatmap_setting import HeatmapSettings
from bec_widgets.widgets.plots.image.image_base import ImageBase
from bec_widgets.widgets.plots.image.image_item import ImageItem
from bec_widgets.widgets.plots.plot_base import PlotBase, expand_sample_columns
from bec_widgets.widgets.services.scan_history_browser.components import ScanHistoryView

logger = bec_logger.logger


if TYPE_CHECKING:
    from scipy.interpolate import (
        CloughTocher2DInterpolator,
        LinearNDInterpolator,
        NearestNDInterpolator,
    )
    from scipy.spatial import cKDTree
else:
    CloughTocher2DInterpolator, LinearNDInterpolator, NearestNDInterpolator = lazy_import_from(
        "scipy.interpolate",
        ["CloughTocher2DInterpolator", "LinearNDInterpolator", "NearestNDInterpolator"],
    )
    cKDTree = lazy_import_from("scipy.spatial", ["cKDTree"])


class HeatmapDeviceSignal(BaseModel):
    """The configuration of a signal in the scatter waveform widget."""

    device: str
    signal: str

    model_config: dict = {"validate_assignment": True}


class HeatmapConfig(ConnectionConfig):
    parent_id: str | None = Field(None, description="The parent plot of the curve.")
    color_map: str | None = Field(
        "plasma", description="The color palette of the heatmap widget.", validate_default=True
    )
    color_bar: Literal["full", "simple"] | None = Field(
        None, description="The type of the color bar."
    )
    interpolation: Literal["linear", "nearest", "clough"] = Field(
        "linear", description="The interpolation method for the heatmap."
    )
    oversampling_factor: float = Field(
        1.0,
        description="Factor to oversample the grid resolution (1.0 = no oversampling, 2.0 = 2x resolution).",
    )
    show_config_label: bool = Field(
        True, description="Whether to show the configuration label in the heatmap."
    )
    enforce_interpolation: bool = Field(
        False, description="Whether to use the interpolation mode even for grid scans."
    )
    lock_aspect_ratio: bool = Field(
        False, description="Whether to lock the aspect ratio of the image."
    )
    device_x: HeatmapDeviceSignal | None = Field(
        None, description="The x device signal of the heatmap."
    )
    device_y: HeatmapDeviceSignal | None = Field(
        None, description="The y device signal of the heatmap."
    )
    device_z: HeatmapDeviceSignal | None = Field(
        None, description="The z device signal of the heatmap."
    )
    scan_id: str | None = Field(
        None,
        description="The stored scan the heatmap shows; None follows the running scan, or the "
        "latest one while none runs.",
    )

    model_config: dict = {"validate_assignment": True}
    _validate_color_palette = field_validator("color_map")(Colors.validate_color_map)


@dataclass
class _InterpolationRequest:
    """Immutable payload describing an interpolation request for the worker thread.

    Args:
        x_data: X coordinates collected so far.
        y_data: Y coordinates collected so far.
        z_data: Z values associated with x/y.
        data_version: Number of points at request time (len(z_data)); used to reject stale results.
        scan_id: Identifier for the scan that produced the data.
        interpolation: Interpolation method to apply.
        oversampling_factor: Oversampling factor for the interpolation grid.
    """

    x_data: list[float]
    y_data: list[float]
    z_data: list[float]
    data_version: int
    scan_id: str
    interpolation: str
    oversampling_factor: float


class _StepInterpolationWorker(QObject):
    """Worker for performing step-scan interpolation in a background thread.

    This worker computes the interpolated heatmap image using the provided data
    and settings, then emits the result or a failure signal.

    Signals:
        finished(image, transform, data_version, scan_id):
            Emitted when interpolation is successful.
            - image: The resulting image (numpy array or similar).
            - transform: The QTransform for the image.
            - data_version: The data version for the request.
            - scan_id: The scan identifier.
        failed(error_message, data_version, scan_id):
            Emitted when interpolation fails.
            - error_message: The error message string.
            - data_version: The data version for the request.
            - scan_id: The scan identifier.
    """

    finished = Signal(object, object, int, str)
    failed = Signal(str, int, str)

    def __init__(self, parent: QObject | None = None):
        super().__init__(parent=parent)
        self._active_request: _InterpolationRequest | None = None
        self._processing = False

    @property
    def is_processing(self) -> bool:
        """Return whether the worker is currently processing a request."""
        return self._processing

    @SafeSlot(object, int)
    def process(self, request: _InterpolationRequest, data_version: int):
        """
        Process an interpolation request in the worker thread.

        Args:
            request(_InterpolationRequest): The interpolation request payload.
            data_version(int): The data version for the request.
        """
        self._active_request = request
        self._processing = True
        try:
            image, transform = Heatmap.compute_step_scan_image(
                x_data=np.asarray(request.x_data, dtype=float),
                y_data=np.asarray(request.y_data, dtype=float),
                z_data=np.asarray(request.z_data, dtype=float),
                oversampling_factor=request.oversampling_factor,
                interpolation_method=request.interpolation,
            )
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning(f"Step-scan interpolation failed with: {exc}")
            self.failed.emit(str(exc), data_version, request.scan_id)
            self._processing = False
            return
        self._processing = False
        self.finished.emit(image, transform, data_version, request.scan_id)


class Heatmap(ImageBase):
    """
    Heatmap widget for visualizing 2d grid data with color mapping for the z-axis.
    """

    #: 5 Hz: grid recomputation is comparatively expensive and scan points
    #: arrive slowly; a faster rate only burns paint time.
    DEFAULT_UPDATE_RATE = 5.0

    USER_ACCESS = [
        *PlotBase.USER_ACCESS,
        # ImageView Specific Settings
        "color_map",
        "color_map.setter",
        "v_range",
        "v_range.setter",
        "v_min",
        "v_min.setter",
        "v_max",
        "v_max.setter",
        "autorange",
        "autorange.setter",
        "autorange_mode",
        "autorange_mode.setter",
        "enable_colorbar",
        "enable_simple_colorbar",
        "enable_simple_colorbar.setter",
        "enable_full_colorbar",
        "enable_full_colorbar.setter",
        "interpolation_method",
        "interpolation_method.setter",
        "oversampling_factor",
        "oversampling_factor.setter",
        "enforce_interpolation",
        "enforce_interpolation.setter",
        "fft",
        "fft.setter",
        "log",
        "log.setter",
        "main_image",
        "add_roi",
        "remove_roi",
        "rois",
        "plot",
        "update_with_scan_history",
        # Device properties
        "device_x",
        "device_x.setter",
        "signal_x",
        "signal_x.setter",
        "device_y",
        "device_y.setter",
        "signal_y",
        "signal_y.setter",
        "device_z",
        "device_z.setter",
        "signal_z",
        "signal_z.setter",
        "history_scan_id",
        "history_scan_id.setter",
    ]

    PLUGIN = True
    RPC = True
    ICON_NAME = "dataset"

    new_scan = Signal()
    new_scan_id = Signal(str)
    heatmap_property_changed = Signal()
    interpolation_requested = Signal(object, int)

    def __init__(self, parent=None, config: HeatmapConfig | None = None, **kwargs):
        if config is None:
            config = HeatmapConfig(
                widget_class=self.__class__.__name__,
                parent_id=None,
                color_map="plasma",
                color_bar=None,
                interpolation="linear",
                oversampling_factor=1.0,
                lock_aspect_ratio=False,
                device_x=None,
                device_y=None,
                device_z=None,
            )
        super().__init__(parent=parent, config=config, **kwargs)
        self._image_config = config
        self.scan_id = None
        self.old_scan_id = None
        self.scan_item = None
        self.status_message = None
        self._grid_index = None
        # Highest data_version we have dispatched for the current scan; used to drop stale results.
        # Initialized to -1 so the first real request (len(z_data) >= 0) always supersedes it.
        self._latest_interpolation_version = -1
        self._interpolation_thread: QThread | None = None
        self._interpolation_worker: _StepInterpolationWorker | None = None
        self._pending_interpolation_request: _InterpolationRequest | None = None
        self._data_subscription: QtDataSubscription | None = None
        self._data_subscription_scope: str | None = ScanTarget.LIVE
        self._last_columns = None
        self.heatmap_dialog = None
        self.scan_history_dialog = None
        self.scan_history_widget = None
        self._selected_history_scan_id: str | None = None
        self.show_info_label = self._image_config.show_config_label
        self.reload = False
        self.bec_dispatcher.connect_slot(self.on_scan_status, MessageEndpoints.scan_status())
        # Display-property changes re-render the cached columns; all data
        # flows through the DataAPI subscription. Queued: the interpolation
        # worker expects requests from event-loop ticks, and back-to-back
        # property changes coalesce per tick instead of re-entering
        # update_plot inside a property setter.
        self.heatmap_property_changed.connect(self.update_plot, Qt.QueuedConnection)
        if self._config_sources() is not None:
            # Restored from a saved configuration: start the data feed without
            # requiring a plot() call.
            self._start_data_feed()
        self._init_toolbar_heatmap()
        self.toolbar.show_bundles(
            [
                "heatmap_settings",
                "plot_export",
                "image_crosshair",
                "mouse_interaction",
                "image_autorange",
                "image_colorbar",
                "image_processing",
                "axis_popup",
            ]
        )

    @property
    def main_image(self) -> ImageItem:
        """Access the main image item."""
        return self.layer_manager["main"].image

    ################################################################################
    # Widget Specific GUI interactions
    ################################################################################

    @SafeSlot(popup_error=True)
    def plot(
        self,
        device_x: str,
        device_y: str,
        device_z: str,
        signal_x: None | str = None,
        signal_y: None | str = None,
        signal_z: None | str = None,
        color_map: str | None = "plasma",
        validate_bec: bool = True,
        interpolation: Literal["linear", "nearest"] | None = None,
        enforce_interpolation: bool | None = None,
        oversampling_factor: float | None = None,
        lock_aspect_ratio: bool | None = None,
        show_config_label: bool | None = None,
        scan_id: str | None = None,
        reload: bool = False,
    ):
        """
        Plot the heatmap with the given x, y, and z data.

        Args:
            device_x (str): The name of the x-axis device signal.
            device_y (str): The name of the y-axis device signal.
            device_z (str): The name of the z-axis device signal.
            signal_x (str | None): The entry for the x-axis device signal.
            signal_y (str | None): The entry for the y-axis device signal.
            signal_z (str | None): The entry for the z-axis device signal.
            color_map (str | None): The color map to use for the heatmap.
            validate_bec (bool): Whether to validate the entries against BEC signals.
            interpolation (Literal["linear", "nearest"] | None): The interpolation method to use.
            enforce_interpolation (bool | None): Whether to enforce interpolation even for grid scans.
            oversampling_factor (float | None): Factor to oversample the grid resolution.
            lock_aspect_ratio (bool | None): Whether to lock the aspect ratio of the image.
            show_config_label (bool | None): Whether to show the configuration label in the heatmap.
            scan_id (str | None): A stored scan to show, and keep showing while other scans
                run; the pin is saved with the profile. None follows the running scan, or the
                latest one while none runs.
            reload (bool): Whether to reload the heatmap with new data.
        """
        if validate_bec:
            signal_x = self.entry_validator.validate_signal(device_x, signal_x)
            signal_y = self.entry_validator.validate_signal(device_y, signal_y)
            signal_z = self.entry_validator.validate_signal(device_z, signal_z)

        if signal_x is None or signal_y is None or signal_z is None:
            raise ValueError("x, y, and z entries must be provided.")
        if device_x is None or device_y is None or device_z is None:
            raise ValueError("x, y, and z names must be provided.")

        if interpolation is None:
            interpolation = self._image_config.interpolation

        if oversampling_factor is None:
            oversampling_factor = self._image_config.oversampling_factor

        if enforce_interpolation is None:
            enforce_interpolation = self._image_config.enforce_interpolation

        if lock_aspect_ratio is None:
            lock_aspect_ratio = self._image_config.lock_aspect_ratio

        if show_config_label is None:
            show_config_label = self.show_info_label

        def _device_key(device: HeatmapDeviceSignal | None) -> tuple[str | None, str | None]:
            return (device.device if device else None, device.signal if device else None)

        prev_cfg = getattr(self, "_image_config", None)
        config_changed = False
        if prev_cfg and prev_cfg.device_x and prev_cfg.device_y and prev_cfg.device_z:
            config_changed = any(
                (
                    _device_key(prev_cfg.device_x) != (device_x, signal_x),
                    _device_key(prev_cfg.device_y) != (device_y, signal_y),
                    _device_key(prev_cfg.device_z) != (device_z, signal_z),
                )
            )

        self._image_config = HeatmapConfig(
            parent_id=self.gui_id,
            device_x=HeatmapDeviceSignal(device=device_x, signal=signal_x),
            device_y=HeatmapDeviceSignal(device=device_y, signal=signal_y),
            device_z=HeatmapDeviceSignal(device=device_z, signal=signal_z),
            color_map=color_map,
            color_bar=None,
            interpolation=interpolation,
            oversampling_factor=oversampling_factor,
            enforce_interpolation=enforce_interpolation,
            lock_aspect_ratio=lock_aspect_ratio,
            show_config_label=show_config_label,
            scan_id=scan_id or None,
        )
        self.show_info_label = show_config_label
        self.color_map = color_map
        self.reload = reload or config_changed
        if config_changed:
            self._grid_index = None
            self.main_image.clear()
        self.update_labels()

        if scan_id is not None:
            self.update_with_scan_history(scan_id=scan_id)
            return

        self._history_scan_id = None
        self._start_data_feed()
        # Also notifies settings widgets, which re-render via update_plot
        self.heatmap_property_changed.emit()

    @property
    def _history_scan_id(self) -> str | None:
        """The stored scan the widget is pinned to; None means it follows the running scan."""
        config = getattr(self, "_image_config", None)
        return None if config is None else config.scan_id

    @_history_scan_id.setter
    def _history_scan_id(self, scan_id: str | None) -> None:
        self._image_config.scan_id = scan_id

    def _start_data_feed(self) -> None:
        """
        Bind the widget to the stored scan it is pinned to, else to the running scan or,
        while idle, to the newest saved scan (read from its file); a live-follow
        subscription replaces the idle binding when the next scan starts.
        """
        if self._history_scan_id is not None:
            self.update_with_scan_history(scan_id=self._history_scan_id)
            return
        self._say_scan_missing(None)
        self._fetch_running_scan()
        if self.scan_item is not None and not hasattr(self.scan_item, "live_data"):
            self._setup_data_api_subscription(scan=self.scan_id)
        else:
            self._setup_data_api_subscription()

    def _fetch_running_scan(self):
        scan = self.client.queue.scan_storage.current_scan
        if scan is not None:
            self.scan_item = scan
            self.scan_id = scan.scan_id
        elif self.client.history and len(self.client.history) > 0:
            self.scan_item = self.client.history[-1]
            self.scan_id = self.client.history._scan_ids[-1]
            self.old_scan_id = None

    def get_history_scan_item(self, scan_id: str | None = None):
        """Fetch a scan item from history, defaulting to the latest historical scan."""
        # A scan opened from its file, outside the history, is read from that file.
        imported = imported_scan_item(self.client, scan_id, holder=self)
        if imported is not None:
            return imported
        if self.client.history is None or len(self.client.history) == 0:
            logger.info("No scans executed so far. Cannot fetch scan history.")
            return None

        if scan_id is None:
            return self.client.history[-1]
        return self.client.history.get_by_scan_id(scan_id)

    @SafeSlot(str)
    @SafeSlot()
    def update_with_scan_history(self, scan_id: str | None = None):
        """Update the heatmap with a scan fetched from history."""
        scan_item = self.get_history_scan_item(scan_id=scan_id)
        if scan_item is None:
            if scan_id is not None:
                # Pinned to a scan the history does not have: keep the pin, say so.
                self._cleanup_data_api_subscription()
                self.main_image.clear()
                self._say_scan_missing(scan_id)
            return
        self._say_scan_missing(None)

        self._cleanup_data_api_subscription()

        if scan_id is not None:
            target_scan_id = scan_id
        elif hasattr(scan_item, "metadata"):
            target_scan_id = scan_item.metadata["bec"]["scan_id"]
        else:
            target_scan_id = scan_item.scan_id

        if target_scan_id != self.scan_id:
            self._invalidate_interpolation_generation()
            self._grid_index = None
            self.main_image.clear()
            self.status_message = None

        self.scan_item = scan_item
        if self.scan_item is None:
            return

        if scan_id is not None:
            self.scan_id = scan_id
        elif hasattr(self.scan_item, "metadata"):
            self.scan_id = self.scan_item.metadata["bec"]["scan_id"]
        else:
            self.scan_id = self.scan_item.scan_id

        # Pin the widget to the history scan; live scan updates are ignored until
        # plot() is called again without a scan_id.
        self._history_scan_id = self.scan_id

        # Fetch the history data through the DataAPI (file-backed, worker
        # thread).
        try:
            self._setup_data_api_subscription(scan=self.scan_id)
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning(f"History data-api subscription failed: {exc}")

        # Also notifies settings widgets, which re-render via update_plot
        self.heatmap_property_changed.emit()

    def update_labels(self):
        """
        Update the labels of the x, y, and z axes.
        """
        if self._image_config is None:
            return

        # Safely get device names (might be None if not yet configured)
        device_x = self._image_config.device_x
        device_y = self._image_config.device_y
        device_z = self._image_config.device_z

        device_x_name = device_x.device if device_x else None
        device_y_name = device_y.device if device_y else None
        device_z_name = device_z.device if device_z else None

        if device_x_name is not None:
            self.x_label = device_x_name  # type: ignore
            x_dev = self.dev.get(device_x_name)
            if x_dev and hasattr(x_dev, "egu"):
                self.x_label_units = x_dev.egu()
        if device_y_name is not None:
            self.y_label = device_y_name  # type: ignore
            y_dev = self.dev.get(device_y_name)
            if y_dev and hasattr(y_dev, "egu"):
                self.y_label_units = y_dev.egu()
        if device_z_name is not None:
            self.title = device_z_name

    def _init_toolbar_heatmap(self):
        """
        Initialize the toolbar for the heatmap widget, adding actions for heatmap settings.
        """
        self.toolbar.add_action(
            "heatmap_settings",
            MaterialIconAction(
                icon_name="scatter_plot",
                tooltip="Show Heatmap Settings",
                checkable=True,
                parent=self,
            ),
        )

        self.toolbar.components.get_action("heatmap_settings").action.triggered.connect(
            self.show_heatmap_settings
        )

        self.toolbar.components.add_safe(
            "scan_history",
            MaterialIconAction(
                icon_name="manage_search",
                tooltip="Open Scan History browser",
                checkable=True,
                parent=self,
            ),
        )
        self.toolbar.get_bundle("axis_popup").add_action("scan_history")
        self.toolbar.components.get_action("scan_history").action.triggered.connect(
            self.show_scan_history_popup
        )

        # disable all processing actions except for the fft and log
        bundle = self.toolbar.get_bundle("image_processing")
        for name, action in bundle.bundle_actions.items():
            if name not in ["image_processing_fft", "image_processing_log"]:
                action().action.setVisible(False)

    def show_heatmap_settings(self):
        """
        Show the heatmap settings dialog.
        """
        heatmap_settings_action = self.toolbar.components.get_action("heatmap_settings").action
        if self.heatmap_dialog is None or not self.heatmap_dialog.isVisible():
            heatmap_settings = HeatmapSettings(parent=self, target_widget=self, popup=True)
            self.heatmap_dialog = SettingsDialog(
                self, settings_widget=heatmap_settings, window_title="Heatmap Settings", modal=False
            )
            self.heatmap_dialog.resize(700, 350)
            # When the dialog is closed, update the toolbar icon and clear the reference
            self.heatmap_dialog.finished.connect(self._heatmap_dialog_closed)
            self.heatmap_dialog.show()
            heatmap_settings_action.setChecked(True)
        else:
            # If already open, bring it to the front
            self.heatmap_dialog.raise_()
            self.heatmap_dialog.activateWindow()
            heatmap_settings_action.setChecked(True)  # keep it toggled

    ################################################################################
    # Scan History browser popup

    def show_scan_history_popup(self):
        """
        Show the scan history popup with the scan history browser and a plotting button.
        Requesting a plot pins the heatmap to the selected scan instead of the live acquisition.
        """
        scan_history_action = self.toolbar.components.get_action("scan_history").action
        if self.scan_history_dialog is None or not self.scan_history_dialog.isVisible():
            self.scan_history_widget = ScanHistoryView(parent=self)
            self.scan_history_widget.scan_selected.connect(self._on_history_scan_selected)
            self.scan_history_widget.no_scan_selected.connect(self._on_history_scan_deselected)
            request_plotting_button = QPushButton(
                material_icon("play_arrow", size=(24, 24), color=get_accent_colors().success),
                "Request Plotting",
            )
            request_plotting_button.clicked.connect(self._request_history_plot)
            self.scan_history_dialog = QDialog(modal=False)
            self.scan_history_dialog.setWindowTitle(f"{self.object_name} - Scan History Browser")
            self.scan_history_dialog.layout = QVBoxLayout(self.scan_history_dialog)
            self.scan_history_dialog.layout.addWidget(self.scan_history_widget)
            self.scan_history_dialog.layout.addWidget(request_plotting_button)
            self.scan_history_dialog.finished.connect(self._scan_history_closed)
            self.scan_history_dialog.show()
            self.scan_history_dialog.resize(380, 320)
            scan_history_action.setChecked(True)
        else:
            # If already open, bring it to the front
            self.scan_history_dialog.raise_()
            self.scan_history_dialog.activateWindow()
            scan_history_action.setChecked(True)  # keep it toggle

    @SafeSlot(dict, dict)
    def _on_history_scan_selected(self, content: dict, metadata: dict):
        """Track the scan selected in the scan history browser."""
        self._selected_history_scan_id = content["scan_id"]

    @SafeSlot()
    def _on_history_scan_deselected(self):
        """Clear the tracked scan when no scan is selected in the scan history browser."""
        self._selected_history_scan_id = None

    @SafeSlot()
    def _request_history_plot(self):
        """Plot the currently configured devices for the scan selected in the history browser."""
        if self._selected_history_scan_id is None:
            logger.info("No scan selected in the scan history browser; skipping plot request.")
            return
        self.update_with_scan_history(scan_id=self._selected_history_scan_id)

    def _scan_history_closed(self):
        """
        Slot for when the scan history dialog is closed.
        """
        if self.scan_history_dialog is None:
            return
        self.scan_history_widget.close()
        self.scan_history_widget.deleteLater()
        self.scan_history_widget = None
        self.scan_history_dialog.deleteLater()
        self.scan_history_dialog = None
        self._selected_history_scan_id = None
        self.toolbar.components.get_action("scan_history").action.setChecked(False)

    def _heatmap_dialog_closed(self):
        """
        Slot for when the heatmap settings dialog is closed.
        """
        self.heatmap_dialog = None
        self.toolbar.components.get_action("heatmap_settings").action.setChecked(False)

    def _cleanup_data_api_subscription(self) -> None:
        if self._data_subscription is None:
            return
        try:
            self.bec_dispatcher.disconnect_data_subscription(self._data_subscription)
        finally:
            self._data_subscription = None

    def _config_sources(self) -> list[SourceKey] | None:
        if self._image_config is None:
            return None
        try:
            return [
                (self._image_config.device_x.device, self._image_config.device_x.signal),
                (self._image_config.device_y.device, self._image_config.device_y.signal),
                (self._image_config.device_z.device, self._image_config.device_z.signal),
            ]
        except AttributeError:
            return None

    def _setup_data_api_subscription(self, scan: str = ScanTarget.LIVE) -> None:
        self._cleanup_data_api_subscription()
        self._data_subscription_scope = scan
        # The columns of the previous binding are not those of this scan or these sources:
        # a redraw before the new subscription delivered must not show them as its data.
        self._last_columns = None

        if scan == ScanTarget.LIVE and self._history_scan_id is not None:
            return
        sources = self._config_sources()
        if sources is None or not all(dev for dev, _ in sources):
            return

        try:
            self._data_subscription = self.bec_dispatcher.connect_data_subscription(
                self._on_data_update, sources=sources, scan=scan, update_rate=self.update_rate
            )
        except Exception as exc:
            logger.warning(f"Failed to configure heatmap data-api subscription: {exc}")
            self._cleanup_data_api_subscription()
            return
        self._warn_if_unaligned(list(dict.fromkeys(sources)), scan)

    @SafeSlot(dict, dict)
    def on_scan_status(self, msg: dict, meta: dict):
        """
        Initial scan status message handler, which is triggered at the begging and end of scan.

        Args:
            msg(dict): The message content.
            meta(dict): The message metadata.
        """
        if self._history_scan_id is not None:
            return
        current_scan_id = msg.get("scan_id", None)
        if current_scan_id is None:
            return
        if self._ignores_scan_status(msg):
            return  # a scan of another queue, or a late status of the scan before
        if current_scan_id != self.scan_id:
            self._move_to_scan(current_scan_id)
            if self._data_subscription is None or self._data_subscription_scope != ScanTarget.LIVE:
                # The widget started idle and bound to the latest finished
                # scan (or has no subscription yet); a scan is running now, so
                # switch to a live-follow subscription.
                self._setup_data_api_subscription()

    def _move_to_scan(self, scan_id: str) -> None:
        """Make ``scan_id`` the scan of the plot: the image and the scan it is drawn for."""
        self._invalidate_interpolation_generation()  # pending work is of the scan before
        self.reset()
        self.new_scan.emit()
        self.new_scan_id.emit(scan_id)
        self.old_scan_id = self.scan_id
        super()._move_to_scan(scan_id)

    @SafeSlot(object)
    def _on_data_update(self, update: SubscriptionUpdate) -> None:
        """
        Render one columnar DataAPI update (live or history).

        Args:
            update (SubscriptionUpdate): Aligned full-state snapshot.
        """
        sources = self._config_sources()
        if sources is None or self._data_subscription is None:
            return
        if self._history_scan_id is not None and update.scan_id != self._history_scan_id:
            return
        if self._data_subscription_scope == ScanTarget.LIVE and not self._take_live_update(update):
            return  # an older scan than the one this plot is on
        if self._alignment_binding_changed(update):
            self._warn_if_unaligned(list(dict.fromkeys(sources)), self._data_subscription_scope)
        columns = update.aligned()
        try:
            expanded = expand_sample_columns(*(columns[tuple(source)] for source in sources[:3]))
        except KeyError:
            return
        if expanded is None:
            logger.warning("x, y and z carry different numbers of samples per row; skipping.")
            return
        x_data, y_data, z_data = expanded
        if not x_data:
            return
        self._render_columns(x_data, y_data, z_data)

    @SafeSlot()
    def update_plot(self, _=None) -> None:
        """
        Re-render the last received data columns.

        All data flows through the DataAPI subscription; this slot only
        re-applies the most recent columns after a display-property change
        (color map, interpolation, labels).
        """
        if self._last_columns is None:
            return
        x_data, y_data, z_data = self._last_columns
        self._render_columns(x_data, y_data, z_data)

    def _render_columns(
        self, x_data: list[float] | None, y_data: list[float] | None, z_data: list[float] | None
    ) -> None:
        """
        Render one aligned x/y/z column set into the heatmap image.
        """
        self._last_columns = (x_data, y_data, z_data)
        if x_data is None or y_data is None or z_data is None:
            logger.warning("x, y, or z data is None; skipping update.")
            return
        if len(x_data) != len(y_data) or len(x_data) != len(z_data):
            logger.warning(
                "x, y, and z data lengths do not match; skipping update. "
                f"Lengths: x={len(x_data)}, y={len(y_data)}, z={len(z_data)}"
            )
            return

        if hasattr(self.scan_item, "status_message"):
            scan_msg = self.scan_item.status_message
        elif hasattr(self.scan_item, "metadata"):
            bec_metadata = self.scan_item.metadata["bec"]
            status = bec_metadata["status"]
            scan_id = bec_metadata["scan_id"]
            scan_name = bec_metadata["scan_name"]
            scan_type = bec_metadata["scan_type"]
            scan_number = bec_metadata["scan_number"]
            request_inputs = bec_metadata["request_inputs"]
            if "arg_bundle" in request_inputs and isinstance(request_inputs["arg_bundle"], str):
                # Convert the arg_bundle from a JSON string to a dictionary
                request_inputs["arg_bundle"] = json.loads(request_inputs["arg_bundle"])
            positions = bec_metadata.get("positions", [])
            positions = positions.tolist() if isinstance(positions, np.ndarray) else positions

            scan_msg = messages.ScanStatusMessage(
                status=status,
                scan_id=scan_id,
                scan_name=scan_name,
                scan_number=scan_number,
                scan_type=scan_type,
                request_inputs=request_inputs,
                info={"positions": positions},
            )
        else:
            scan_msg = None

        if scan_msg is None:
            logger.warning("Scan message is None; skipping update.")
            return
        self.status_message = scan_msg
        self.redraw_config_label()

        if self._is_grid_scan_supported(scan_msg):
            img, transform = self.get_grid_scan_image(z_data, scan_msg)
            self._apply_image_update(img, transform)
            return

        if len(z_data) < 4:
            # LinearNDInterpolator requires at least 4 points to interpolate
            logger.warning("Not enough data points to interpolate; skipping update.")
            return
        if not self._can_interpolate(x_data, y_data, self._image_config.interpolation):
            # E.g. the first row of a raster: the next rows give the image its extent.
            logger.info("The data points do not span an image yet; skipping update.")
            return

        self._request_step_scan_interpolation(x_data, y_data, z_data, scan_msg)

    def _apply_image_update(self, img: np.ndarray | None, transform: QTransform | None):
        """Apply interpolated image and transform to the heatmap display.

        This method updates the main image with the computed data and emits
        the image_updated signal. Color bar signals are temporarily blocked
        during the update to prevent cascading updates.

        Args:
            img(np.ndarray): The interpolated image data, or None if unavailable
            transform(QTransform): QTransform mapping pixel to world coordinates, or None if unavailable
        """
        if img is None or transform is None:
            logger.warning("Image data is None; skipping update.")
            return

        if self._color_bar is not None:
            self._color_bar.blockSignals(True)
        if self.main_image is None:
            logger.warning("Main image item is None; cannot update image.")
            return
        self.main_image.set_data(img, transform=transform)
        if self._color_bar is not None:
            self._color_bar.blockSignals(False)
        # Crosshair labels and pinned profiles refresh via image_updated
        # (ImageBase._on_image_updated_refresh).
        self.image_updated.emit()

    def _request_step_scan_interpolation(
        self,
        x_data: list[float],
        y_data: list[float],
        z_data: list[float],
        msg: messages.ScanStatusMessage,
    ):
        """Request step-scan interpolation in a background thread.

        If a thread is already running, the request is queued as a pending request
        and will be processed when the current interpolation completes.

        Args:
            x_data(list[float]): X coordinates of data points
            y_data(list[float]): Y coordinates of data points
            z_data(list[float]): Z values at each point
            msg(messages.ScanStatusMessage): Scan status message containing scan metadata
        """
        request = _InterpolationRequest(
            x_data=list(x_data),
            y_data=list(y_data),
            z_data=list(z_data),
            data_version=len(z_data),
            scan_id=msg.scan_id,
            interpolation=self._image_config.interpolation,
            oversampling_factor=self._image_config.oversampling_factor,
        )

        if self._interpolation_worker is not None and self._interpolation_worker.is_processing:
            self._pending_interpolation_request = request
            return

        self._start_step_scan_interpolation(request)

    def _ensure_interpolation_thread(self):
        if self._interpolation_thread is None:
            self._interpolation_thread = QThread()
            self._interpolation_worker = _StepInterpolationWorker()
            self._interpolation_worker.moveToThread(self._interpolation_thread)
            self.interpolation_requested.connect(
                self._interpolation_worker.process, Qt.ConnectionType.QueuedConnection
            )
            self._interpolation_worker.finished.connect(
                self._on_interpolation_finished, Qt.ConnectionType.QueuedConnection
            )
            self._interpolation_worker.failed.connect(
                self._on_interpolation_failed, Qt.ConnectionType.QueuedConnection
            )
        if self._interpolation_thread is not None and not self._interpolation_thread.isRunning():
            self._interpolation_thread.start()

    def _start_step_scan_interpolation(self, request: _InterpolationRequest):
        # data_version = len(z_data) at the time of the request; keep the latest to gate results.
        self._ensure_interpolation_thread()
        if self._interpolation_thread is not None and not self._interpolation_thread.isRunning():
            self._interpolation_thread.start()
        self._latest_interpolation_version = request.data_version
        self.interpolation_requested.emit(request, request.data_version)

    def _on_interpolation_finished(
        self, img: np.ndarray, transform: QTransform, data_version: int, scan_id: str
    ):
        # Only accept results that match the latest dispatched version for the active scan.
        if data_version == self._latest_interpolation_version and scan_id == self.scan_id:
            self._apply_image_update(img, transform)
        else:
            logger.info("Discarding outdated interpolation result.")
        self._maybe_start_pending_interpolation()

    def _on_interpolation_failed(self, error: str, data_version: int, scan_id: str):
        logger.warning(f"Interpolation failed for scan {scan_id} (version {data_version}): {error}")
        self._maybe_start_pending_interpolation()

    def _finish_interpolation_thread(self):
        self._pending_interpolation_request = None
        if self._interpolation_worker is not None:
            try:
                self.interpolation_requested.disconnect(self._interpolation_worker.process)
            except (TypeError, RuntimeError) as ext:
                logger.warning(f"Processing thread already disconnected: {ext}")
                pass
            self._interpolation_worker.deleteLater()
            self._interpolation_worker = None
        if self._interpolation_thread is not None:
            if self._interpolation_thread.isRunning():
                self._interpolation_thread.quit()
                if not self._interpolation_thread.wait(3000):  # 3s timeout
                    logger.error(
                        f"Interpolation thread of widget {self.gui_id} did not stop within timeout 3s; leaving it dangling."
                    )
            self._interpolation_thread.deleteLater()
            self._interpolation_thread = None
        logger.info(f"Interpolation thread finished of widget {self.gui_id}")

    def _maybe_start_pending_interpolation(self):
        if self._pending_interpolation_request is None:
            return
        if self._pending_interpolation_request.scan_id != self.scan_id:
            self._pending_interpolation_request = None
            return
        if self._interpolation_worker is not None and self._interpolation_worker.is_processing:
            return

        pending = self._pending_interpolation_request
        self._pending_interpolation_request = None
        self._start_step_scan_interpolation(pending)

    def _cancel_interpolation(self):
        """Cancel any pending interpolation request without invalidating in-flight work.

        This clears the pending request queue but does not invalidate in-flight work,
        allowing any currently running interpolation to complete and update the display
        if it matches the current scan.
        """
        self._pending_interpolation_request = None
        # Do not change the active data version so an in-flight worker can still deliver.

    def _invalidate_interpolation_generation(self):
        """Invalidate all pending interpolation results and ignore in-flight updates."""
        self._pending_interpolation_request = None
        self._latest_interpolation_version = -1

    def redraw_config_label(self):
        scan_msg = self.status_message
        if scan_msg is None:
            return

        # Indicate whether the widget follows the live acquisition or is pinned to a history scan
        mode = "history" if self._history_scan_id is not None else "live"
        extra_rows = []
        if scan_msg.scan_name != "grid_scan" or self._image_config.enforce_interpolation:
            extra_rows.extend(
                [
                    ("Interpolation", self._image_config.interpolation),
                    ("Oversampling", f"{self._image_config.oversampling_factor}x"),
                ]
            )
        self.set_scan_info(
            scan_number=scan_msg.scan_number,
            scan_name=scan_msg.scan_name,
            mode=mode,
            extra_rows=extra_rows,
        )

    def get_image_data(
        self,
        x_data: list[float] | None = None,
        y_data: list[float] | None = None,
        z_data: list[float] | None = None,
    ) -> tuple[np.ndarray | None, QTransform | None]:
        """
        Get the image data for the heatmap. Depending on the scan type, it will
        either pre-allocate the grid (grid_scan) or interpolate the data (step scan).

        Args:
            x_data (np.ndarray): The x data.
            y_data (np.ndarray): The y data.
            z_data (np.ndarray): The z data.

        Returns:
            tuple[np.ndarray, QTransform]: The image data and the QTransform.
        """
        msg = self.status_message
        if x_data is None or y_data is None or z_data is None or msg is None:
            logger.warning("x, y, or z data is None; skipping update.")
            return None, None

        if self._is_grid_scan_supported(msg):
            return self.get_grid_scan_image(z_data, msg)
        if len(z_data) < 4 or not self._can_interpolate(
            x_data, y_data, self._image_config.interpolation
        ):
            # LinearNDInterpolator requires at least 4 points that do not lie on one line
            return None, None
        return self.get_step_scan_image(x_data, y_data, z_data)

    @staticmethod
    def _can_interpolate(
        x_data: list[float], y_data: list[float], interpolation_method: str
    ) -> bool:
        """
        Whether the points can be turned into an image with the given method.

        ``linear`` and ``clough`` triangulate the points, which needs points that span an
        area: on one line there is nothing to triangulate. ``nearest`` needs no
        triangulation, only an image with an extent in x and in y, so points on a
        diagonal are fine for it and points on one row or column are not.

        Args:
            x_data: X coordinates of the data points.
            y_data: Y coordinates of the data points.
            interpolation_method (str): One of 'linear', 'nearest', or 'clough'.

        Returns:
            bool: False while the points give no image.
        """
        points = np.column_stack((x_data, y_data)).astype(float)
        spread = np.ptp(points, axis=0)
        if not np.all(spread > 0):
            return False
        if interpolation_method == "nearest":
            return True
        # Rank 2 relative to the extent of the points; far above the round-off of real
        # positions.
        centered = (points - points.mean(axis=0)) / spread.max()
        return int(np.linalg.matrix_rank(centered, tol=1e-9)) == 2

    def _is_grid_scan_supported(self, msg: messages.ScanStatusMessage) -> bool:
        """Check if the scan can use optimized grid_scan rendering.

        Grid scans can avoid interpolation if both X and Y devices match
        the configured devices and interpolation is not enforced.

        Args:
            msg(messages.ScanStatusMessage): Scan status message containing scan metadata

        Returns:
            True if grid_scan optimization is applicable, False otherwise
        """
        if msg.scan_name != "grid_scan" or self._image_config.enforce_interpolation:
            return False

        signal_x = self._image_config.device_x.signal
        signal_y = self._image_config.device_y.signal
        return (
            signal_x in msg.request_inputs["arg_bundle"]
            and signal_y in msg.request_inputs["arg_bundle"]
        )

    def get_grid_scan_image(
        self, z_data: list[float], msg: messages.ScanStatusMessage
    ) -> tuple[np.ndarray, QTransform]:
        """
        Get the image data for a grid scan.
        Args:
            z_data (np.ndarray): The z data.
            msg (messages.ScanStatusMessage): The scan status message.

        Returns:
            tuple[np.ndarray, QTransform]: The image data and the QTransform.
        """

        args = self.arg_bundle_to_dict(4, msg.request_inputs["arg_bundle"])

        signal_x = self._image_config.device_x.signal
        signal_y = self._image_config.device_y.signal
        shape = (args[signal_x][-1], args[signal_y][-1])

        data = self.main_image.raw_data

        if data is None or data.shape != shape:
            data = np.empty(shape)
            data.fill(np.nan)
        elif self.reload:
            data.fill(np.nan)

        snaked = msg.request_inputs["kwargs"].get("snaked", True)

        fast_entry, slow_entry = (
            msg.request_inputs["arg_bundle"][0],
            msg.request_inputs["arg_bundle"][4],
        )

        scan_pos = np.asarray(msg.info["positions"], dtype=float)
        relative = bool(msg.request_inputs["kwargs"].get("relative", False))

        def _axis_column(entry: str) -> int:
            return 0 if entry == slow_entry else 1

        def _axis_levels(entry: str, npts: int) -> np.ndarray:
            start, stop = args[entry][:2]
            if relative:
                origin = float(scan_pos[0, _axis_column(entry)] - start)
                return origin + np.linspace(start, stop, npts)
            return np.linspace(start, stop, npts)

        x_levels = _axis_levels(signal_x, shape[0])
        y_levels = _axis_levels(signal_y, shape[1])

        pixel_size_x = (
            float(x_levels[-1] - x_levels[0]) / max(shape[0] - 1, 1) if shape[0] > 1 else 1.0
        )
        pixel_size_y = (
            float(y_levels[-1] - y_levels[0]) / max(shape[1] - 1, 1) if shape[1] > 1 else 1.0
        )

        transform = QTransform()
        transform.scale(pixel_size_x, pixel_size_y)
        transform.translate(x_levels[0] / pixel_size_x - 0.5, y_levels[0] / pixel_size_y - 0.5)

        # Fill the data array with the z values
        if self._grid_index is None or self.reload:
            self._grid_index = 0
            self.reload = False

        for i in range(self._grid_index, len(z_data)):
            slow_i, fast_i = divmod(i, args[fast_entry][-1])
            if snaked and (slow_i % 2 == 1):
                fast_i = args[fast_entry][-1] - 1 - fast_i

            if signal_x == fast_entry:
                x_i, y_i = fast_i, slow_i
            else:
                x_i, y_i = slow_i, fast_i

            data[x_i, y_i] = z_data[i]
        self._grid_index = len(z_data)
        return data, transform

    def get_step_scan_image(
        self, x_data: list[float], y_data: list[float], z_data: list[float]
    ) -> tuple[np.ndarray, QTransform]:
        """
        Get the image data for an arbitrary step scan.

        Args:
            x_data (list[float]): The x data.
            y_data (list[float]): The y data.
            z_data (list[float]): The z data.

        Returns:
            tuple[np.ndarray, QTransform]: The image data and the QTransform.
        """
        return self.compute_step_scan_image(
            x_data=x_data,
            y_data=y_data,
            z_data=z_data,
            oversampling_factor=self._image_config.oversampling_factor,
            interpolation_method=self._image_config.interpolation,
        )

    @staticmethod
    def compute_step_scan_image(
        x_data: list[float] | np.ndarray,
        y_data: list[float] | np.ndarray,
        z_data: list[float] | np.ndarray,
        oversampling_factor: float,
        interpolation_method: str,
    ) -> tuple[np.ndarray, QTransform]:
        """Compute interpolated heatmap image from step-scan data.

        This static method is suitable for execution in a background thread
        as it doesn't access any instance state.

        Args:
            x_data(list[float]): X coordinates of data points
            y_data(list[float]): Y coordinates of data points
            z_data(list[float]): Z values at each point
            oversampling_factor(float): Grid resolution multiplier (>1.0 for higher resolution)
            interpolation_method(str): One of 'linear', 'nearest', or 'clough'

        Returns:
            (tuple[np.ndarray, QTransform]):Tuple of (interpolated_grid, transform) where transform maps pixel to world coordinates
        """
        xy_data = np.column_stack((x_data, y_data))
        grid_x, grid_y, transform = Heatmap.build_image_grid(
            positions=xy_data, oversampling_factor=oversampling_factor
        )

        if interpolation_method == "linear":
            interp = LinearNDInterpolator(xy_data, z_data)
        elif interpolation_method == "nearest":
            interp = NearestNDInterpolator(xy_data, z_data)
        elif interpolation_method == "clough":
            interp = CloughTocher2DInterpolator(xy_data, z_data)
        else:  # pragma: no cover - guarded by validation
            raise ValueError(
                "Interpolation method must be either 'linear', 'nearest', or 'clough'."
            )
        grid_z = interp(grid_x, grid_y)

        return grid_z, transform

    def get_image_grid(self, positions) -> tuple[np.ndarray, np.ndarray, QTransform]:
        """
        LRU-cached calculation of the grid for the image. The lru cache is indexed by the scan_id
        to avoid recalculating the grid for the same scan.

        Args:
            positions: positions of the data points.

        Returns:
            tuple[np.ndarray, np.ndarray, QTransform]: The grid x and y coordinates and the QTransform.
        """
        return self.build_image_grid(
            positions=positions, oversampling_factor=self._image_config.oversampling_factor
        )

    @staticmethod
    def build_image_grid(
        positions: np.ndarray, oversampling_factor: float
    ) -> tuple[np.ndarray, np.ndarray, QTransform]:
        """Build an interpolation grid covering the data positions.

        Args:
            positions: (N, 2) array of (x, y) coordinates
            oversampling_factor: Grid resolution multiplier (>1.0 for higher resolution)

        Returns:
            Tuple of (grid_x, grid_y, transform) where grid_x/grid_y are meshgrids
            for interpolation and transform maps pixel to world coordinates
        """
        base_width, base_height = Heatmap.estimate_image_resolution(positions)
        width = max(1, int(base_width * oversampling_factor))
        height = max(1, int(base_height * oversampling_factor))

        grid_x, grid_y = np.mgrid[
            min(positions[:, 0]) : max(positions[:, 0]) : width * 1j,
            min(positions[:, 1]) : max(positions[:, 1]) : height * 1j,
        ]

        x_min, x_max = min(positions[:, 0]), max(positions[:, 0])
        y_min, y_max = min(positions[:, 1]), max(positions[:, 1])
        # The grid has width (height) samples from min to max, so width - 1 steps between
        # them: pixel i is centred on sample i, the outermost on the outermost points.
        x_scale = (x_max - x_min) / (width - 1) if width > 1 and x_max > x_min else 1.0
        y_scale = (y_max - y_min) / (height - 1) if height > 1 and y_max > y_min else 1.0

        transform = QTransform()
        transform.scale(x_scale, y_scale)
        transform.translate(x_min / x_scale - 0.5, y_min / y_scale - 0.5)

        return grid_x, grid_y, transform

    @staticmethod
    def estimate_image_resolution(coords: np.ndarray) -> tuple[int, int]:
        """
        Estimate the number of pixels needed for the image based on the coordinates.

        Args:
            coords (np.ndarray): The coordinates of the points.

        Returns:
            tuple[int, int]: The estimated width and height of the image."""
        if coords.ndim != 2 or coords.shape[1] != 2:
            raise ValueError("Input must be an (m x 2) array of (x, y) coordinates.")

        x_min, x_max = coords[:, 0].min(), coords[:, 0].max()
        y_min, y_max = coords[:, 1].min(), coords[:, 1].max()

        tree = cKDTree(coords)
        distances, _ = tree.query(coords, k=2)
        distances = distances[:, 1]  # Get the second nearest neighbor distance
        avg_distance = np.mean(distances)

        width_extent = x_max - x_min
        height_extent = y_max - y_min

        # Calculate the number of pixels needed based on the average distance
        width_pixels = int(np.ceil(width_extent / avg_distance))
        height_pixels = int(np.ceil(height_extent / avg_distance))

        return max(1, width_pixels), max(1, height_pixels)

    @staticmethod
    def arg_bundle_to_dict(bundle_size: int, args: list) -> dict:
        """
        Convert the argument bundle to a dictionary.

        Args:
            bundle_size (int): The size of each argument bundle.
            args (list): The argument bundle.

        Returns:
            dict: The dictionary representation of the argument bundle.
        """
        params = {}
        for cmds in partition(bundle_size, args):
            params[cmds[0]] = list(cmds[1:])
        return params

    def reset(self):
        self._cancel_interpolation()
        self._grid_index = None
        # The image is cleared: a redraw must not bring the columns of the scan before back.
        self._last_columns = None
        self.main_image.clear()
        if self.crosshair is not None:
            self.crosshair.reset()
        super().reset()

    ################################################################################
    # Widget Specific Properties
    ################################################################################

    @SafeProperty(str)
    def device_x(self) -> str:
        """Device name for the X axis."""
        if self._image_config.device_x is None:
            return ""
        return self._image_config.device_x.device or ""

    @device_x.setter
    def device_x(self, device_name: str) -> None:
        """
        Set the X device name.

        Args:
            device_name(str): Device name for the X axis
        """
        device_name = device_name or ""

        # Get current entry or validate
        if device_name:
            try:
                signal = self.entry_validator.validate_signal(device_name, None)
                self._image_config.device_x = HeatmapDeviceSignal(device=device_name, signal=signal)
                self.property_changed.emit("device_x", device_name)
                self.update_labels()  # Update axis labels
                self._try_auto_plot()
            except Exception:
                pass  # Silently fail if device is not available yet
        else:
            self._image_config.device_x = None
            self.property_changed.emit("device_x", "")
            self.update_labels()  # Clear axis labels

    @SafeProperty(str)
    def signal_x(self) -> str:
        """Signal entry for the X axis device."""
        if self._image_config.device_x is None:
            return ""
        return self._image_config.device_x.signal or ""

    @signal_x.setter
    def signal_x(self, entry: str) -> None:
        """
        Set the X device entry.

        Args:
            entry(str): Signal entry for the X axis device
        """
        if not entry:
            return

        if self._image_config.device_x is None:
            logger.warning("Cannot set signal_x without device_x set first.")
            return

        device_name = self._image_config.device_x.device
        try:
            # Validate the entry for this device
            validated_signal = self.entry_validator.validate_signal(device_name, entry)
            self._image_config.device_x = HeatmapDeviceSignal(
                device=device_name, signal=validated_signal
            )
            self.property_changed.emit("signal_x", validated_signal)
            self.update_labels()  # Update axis labels
            self._try_auto_plot()
        except Exception:
            pass  # Silently fail if validation fails

    @SafeProperty(str)
    def device_y(self) -> str:
        """Device name for the Y axis."""
        if self._image_config.device_y is None:
            return ""
        return self._image_config.device_y.device or ""

    @device_y.setter
    def device_y(self, device_name: str) -> None:
        """
        Set the Y device name.

        Args:
            device_name(str): Device name for the Y axis
        """
        device_name = device_name or ""

        # Get current entry or validate
        if device_name:
            try:
                signal = self.entry_validator.validate_signal(device_name, None)
                self._image_config.device_y = HeatmapDeviceSignal(device=device_name, signal=signal)
                self.property_changed.emit("device_y", device_name)
                self.update_labels()  # Update axis labels
                self._try_auto_plot()
            except Exception:
                pass  # Silently fail if device is not available yet
        else:
            self._image_config.device_y = None
            self.property_changed.emit("device_y", "")
            self.update_labels()  # Clear axis labels

    @SafeProperty(str)
    def signal_y(self) -> str:
        """Signal entry for the Y axis device."""
        if self._image_config.device_y is None:
            return ""
        return self._image_config.device_y.signal or ""

    @signal_y.setter
    def signal_y(self, entry: str) -> None:
        """
        Set the Y device entry.

        Args:
            entry(str): Signal entry for the Y axis device
        """
        if not entry:
            return

        if self._image_config.device_y is None:
            logger.warning("Cannot set signal_y without device_y set first.")
            return

        device_name = self._image_config.device_y.device
        try:
            # Validate the entry for this device
            validated_signal = self.entry_validator.validate_signal(device_name, entry)
            self._image_config.device_y = HeatmapDeviceSignal(
                device=device_name, signal=validated_signal
            )
            self.property_changed.emit("signal_y", validated_signal)
            self.update_labels()  # Update axis labels
            self._try_auto_plot()
        except Exception as e:
            logger.debug(f"Y device entry validation failed: {e}")
            pass  # Silently fail if validation fails

    @SafeProperty(str)
    def device_z(self) -> str:
        """Device name for the Z (color) axis."""
        if self._image_config.device_z is None:
            return ""
        return self._image_config.device_z.device or ""

    @device_z.setter
    def device_z(self, device_name: str) -> None:
        """
        Set the Z device name.

        Args:
            device_name(str): Device name for the Z axis
        """
        device_name = device_name or ""

        # Get current entry or validate
        if device_name:
            try:
                signal = self.entry_validator.validate_signal(device_name, None)
                self._image_config.device_z = HeatmapDeviceSignal(device=device_name, signal=signal)
                self.property_changed.emit("device_z", device_name)
                self.update_labels()  # Update axis labels (title)
                self._try_auto_plot()
            except Exception as e:
                logger.debug(f"Z device name validation failed: {e}")
                pass  # Silently fail if device is not available yet
        else:
            self._image_config.device_z = None
            self.property_changed.emit("device_z", "")
            self.update_labels()  # Clear axis labels

    @SafeProperty(str)
    def signal_z(self) -> str:
        """Signal entry for the Z (color) axis device."""
        if self._image_config.device_z is None:
            return ""
        return self._image_config.device_z.signal or ""

    @signal_z.setter
    def signal_z(self, entry: str) -> None:
        """
        Set the Z device entry.

        Args:
            entry(str): Signal entry for the Z axis device
        """
        if not entry:
            return

        if self._image_config.device_z is None:
            logger.warning("Cannot set signal_z without device_z set first.")
            return

        device_name = self._image_config.device_z.device
        try:
            # Validate the entry for this device
            validated_signal = self.entry_validator.validate_signal(device_name, entry)
            self._image_config.device_z = HeatmapDeviceSignal(
                device=device_name, signal=validated_signal
            )
            self.property_changed.emit("signal_z", validated_signal)
            self.update_labels()  # Update axis labels (title)
            self._try_auto_plot()
        except Exception as e:
            logger.debug(f"Z device entry validation failed: {e}")
            pass  # Silently fail if validation fails

    def _try_auto_plot(self) -> None:
        """
        Attempt to automatically call plot() if all three devices are set.
        Similar to waveform's approach but requires all three devices.
        """
        has_x = self._image_config.device_x is not None
        has_y = self._image_config.device_y is not None
        has_z = self._image_config.device_z is not None

        if has_x and has_y and has_z:
            device_x = self._image_config.device_x.device
            signal_x = self._image_config.device_x.signal
            device_y = self._image_config.device_y.device
            signal_y = self._image_config.device_y.signal
            device_z = self._image_config.device_z.device
            signal_z = self._image_config.device_z.signal
            try:
                self.plot(
                    device_x=device_x,
                    device_y=device_y,
                    device_z=device_z,
                    signal_x=signal_x,
                    signal_y=signal_y,
                    signal_z=signal_z,
                    validate_bec=False,  # Don't validate - entries already validated
                    scan_id=self._history_scan_id,
                )
            except Exception as e:
                logger.debug(f"Auto-plot failed: {e}")
                pass  # Silently fail if plot cannot be called yet

    @SafeProperty(str)
    def history_scan_id(self) -> str:
        """
        The stored scan the heatmap is pinned to, or empty when it follows the running scan.

        A pinned heatmap keeps showing its scan while other scans run, and the pin is saved with
        the profile. Set a scan id to pin it, or an empty string to follow the running scan again.
        """
        return self._history_scan_id or ""

    @history_scan_id.setter
    def history_scan_id(self, scan_id: str) -> None:
        """
        Show a stored scan, and keep showing it while other scans run; saved with a profile.

        Args:
            scan_id(str): The scan's id, or empty to follow the running scan again.
        """
        scan_id = scan_id or None
        if scan_id == self._history_scan_id:
            return
        self._history_scan_id = scan_id
        self.property_changed.emit("history_scan_id", scan_id or "")
        if self._config_sources() is None:
            return  # without its three devices the heatmap binds when they are set
        if scan_id is None:
            self._start_data_feed()
            self.heatmap_property_changed.emit()
        else:
            self.update_with_scan_history(scan_id=scan_id)

    @SafeProperty(str)
    def interpolation_method(self) -> str:
        """
        The interpolation method used for the heatmap.
        """
        return self._image_config.interpolation

    @interpolation_method.setter
    def interpolation_method(self, value: str):
        """
        Set the interpolation method for the heatmap.
        Args:
            value(str): The interpolation method, either 'linear' or 'nearest'.
        """
        if value not in ["linear", "nearest"]:
            raise ValueError("Interpolation method must be either 'linear' or 'nearest'.")
        self._image_config.interpolation = value
        self.heatmap_property_changed.emit()

    @SafeProperty(float)
    def oversampling_factor(self) -> float:
        """
        The oversampling factor for grid resolution.
        """
        return self._image_config.oversampling_factor

    @oversampling_factor.setter
    def oversampling_factor(self, value: float):
        """
        Set the oversampling factor for grid resolution.
        Args:
            value(float): The oversampling factor (1.0 = no oversampling, 2.0 = 2x resolution).
        """
        if value <= 0:
            raise ValueError("Oversampling factor must be greater than 0.")
        self._image_config.oversampling_factor = value
        self.heatmap_property_changed.emit()

    @SafeProperty(bool)
    def enforce_interpolation(self) -> bool:
        """
        Whether to enforce interpolation even for grid scans.
        """
        return self._image_config.enforce_interpolation

    @enforce_interpolation.setter
    def enforce_interpolation(self, value: bool):
        """
        Set whether to enforce interpolation even for grid scans.

        Args:
            value(bool): Whether to enforce interpolation.
        """
        self._image_config.enforce_interpolation = value
        self.heatmap_property_changed.emit()

    ################################################################################
    # Post Processing
    ################################################################################

    @SafeProperty(bool, auto_emit=True)
    def fft(self) -> bool:
        """
        Whether FFT postprocessing is enabled.
        """
        return self.main_image.fft

    @fft.setter
    def fft(self, enable: bool):
        """
        Set FFT postprocessing.

        Args:
            enable(bool): Whether to enable FFT postprocessing.
        """
        self.main_image.fft = enable

    @SafeProperty(bool, auto_emit=True)
    def log(self) -> bool:
        """
        Whether logarithmic scaling is applied.
        """
        return self.main_image.log

    @log.setter
    def log(self, enable: bool):
        """
        Set logarithmic scaling.

        Args:
            enable(bool): Whether to enable logarithmic scaling.
        """
        self.main_image.log = enable

    @SafeProperty(int)
    def num_rotation_90(self) -> int:
        """
        The number of 90° rotations to apply counterclockwise.
        """
        return self.main_image.num_rotation_90

    @num_rotation_90.setter
    def num_rotation_90(self, value: int):
        """
        Set the number of 90° rotations to apply counterclockwise.

        Args:
            value(int): The number of 90° rotations to apply.
        """
        self.main_image.num_rotation_90 = value

    @SafeProperty(bool, auto_emit=True)
    def transpose(self) -> bool:
        """
        Whether the image is transposed.
        """
        return self.main_image.transpose

    @transpose.setter
    def transpose(self, enable: bool):
        """
        Set the image to be transposed.

        Args:
            enable(bool): Whether to enable transposing the image.
        """
        self.main_image.transpose = enable

    def cleanup(self):
        # Stop the data feed first, so no late update restarts the interpolation thread.
        self._cleanup_data_api_subscription()
        self._finish_interpolation_thread()
        if self.scan_history_dialog is not None:
            self.scan_history_dialog.reject()
            self.scan_history_dialog = None
        super().cleanup()


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtWidgets import QApplication

    app = QApplication(sys.argv)
    heatmap = Heatmap()
    heatmap.plot(device_x="samx", device_y="samy", device_z="bpm4i", oversampling_factor=5.0)
    heatmap.show()
    sys.exit(app.exec_())
