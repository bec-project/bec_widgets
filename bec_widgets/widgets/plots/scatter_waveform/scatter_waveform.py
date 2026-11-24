from __future__ import annotations

from bec_lib import bec_logger
from bec_lib.data_api import ScanTarget, SourceKey, SubscriptionUpdate
from bec_lib.endpoints import MessageEndpoints
from pydantic import Field, ValidationError, field_validator
from qtpy.QtCore import Signal
from qtpy.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from bec_widgets.utils.bec_connector import ConnectionConfig
from bec_widgets.utils.colors import Colors
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.utils.imported_scans import imported_scan_item
from bec_widgets.utils.qt_data_subscription import QtDataSubscription
from bec_widgets.utils.settings_dialog import SettingsDialog
from bec_widgets.utils.toolbars.toolbar import MaterialIconAction
from bec_widgets.widgets.plots.plot_base import PlotBase, UIMode, expand_sample_columns
from bec_widgets.widgets.plots.scatter_waveform.scatter_curve import (
    ScatterCurve,
    ScatterCurveConfig,
    ScatterDeviceSignal,
)
from bec_widgets.widgets.plots.scatter_waveform.settings.scatter_curve_setting import (
    ScatterCurveSettings,
)

logger = bec_logger.logger


# noinspection PyDataclass
class ScatterWaveformConfig(ConnectionConfig):
    color_map: str | None = Field(
        "plasma",
        description="The color map of the z scaling of scatter waveform.",
        validate_default=True,
    )
    scan_id: str | None = Field(
        None,
        description="The stored scan the plot shows; None follows the running scan, or the "
        "latest one while none runs.",
    )

    model_config: dict = {"validate_assignment": True}
    _validate_color_palette = field_validator("color_map")(Colors.validate_color_map)


class ScatterWaveform(PlotBase):
    PLUGIN = True
    RPC = True
    ICON_NAME = "scatter_plot"
    USER_ACCESS = [
        *PlotBase.USER_ACCESS,
        # Scatter Waveform Specific RPC Access
        "color_map",
        "color_map.setter",
        "plot",
        "update_with_scan_history",
        "clear_all",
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

    new_scan = Signal()
    new_scan_id = Signal(str)
    scatter_waveform_property_changed = Signal()

    def __init__(
        self,
        parent: QWidget | None = None,
        config: ScatterWaveformConfig | None = None,
        client=None,
        gui_id: str | None = None,
        popups: bool = True,
        **kwargs,
    ):
        if config is None:
            config = ScatterWaveformConfig(widget_class=self.__class__.__name__)
        # Specific GUI elements
        self.scatter_dialog = None
        self.scatter_curve_settings = None

        super().__init__(
            parent=parent, config=config, client=client, gui_id=gui_id, popups=popups, **kwargs
        )
        self._main_curve = ScatterCurve(parent_item=self)

        # Scan Data
        self.old_scan_id = None
        self.scan_id = None
        self.scan_item = None

        # Data delivery through the DataAPI; scan_status is only used for
        # per-scan bookkeeping (reset, auto range, new_scan signals).
        self._data_subscription: QtDataSubscription | None = None
        self._data_subscription_scope: str | None = ScanTarget.LIVE
        self.bec_dispatcher.connect_slot(self.on_scan_status, MessageEndpoints.scan_status())

        self._init_scatter_curve_settings()

        # Show toolbar bundles - only include scatter_waveform_settings if not in SIDE mode
        shown_bundles = ["plot_export", "mouse_interaction", "roi", "axis_popup"]
        if self.ui_mode != UIMode.SIDE:
            shown_bundles.insert(0, "scatter_waveform_settings")
        self.toolbar.show_bundles(shown_bundles)

        if not self.config.scan_id:
            self.update_with_scan_history(-1)

    ################################################################################
    # Widget Specific GUI interactions
    ################################################################################

    def _init_scatter_curve_settings(self):
        """
        Initialize the scatter curve settings menu.
        """
        if self.ui_mode == UIMode.SIDE:
            self.scatter_curve_settings = ScatterCurveSettings(
                parent=self, target_widget=self, popup=False
            )
            self.side_panel.add_menu(
                action_id="scatter_curve",
                icon_name="scatter_plot",
                tooltip="Show Scatter Curve Settings",
                widget=self.scatter_curve_settings,
                title="Scatter Curve Settings",
            )
        else:
            scatter_curve_action = MaterialIconAction(
                icon_name="scatter_plot",
                tooltip="Show Scatter Curve Settings",
                checkable=True,
                parent=self,
            )
            self.toolbar.add_action("scatter_waveform_settings", scatter_curve_action)
            scatter_curve_action.action.triggered.connect(self.show_scatter_curve_settings)

    def show_scatter_curve_settings(self):
        """
        Show the scatter curve settings dialog.
        """
        scatter_settings_action = self.toolbar.components.get_action(
            "scatter_waveform_settings"
        ).action
        if self.scatter_dialog is None or not self.scatter_dialog.isVisible():
            scatter_settings = ScatterCurveSettings(parent=self, target_widget=self, popup=True)
            self.scatter_dialog = SettingsDialog(
                self,
                settings_widget=scatter_settings,
                window_title="Scatter Curve Settings",
                modal=False,
            )
            self.scatter_dialog.resize(700, 240)
            # When the dialog is closed, update the toolbar icon and clear the reference
            self.scatter_dialog.finished.connect(self._scatter_dialog_closed)
            self.scatter_dialog.show()
            scatter_settings_action.setChecked(True)
        else:
            # If already open, bring it to the front
            self.scatter_dialog.raise_()
            self.scatter_dialog.activateWindow()
            scatter_settings_action.setChecked(True)  # keep it toggled

    def _scatter_dialog_closed(self):
        """
        Slot for when the scatter curve settings dialog is closed.
        """
        self.scatter_dialog = None
        self.toolbar.components.get_action("scatter_waveform_settings").action.setChecked(False)

    ################################################################################
    # Widget Specific Properties
    ################################################################################
    @property
    def main_curve(self) -> ScatterCurve:
        """The main scatter curve item."""
        return self._main_curve

    @SafeProperty(str)
    def color_map(self) -> str:
        """The color map of the scatter waveform."""
        return self.config.color_map

    @color_map.setter
    def color_map(self, value: str):
        """
        Set the color map of the scatter waveform.

        Args:
            value(str): The color map to set.
        """
        try:
            self.config.color_map = value
            self.main_curve.color_map = value
            self.scatter_waveform_property_changed.emit()
        except ValidationError:
            return

    ################################################################################
    # High Level methods for API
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
        label: str | None = None,
        validate_bec: bool = True,
        scan_id: str | None = None,
    ) -> ScatterCurve:
        """
        Plot the data from the device signals.

        Args:
            device_x (str): The name of the x device signal.
            device_y (str): The name of the y device signal.
            device_z (str): The name of the z device signal.
            signal_x (None | str): The x entry of the device signal.
            signal_y (None | str): The y entry of the device signal.
            signal_z (None | str): The z entry of the device signal.
            color_map (str | None): The color map of the scatter waveform.
            label (str | None): The label of the curve.
            validate_bec (bool): Whether to validate the device signals with current BEC instance.
            scan_id (str | None): A stored scan to show, and keep showing while other scans
                run; the pin is saved with the profile. None follows the running scan, or the
                latest one while none runs.

        Returns:
            ScatterCurve: The scatter curve object.
        """

        if validate_bec:
            signal_x = self.entry_validator.validate_signal(device_x, signal_x)
            signal_y = self.entry_validator.validate_signal(device_y, signal_y)
            signal_z = self.entry_validator.validate_signal(device_z, signal_z)

        if color_map is not None:
            try:
                self.config.color_map = color_map
            except ValidationError:
                raise ValueError(
                    f"Invalid color map '{color_map}'. Using previously defined color map '{self.config.color_map}'."
                )

        if label is None:
            label = f"{device_z}-{signal_z}"

        config = ScatterCurveConfig(
            parent_id=self.gui_id,
            label=label,
            color_map=color_map,
            device_x=ScatterDeviceSignal(device=device_x, signal=signal_x),
            device_y=ScatterDeviceSignal(device=device_y, signal=signal_y),
            device_z=ScatterDeviceSignal(device=device_z, signal=signal_z),
        )

        self.config.scan_id = scan_id or None

        # Add Curve
        self._add_main_scatter_curve(config)

        self.scatter_waveform_property_changed.emit()

        return self._main_curve

    def _add_main_scatter_curve(self, config: ScatterCurveConfig):
        """
        Add the main scatter curve to the plot.

        Args:
            config(ScatterCurveConfig): The configuration of the scatter curve.
        """
        # To have only one main curve
        if self._main_curve is not None:
            self.rpc_register.remove_rpc(self._main_curve)
            self.rpc_register.broadcast()
            self.plot_item.removeItem(self._main_curve)
            self._main_curve.deleteLater()
            self._main_curve = None

        self._main_curve = ScatterCurve(parent_item=self, config=config, name=config.label)

        # Update axis labels (matching Heatmap's label policy)
        self.update_labels()
        self.plot_item.addItem(self._main_curve)

        self._bind_data()

    def _bind_data(self) -> None:
        """Subscribe to the stored scan the plot is pinned to, or to the running scan."""
        if self.config.scan_id:
            self.update_with_scan_history(scan_id=self.config.scan_id)
        else:
            self._say_scan_missing(None)
            self._setup_data_api_subscription()

    ################################################################################
    # BEC Update Methods
    ################################################################################
    @SafeSlot(dict, dict)
    def on_scan_status(self, msg: dict, meta: dict):
        """
        Initial scan status message handler, which is triggered at the begging and end of scan.
        Used for triggering the update of the sync and async curves.

        Args:
            msg(dict): The message content.
            meta(dict): The message metadata.
        """
        if self.config.scan_id:
            return  # pinned to a stored scan: other scans do not take it over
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
        """Make ``scan_id`` the scan of the plot: the points and the scan they are shown for."""
        self.reset()
        self.new_scan.emit()
        self.new_scan_id.emit(scan_id)
        self.auto_range_x = True
        self.auto_range_y = True
        self.old_scan_id = self.scan_id
        super()._move_to_scan(scan_id)
        self.update_scan_info_from_source(self.scan_item)

    def _take_late_scan_item(self) -> None:
        super()._take_late_scan_item()
        self.update_scan_info_from_source(self.scan_item)

    def _config_sources(self) -> list[SourceKey] | None:
        """Return the deduplicated (device, signal) sources of the curve config."""
        curve = self._main_curve
        if curve is None or curve.config is None:
            return None
        try:
            sources = [
                (curve.config.device_x.device, curve.config.device_x.signal),
                (curve.config.device_y.device, curve.config.device_y.signal),
                (curve.config.device_z.device, curve.config.device_z.signal),
            ]
        except AttributeError:
            return None
        if not all(dev for dev, _ in sources):
            return None
        return list(dict.fromkeys(sources))

    def _setup_data_api_subscription(self, scan: str = ScanTarget.LIVE) -> None:
        """(Re)create the DataAPI subscription for the configured sources."""
        self._cleanup_data_api_subscription()
        self._data_subscription_scope = scan
        sources = self._config_sources()
        if sources is None:
            return
        try:
            self._data_subscription = self.bec_dispatcher.connect_data_subscription(
                self._on_data_update, sources=sources, scan=scan, update_rate=self.update_rate
            )
        except Exception as exc:
            logger.warning(f"Failed to configure scatter waveform data subscription: {exc}")
            self._cleanup_data_api_subscription()
            return
        self._warn_if_unaligned(sources, scan)

    def _cleanup_data_api_subscription(self) -> None:
        if self._data_subscription is None:
            return
        try:
            self.bec_dispatcher.disconnect_data_subscription(self._data_subscription)
        finally:
            self._data_subscription = None

    @SafeSlot(object)
    def _on_data_update(self, update: SubscriptionUpdate) -> None:
        """
        Render one columnar DataAPI update (live or history).

        Args:
            update (SubscriptionUpdate): Aligned full-state snapshot.
        """
        curve = self._main_curve
        sources = self._config_sources()
        if curve is None or sources is None:
            return
        if self._data_subscription_scope == ScanTarget.LIVE and not self._take_live_update(update):
            return  # an older scan than the one this plot is on
        if self._alignment_binding_changed(update):
            self._warn_if_unaligned(sources, self._data_subscription_scope)
        columns = update.aligned()
        try:
            config = curve.config
            expanded = expand_sample_columns(
                columns[(config.device_x.device, config.device_x.signal)],
                columns[(config.device_y.device, config.device_y.signal)],
                columns[(config.device_z.device, config.device_z.signal)],
            )
        except (KeyError, AttributeError):
            return
        if expanded is None:
            logger.warning("x, y and z carry different numbers of samples per row; skipping.")
            return
        x_data, y_data, z_data = expanded
        if not x_data:
            return
        curve.set_data(x=x_data, y=y_data, z=z_data)

    ################################################################################
    # Widget Specific Properties
    ################################################################################

    @SafeProperty(str)
    def device_x(self) -> str:
        """Device name for the X axis."""
        if self._main_curve is None or self._main_curve.config.device_x is None:
            return ""
        return self._main_curve.config.device_x.device or ""

    @device_x.setter
    def device_x(self, device_name: str) -> None:
        """
        Set the X device name.

        Args:
            device_name(str): Device name for the X axis
        """
        device_name = device_name or ""

        if device_name:
            try:
                entry = self.entry_validator.validate_signal(device_name, None)
                # Update or create config
                if self._main_curve.config.device_x is None:
                    self._main_curve.config.device_x = ScatterDeviceSignal(
                        device=device_name, signal=entry
                    )
                else:
                    self._main_curve.config.device_x.device = device_name
                    self._main_curve.config.device_x.signal = entry
                self.property_changed.emit("device_x", device_name)
                self.update_labels()
                self._try_auto_plot()
            except Exception:
                pass  # Silently fail if device is not available yet
        else:
            if self._main_curve.config.device_x is not None:
                self._main_curve.config.device_x = None
            self.property_changed.emit("device_x", "")
            self.update_labels()

    @SafeProperty(str)
    def signal_x(self) -> str:
        """Signal entry for the X axis device."""
        if self._main_curve is None or self._main_curve.config.device_x is None:
            return ""
        return self._main_curve.config.device_x.signal or ""

    @signal_x.setter
    def signal_x(self, entry: str) -> None:
        """
        Set the X device entry.

        Args:
            entry(str): Signal entry for the X axis device
        """
        if not entry:
            return

        if self._main_curve.config.device_x is None:
            logger.warning("Cannot set signal_x without device_x set first.")
            return

        device_name = self._main_curve.config.device_x.device
        try:
            validated_signal = self.entry_validator.validate_signal(device_name, entry)
            self._main_curve.config.device_x.signal = validated_signal
            self.property_changed.emit("signal_x", validated_signal)
            self.update_labels()
            self._try_auto_plot()
        except Exception:
            pass  # Silently fail if validation fails

    @SafeProperty(str)
    def device_y(self) -> str:
        """Device name for the Y axis."""
        if self._main_curve is None or self._main_curve.config.device_y is None:
            return ""
        return self._main_curve.config.device_y.device or ""

    @device_y.setter
    def device_y(self, device_name: str) -> None:
        """
        Set the Y device name.

        Args:
            device_name(str): Device name for the Y axis
        """
        device_name = device_name or ""

        if device_name:
            try:
                entry = self.entry_validator.validate_signal(device_name, None)
                # Update or create config
                if self._main_curve.config.device_y is None:
                    self._main_curve.config.device_y = ScatterDeviceSignal(
                        device=device_name, signal=entry
                    )
                else:
                    self._main_curve.config.device_y.device = device_name
                    self._main_curve.config.device_y.signal = entry
                self.property_changed.emit("device_y", device_name)
                self.update_labels()
                self._try_auto_plot()
            except Exception:
                pass  # Silently fail if device is not available yet
        else:
            if self._main_curve.config.device_y is not None:
                self._main_curve.config.device_y = None
            self.property_changed.emit("device_y", "")
            self.update_labels()

    @SafeProperty(str)
    def signal_y(self) -> str:
        """Signal entry for the Y axis device."""
        if self._main_curve is None or self._main_curve.config.device_y is None:
            return ""
        return self._main_curve.config.device_y.signal or ""

    @signal_y.setter
    def signal_y(self, entry: str) -> None:
        """
        Set the Y device entry.

        Args:
            entry(str): Signal entry for the Y axis device
        """
        if not entry:
            return

        if self._main_curve.config.device_y is None:
            logger.warning("Cannot set signal_y without device_y set first.")
            return

        device_name = self._main_curve.config.device_y.device
        try:
            validated_signal = self.entry_validator.validate_signal(device_name, entry)
            self._main_curve.config.device_y.signal = validated_signal
            self.property_changed.emit("signal_y", validated_signal)
            self.update_labels()
            self._try_auto_plot()
        except Exception:
            pass  # Silently fail if validation fails

    @SafeProperty(str)
    def device_z(self) -> str:
        """Device name for the Z (color) axis."""
        if self._main_curve is None or self._main_curve.config.device_z is None:
            return ""
        return self._main_curve.config.device_z.device or ""

    @device_z.setter
    def device_z(self, device_name: str) -> None:
        """
        Set the Z device name.

        Args:
            device_name(str): Device name for the Z axis
        """
        device_name = device_name or ""

        if device_name:
            try:
                entry = self.entry_validator.validate_signal(device_name, None)
                # Update or create config
                if self._main_curve.config.device_z is None:
                    self._main_curve.config.device_z = ScatterDeviceSignal(
                        device=device_name, signal=entry
                    )
                else:
                    self._main_curve.config.device_z.device = device_name
                    self._main_curve.config.device_z.signal = entry
                self.property_changed.emit("device_z", device_name)
                self.update_labels()
                self._try_auto_plot()
            except Exception:
                pass  # Silently fail if device is not available yet
        else:
            if self._main_curve.config.device_z is not None:
                self._main_curve.config.device_z = None
            self.property_changed.emit("device_z", "")
            self.update_labels()

    @SafeProperty(str)
    def signal_z(self) -> str:
        """Signal entry for the Z (color) axis device."""
        if self._main_curve is None or self._main_curve.config.device_z is None:
            return ""
        return self._main_curve.config.device_z.signal or ""

    @signal_z.setter
    def signal_z(self, entry: str) -> None:
        """
        Set the Z device entry.

        Args:
            entry(str): Signal entry for the Z axis device
        """
        if not entry:
            return

        if self._main_curve.config.device_z is None:
            logger.warning("Cannot set signal_z without device_z set first.")
            return

        device_name = self._main_curve.config.device_z.device
        try:
            validated_signal = self.entry_validator.validate_signal(device_name, entry)
            self._main_curve.config.device_z.signal = validated_signal
            self.property_changed.emit("signal_z", validated_signal)
            self.update_labels()
            self._try_auto_plot()
        except Exception:
            pass  # Silently fail if validation fails

    @SafeProperty(str)
    def history_scan_id(self) -> str:
        """
        The stored scan the plot is pinned to, or empty when it follows the running scan.

        A pinned plot keeps showing its scan while other scans run, and the pin is saved with
        the profile. Set a scan id to pin it, or an empty string to follow the running scan again.
        """
        return self.config.scan_id or ""

    @history_scan_id.setter
    def history_scan_id(self, scan_id: str) -> None:
        """
        Show a stored scan, and keep showing it while other scans run; saved with a profile.

        Args:
            scan_id(str): The scan's id, or empty to follow the running scan again.
        """
        scan_id = scan_id or None
        if scan_id == self.config.scan_id:
            return
        self.config.scan_id = scan_id
        self.property_changed.emit("history_scan_id", scan_id or "")
        if self._config_sources() is not None:
            # Without its three devices the plot binds when they are set.
            self._bind_data()

    def _try_auto_plot(self) -> None:
        """
        Attempt to automatically call plot() if all three devices are set.
        """
        has_x = self._main_curve.config.device_x is not None
        has_y = self._main_curve.config.device_y is not None
        has_z = self._main_curve.config.device_z is not None

        if has_x and has_y and has_z:
            device_x = self._main_curve.config.device_x.device
            signal_x = self._main_curve.config.device_x.signal
            device_y = self._main_curve.config.device_y.device
            signal_y = self._main_curve.config.device_y.signal
            device_z = self._main_curve.config.device_z.device
            signal_z = self._main_curve.config.device_z.signal
            try:
                self.plot(
                    device_x=device_x,
                    device_y=device_y,
                    device_z=device_z,
                    signal_x=signal_x,
                    signal_y=signal_y,
                    signal_z=signal_z,
                    validate_bec=False,  # Don't validate - entries already validated
                    scan_id=self.config.scan_id,
                )
            except Exception as e:
                logger.debug(f"Auto-plot failed: {e}")
                pass  # Silently fail if plot cannot be called yet

    def update_labels(self):
        """
        Update the labels of the x and y axes based on current device configuration.
        """
        if self._main_curve is None:
            return

        config = self._main_curve.config

        # Safely get device names
        device_x = config.device_x
        device_y = config.device_y

        device_x = device_x.device if device_x else None
        device_y = device_y.device if device_y else None

        if device_x is not None:
            self.x_label = device_x  # type: ignore
            x_dev = self.dev.get(device_x)
            if x_dev and hasattr(x_dev, "egu"):
                self.x_label_units = x_dev.egu()

        if device_y is not None:
            self.y_label = device_y  # type: ignore
            y_dev = self.dev.get(device_y)
            if y_dev and hasattr(y_dev, "egu"):
                self.y_label_units = y_dev.egu()

    ################################################################################
    # Scan History
    ################################################################################

    @SafeSlot(int)
    @SafeSlot(str)
    @SafeSlot()
    def update_with_scan_history(self, scan_index: int = None, scan_id: str = None):
        """
        Update the scan curves with the data from the scan storage.
        Provide only one of scan_id or scan_index.

        Args:
            scan_id(str, optional): ScanID of the scan to be updated. Defaults to None.
            scan_index(int, optional): Index of the scan to be updated. Defaults to None.
        """
        if scan_index is not None and scan_id is not None:
            raise ValueError("Only one of scan_id or scan_index can be provided.")

        if scan_index is None and scan_id is None:
            logger.warning(f"Neither scan_id or scan_number was provided, fetching the latest scan")
            scan_index = -1

        if scan_index is None:
            self.scan_id = scan_id
            # A scan opened from its file, outside the history, is read from that file.
            self.scan_item = imported_scan_item(
                self.client, scan_id, holder=self
            ) or self.client.history.get_by_scan_id(scan_id)
            if self.scan_item is None:
                # A scan the history does not have, e.g. the pin of an old profile: say so.
                self._cleanup_data_api_subscription()
                if self._main_curve is not None:
                    self._main_curve.clear()
                self._say_scan_missing(scan_id)
                return
            self._say_scan_missing(None)
            self.update_scan_info_from_source(self.scan_item)
            self._setup_data_api_subscription(scan=scan_id)
            return

        if scan_index == -1:
            scan_item = self.client.queue.scan_storage.current_scan
            if scan_item is not None:
                if scan_item.status_message is None:
                    logger.warning(f"Scan item with {scan_item.scan_id} has no status message.")
                    return
                self.scan_item = scan_item
                self.scan_id = scan_item.scan_id
                self.update_scan_info_from_source(scan_item)
                self._setup_data_api_subscription(scan=ScanTarget.LIVE)
                return

        if len(self.client.history) == 0:
            logger.info("No scans executed so far. Skipping scan history update.")
            return

        self.scan_item = self.client.history[scan_index]
        metadata = self.scan_item.metadata
        self.scan_id = metadata["bec"]["scan_id"]
        self.update_scan_info_from_source(self.scan_item)

        self._setup_data_api_subscription(scan=self.scan_id)

    ################################################################################
    # Cleanup
    ################################################################################
    @SafeSlot()
    def clear_all(self):
        """
        Clear all the curves from the plot.
        """
        if self.crosshair is not None:
            self.crosshair.clear_markers()
        self._main_curve.clear()

    def cleanup(self):
        """
        Cleanup the widget and disconnect all signals.
        """
        self._cleanup_data_api_subscription()
        if self.scatter_dialog is not None:
            self.scatter_dialog.close()
            self.scatter_dialog.deleteLater()
        if self.scatter_curve_settings is not None:
            self.scatter_curve_settings.cleanup()
        # Dispatcher slots are released by BECWidget.cleanup via disconnect_owner.
        self.plot_item.removeItem(self._main_curve)
        self._main_curve = None
        super().cleanup()


class DemoApp(QMainWindow):  # pragma: no cover
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Waveform Demo")
        self.resize(800, 600)
        self.main_widget = QWidget()
        self.layout = QHBoxLayout(self.main_widget)
        self.setCentralWidget(self.main_widget)

        self.waveform_popup = ScatterWaveform(popups=True)
        self.waveform_popup.plot(device_x="samx", device_y="samy", device_z="bpm4i")

        self.waveform_side = ScatterWaveform(popups=False)
        self.waveform_popup.plot("samx", "samy", "bpm3a")

        self.layout.addWidget(self.waveform_side)
        self.layout.addWidget(self.waveform_popup)


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtWidgets import QApplication

    from bec_widgets.utils.colors import apply_theme

    app = QApplication(sys.argv)
    apply_theme("dark")
    widget = DemoApp()
    widget.show()
    widget.resize(1400, 600)
    sys.exit(app.exec_())
