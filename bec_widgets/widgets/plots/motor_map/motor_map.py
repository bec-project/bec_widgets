from __future__ import annotations

import numpy as np
import pyqtgraph as pg
from bec_lib import bec_logger
from bec_lib.data_api import SubscriptionUpdate
from bec_lib.endpoints import MessageEndpoints
from pydantic import BaseModel, Field, field_validator
from pydantic_core import PydanticCustomError
from qtpy import QtCore, QtGui
from qtpy.QtCore import Signal
from qtpy.QtGui import QColor
from qtpy.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from bec_widgets.utils.bec_connector import ConnectionConfig
from bec_widgets.utils.bec_signal_proxy import cleanup_signal_proxy
from bec_widgets.utils.colors import Colors, apply_theme
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.utils.qt_data_subscription import QtDataSubscription
from bec_widgets.utils.settings_dialog import SettingsDialog
from bec_widgets.utils.toolbars.toolbar import MaterialIconAction
from bec_widgets.widgets.plots.motor_map.settings.motor_map_settings import MotorMapSettings
from bec_widgets.widgets.plots.motor_map.toolbar_components.motor_selection import (
    MotorSelection,
    MotorSelectionConnection,
    motor_selection_bundle,
)
from bec_widgets.widgets.plots.plot_base import PlotBase, UIMode

logger = bec_logger.logger


class FilledRectItem(pg.GraphicsObject):
    """
    Custom rectangle item for the motor map plot defined by 4 points and a brush.
    """

    def __init__(self, x: float, y: float, width: float, height: float, brush: QtGui.QBrush):
        super().__init__()
        self._rect = QtCore.QRectF(x, y, width, height)
        self._brush = brush
        self._pen = pg.mkPen(None)

    def boundingRect(self):
        return self._rect

    def paint(self, painter, *args):
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        painter.setBrush(self._brush)
        painter.setPen(self._pen)
        painter.drawRect(self.boundingRect())


class MotorConfig(BaseModel):
    device: str | None = Field(None, description="Motor name.")
    limits: list[float] | None = Field(None, description="Motor limits.")


# noinspection PyDataclass
class MotorMapConfig(ConnectionConfig):
    device_x: MotorConfig = Field(default_factory=MotorConfig, description="Motor X name.")
    device_y: MotorConfig = Field(default_factory=MotorConfig, description="Motor Y name.")
    color: str | tuple | None = Field(
        (255, 255, 255, 255), description="The color of the last point of current position."
    )
    scatter_size: int | None = Field(5, description="Size of the scatter points.")
    max_points: int | None = Field(5000, description="Maximum number of points to display.")
    num_dim_points: int | None = Field(
        100,
        description="Number of points to dim before the color remains same for older recorded position.",
    )
    precision: int | None = Field(2, description="Decimal precision of the motor position.")
    background_value: int | None = Field(
        25, description="Background value of the motor map. Has to be between 0 and 255."
    )

    model_config: dict = {"validate_assignment": True}

    _validate_color = field_validator("color")(Colors.validate_color)

    @field_validator("background_value")
    def validate_background_value(cls, value):
        if not 0 <= value <= 255:
            raise PydanticCustomError(
                "wrong_value", f"'{value}' hs to be between 0 and 255.", {"wrong_value": value}
            )
        return value


class MotorMap(PlotBase):
    """
    Motor map widget for plotting motor positions in 2D including a trace of the last points.
    """

    PLUGIN = True
    RPC = True
    ICON_NAME = "my_location"
    USER_ACCESS = [
        *PlotBase.USER_ACCESS,
        # motor_map specific
        "color",
        "color.setter",
        "max_points",
        "max_points.setter",
        "precision",
        "precision.setter",
        "num_dim_points",
        "num_dim_points.setter",
        "background_value",
        "background_value.setter",
        "scatter_size",
        "scatter_size.setter",
        "map",
        "reset_history",
        "get_data",
        "device_x",
        "device_x.setter",
        "device_y",
        "device_y.setter",
    ]

    update_signal = Signal()
    """Motor map widget for plotting motor positions."""

    def __init__(
        self,
        parent: QWidget | None = None,
        config: MotorMapConfig | None = None,
        client=None,
        gui_id: str | None = None,
        popups: bool = True,
        **kwargs,
    ):
        if config is None:
            config = MotorMapConfig(widget_class=self.__class__.__name__)
        super().__init__(
            parent=parent, config=config, client=client, gui_id=gui_id, popups=popups, **kwargs
        )

        # Default values for PlotBase
        self.x_grid = True
        self.y_grid = True

        # Gui specific
        self._buffer = {"x": [], "y": []}
        self._limit_map = None
        self._trace = None
        self.v_line = None
        self.h_line = None
        self.coord_label = None
        self.motor_map_settings = None

        # Data delivery through the DataAPI device streams (readback), paired
        # into (x, y) rows by the backend (pair_sources).
        self._data_subscription: QtDataSubscription | None = None
        self._connected_limit_endpoints: list = []
        # First row ordinal shown in the trail (advanced by reset_history)
        # and the last one seen.
        self._trail_start: int = 0
        self._last_row: int | None = None
        self._data_binding: tuple[str, int] | None = None

        # Connect slots
        self.proxy_update_plot = pg.SignalProxy(
            self.update_signal, rateLimit=25, slot=self._update_plot
        )
        self._init_motor_map_toolbar()
        self._add_motor_map_settings()
        if self.device_x and self.device_y:
            self.map(self.device_x, self.device_y, suppress_errors=True)

    ################################################################################
    # Widget Specific GUI interactions
    ################################################################################

    def _init_motor_map_toolbar(self):
        """
        Initialize the toolbar for the motor map widget.
        """
        self.toolbar.add_bundle(motor_selection_bundle(self.toolbar.components))
        self.toolbar.connect_bundle(
            "motor_selection", MotorSelectionConnection(self.toolbar.components, target_widget=self)
        )

        self.toolbar.components.get_action("reset_legend").action.setVisible(False)
        self.remove_info_label_action()

        reset_legend = MaterialIconAction(
            icon_name="history",
            tooltip="Reset the position of legend.",
            checkable=False,
            parent=self,
        )
        self.toolbar.components.add_safe("reset_motor_map_legend", reset_legend)
        self.toolbar.get_bundle("roi").add_action("reset_motor_map_legend")
        reset_legend.action.triggered.connect(self.reset_history)

        settings_brightness = MaterialIconAction(
            icon_name="settings_brightness",
            tooltip="Show Motor Map Settings",
            checkable=True,
            parent=self,
        )
        self.toolbar.components.add_safe("motor_map_settings", settings_brightness)
        self.toolbar.get_bundle("axis_popup").add_action("motor_map_settings")

        settings_brightness.action.triggered.connect(self.show_motor_map_settings)

        bundles = ["motor_selection", "plot_export", "mouse_interaction", "roi"]
        if self.ui_mode == UIMode.POPUP:
            bundles.append("axis_popup")
        self.toolbar.show_bundles(bundles)
        self._sync_motor_map_selection_toolbar()

    @SafeSlot()
    def on_motor_selection_changed(self, _):
        action = self.toolbar.components.get_action("motor_selection")
        motor_selection: MotorSelection = action.widget
        motor_x = motor_selection.motor_x.currentText()
        motor_y = motor_selection.motor_y.currentText()

        if motor_x and not self._validate_motor_name(motor_x):
            return
        if motor_y and not self._validate_motor_name(motor_y):
            return

        if motor_x != "" and motor_y != "":
            if motor_x != self.config.device_x.device or motor_y != self.config.device_y.device:
                self.map(motor_x, motor_y)

    def _add_motor_map_settings(self):
        """Add the motor map settings to the side panel."""
        motor_map_settings = MotorMapSettings(parent=self, target_widget=self, popup=False)
        self.side_panel.add_menu(
            action_id="motor_map_settings",
            icon_name="settings_brightness",
            tooltip="Show Motor Map Settings",
            widget=motor_map_settings,
            title="Motor Map Settings",
        )

    def show_motor_map_settings(self):
        """
        Show the DAP summary popup.
        """
        action = self.toolbar.components.get_action("motor_map_settings").action
        if self.motor_map_settings is None or not self.motor_map_settings.isVisible():
            motor_map_settings = MotorMapSettings(parent=self, target_widget=self, popup=True)
            self.motor_map_settings = SettingsDialog(
                self,
                settings_widget=motor_map_settings,
                window_title="Motor Map Settings",
                modal=False,
            )
            self.motor_map_settings.setFixedSize(250, 300)
            # When the dialog is closed, update the toolbar icon and clear the reference
            self.motor_map_settings.finished.connect(self._motor_map_settings_closed)
            self.motor_map_settings.show()
            action.setChecked(True)
        else:
            # If already open, bring it to the front
            self.motor_map_settings.raise_()
            self.motor_map_settings.activateWindow()
            action.setChecked(True)  # keep it toggled

    def _motor_map_settings_closed(self):
        """
        Slot for when the axis settings dialog is closed.
        """
        self.motor_map_settings.deleteLater()
        self.motor_map_settings = None
        self.toolbar.components.get_action("motor_map_settings").action.setChecked(False)

    ################################################################################
    # Widget Specific Properties
    ################################################################################

    @SafeProperty(str)
    def device_x(self) -> str:
        """Name of the motor shown on the X axis."""
        return self.config.device_x.device or ""

    @device_x.setter
    def device_x(self, motor_name: str) -> None:
        motor_name = motor_name or ""
        if motor_name == (self.config.device_x.device or ""):
            return
        if motor_name and self.device_y:
            self.map(motor_name, self.device_y, suppress_errors=True)
            return
        self._set_motor_name(axis="x", motor_name=motor_name)

    @SafeProperty(str)
    def device_y(self) -> str:
        """Name of the motor shown on the Y axis."""
        return self.config.device_y.device or ""

    @device_y.setter
    def device_y(self, motor_name: str) -> None:
        motor_name = motor_name or ""
        if motor_name == (self.config.device_y.device or ""):
            return
        if motor_name and self.device_x:
            self.map(self.device_x, motor_name, suppress_errors=True)
            return
        self._set_motor_name(axis="y", motor_name=motor_name)

    # color_scatter for designer, color for CLI to not bother users with QColor
    @SafeProperty("QColor")
    def color_scatter(self) -> QtGui.QColor:
        """
        Get the color of the motor trace.

        Returns:
            QColor: Color of the motor trace.
        """
        return QColor(*self.config.color)

    @color_scatter.setter
    def color_scatter(self, color: str | tuple | QColor) -> None:
        """
        Set color of the motor trace.

        Args:
            color(str|tuple): Color of the motor trace. Can be HEX(str) or RGBA(tuple).
        """
        if isinstance(color, str):
            color = Colors.hex_to_rgba(color, 255)
        if isinstance(color, QColor):
            color = (color.red(), color.green(), color.blue(), color.alpha())
        color = Colors.validate_color(color)
        self.config.color = color
        self.update_signal.emit()
        self.property_changed.emit("color_scatter", color)

    @property
    def color(self) -> tuple:
        """
        Get the color of the motor trace.

        Returns:
            tuple: Color of the motor trace.
        """
        return self.config.color

    @color.setter
    def color(self, color: str | tuple) -> None:
        """
        Set color of the motor trace.

        Args:
            color(str|tuple): Color of the motor trace. Can be HEX(str) or RGBA(tuple).
        """
        self.color_scatter = color

    @SafeProperty(int)
    def max_points(self) -> int:
        """Get the maximum number of points to display."""
        return self.config.max_points

    @max_points.setter
    def max_points(self, max_points: int) -> None:
        """
        Set the maximum number of points to display.

        Args:
            max_points(int): Maximum number of points to display.
        """
        self.config.max_points = max_points
        if self._data_subscription is not None:
            # The trail is what the subscription holds: it keeps as many points.
            self._data_subscription.set_max_buffer_size(self._trail_buffer_size())
        self.update_signal.emit()
        self.property_changed.emit("max_points", max_points)

    def _trail_buffer_size(self) -> int | None:
        """Points the subscription keeps: one at least, the position, also for a limit of 0."""
        limit = self.config.max_points
        return None if limit is None else max(1, limit)

    @SafeProperty(int)
    def precision(self) -> int:
        """
        Set the decimal precision of the motor position.
        """
        return self.config.precision

    @precision.setter
    def precision(self, precision: int) -> None:
        """
        Set the decimal precision of the motor position.

        Args:
            precision(int): Decimal precision of the motor position.
        """
        self.config.precision = precision
        self.update_signal.emit()
        self.property_changed.emit("precision", precision)

    @SafeProperty(int)
    def num_dim_points(self) -> int:
        """
        Get the number of dim points for the motor map.
        """
        return self.config.num_dim_points

    @num_dim_points.setter
    def num_dim_points(self, num_dim_points: int) -> None:
        """
        Set the number of dim points for the motor map.

        Args:
            num_dim_points(int): Number of dim points.
        """
        self.config.num_dim_points = num_dim_points
        self.update_signal.emit()
        self.property_changed.emit("num_dim_points", num_dim_points)

    @SafeProperty(int)
    def background_value(self) -> int:
        """
        Get the background value of the motor map.
        """
        return self.config.background_value

    @background_value.setter
    def background_value(self, background_value: int) -> None:
        """
        Set the background value of the motor map.

        Args:
            background_value(int): Background value of the motor map.
        """
        self.config.background_value = background_value
        self._swap_limit_map()
        self.property_changed.emit("background_value", background_value)

    @SafeProperty(int)
    def scatter_size(self) -> int:
        """
        Get the scatter size of the motor map plot.
        """
        return self.config.scatter_size

    @scatter_size.setter
    def scatter_size(self, scatter_size: int) -> None:
        """
        Set the scatter size of the motor map plot.

        Args:
            scatter_size(int): Size of the scatter points.
        """
        self.config.scatter_size = scatter_size
        self.update_signal.emit()
        self.property_changed.emit("scatter_size", scatter_size)

    def _validate_motor_name(self, motor_name: str) -> bool:
        """
        Check motor validity against BEC without raising.

        Args:
            motor_name(str): Name of the motor to validate.

        Returns:
            bool: True if motor is valid, False otherwise.
        """
        if not motor_name:
            return False
        try:
            self.entry_validator.validate_signal(motor_name, None)
            return True
        except Exception:  # noqa: BLE001 - validator can raise multiple error types
            return False

    def _set_motor_name(self, axis: str, motor_name: str, *, sync_toolbar: bool = True) -> None:
        """
        Update stored motor name for given axis and optionally refresh the toolbar selection.
        """
        motor_name = motor_name or ""
        motor_config = self.config.device_x if axis == "x" else self.config.device_y

        if motor_config.device == motor_name:
            return

        motor_config.device = motor_name
        self.property_changed.emit(f"device_{axis}", motor_name)

        if sync_toolbar:
            self._sync_motor_map_selection_toolbar()

    ################################################################################
    # High Level methods for API
    ################################################################################
    @SafeSlot()
    def map(
        self, device_x: str, device_y: str, validate_bec: bool = True, suppress_errors=False
    ) -> None:
        """
        Set the x and y motor names.

        Args:
            device_x(str): The name of the x motor.
            device_y(str): The name of the y motor.
            validate_bec(bool, optional): If True, validate the signal with BEC. Defaults to True.
            suppress_errors(bool, optional): If True, suppress errors during validation. Defaults to False. Used for properties setting. If the validation fails, the changes are not applied.
        """
        self.plot_item.clear()

        if validate_bec:
            if suppress_errors:
                try:
                    self.entry_validator.validate_signal(device_x, None)
                    self.entry_validator.validate_signal(device_y, None)
                except Exception:
                    return
            else:
                self.entry_validator.validate_signal(device_x, None)
                self.entry_validator.validate_signal(device_y, None)

        self._set_motor_name(axis="x", motor_name=device_x, sync_toolbar=False)
        self._set_motor_name(axis="y", motor_name=device_y, sync_toolbar=False)

        motor_x_limit = self._get_motor_limit(self.config.device_x.device)
        motor_y_limit = self._get_motor_limit(self.config.device_y.device)

        self.config.device_x.limits = motor_x_limit
        self.config.device_y.limits = motor_y_limit

        # reconnect the signals
        self._connect_motor_to_slots()

        # Reset the buffer
        self._buffer = {"x": [], "y": []}

        # Redraw the motor map
        self._make_motor_map()

        self._sync_motor_map_selection_toolbar()

    def reset_history(self):
        """
        Reset the history of the motor map.

        Updates are full-state snapshots, so rows up to the last one seen are
        hidden from now on instead of merely dropped from the buffer.
        """
        if not self._buffer["x"] or not self._buffer["y"]:
            return
        if self._last_row is not None:
            self._trail_start = self._last_row + 1
        self._buffer["x"] = [self._buffer["x"][-1]]
        self._buffer["y"] = [self._buffer["y"][-1]]
        self.update_signal.emit()

    ################################################################################
    # BEC Update Methods
    ################################################################################
    @SafeSlot()
    def _update_plot(self, _=None):
        """Update the motor map plot."""
        if self._trace is None:
            return
        if not self._buffer["x"] or not self._buffer["y"]:
            self._trace.setData(x=[], y=[], size=self.config.scatter_size)
            return
        # If the number of points exceeds max_points, delete the oldest points
        if len(self._buffer["x"]) > self.config.max_points:
            self._buffer["x"] = self._buffer["x"][-self.config.max_points :]
            self._buffer["y"] = self._buffer["y"][-self.config.max_points :]

        x = self._buffer["x"]
        y = self._buffer["y"]

        # Setup gradient brush for history
        brushes = [pg.mkBrush(50, 50, 50, 255)] * len(x)

        # RGB color
        r, g, b, a = self.config.color

        # Calculate the decrement step based on self.num_dim_points
        num_dim_points = self.config.num_dim_points
        decrement_step = (255 - 50) / num_dim_points

        for i in range(1, min(num_dim_points + 1, len(x) + 1)):
            brightness = max(60, 255 - decrement_step * (i - 1))
            dim_r = int(r * (brightness / 255))
            dim_g = int(g * (brightness / 255))
            dim_b = int(b * (brightness / 255))
            brushes[-i] = pg.mkBrush(dim_r, dim_g, dim_b, a)
        brushes[-1] = pg.mkBrush(r, g, b, a)  # Newest point is always full brightness
        scatter_size = self.config.scatter_size

        # Update the scatter plot
        self._trace.setData(x=x, y=y, brush=brushes, pen=None, size=scatter_size)

        # Get last know position for crosshair
        current_x = x[-1]
        current_y = y[-1]

        # Update the crosshair
        self._set_motor_indicator_position(current_x, current_y)

    @SafeSlot(object)
    def _on_data_update(self, update: SubscriptionUpdate) -> None:
        """
        Update the motor map trail from one columnar DataAPI update.

        The two readbacks form one paired group: the backend
        holds each motor's latest position and appends a paired (x, y) row on
        every new sample, so the update's aligned columns *are* the trail.
        Rows before :meth:`reset_history` are skipped.

        Args:
            update (SubscriptionUpdate): Full-state snapshot of the paired
                readback streams (``"paired"`` group).
        """
        device_x = self.config.device_x.device
        device_y = self.config.device_y.device
        if device_x is None or device_y is None:
            return
        binding = (update.scan_id, update.generation)
        if binding != self._data_binding:
            self._data_binding = binding
            self._trail_start = 0
            self._last_row = None
            self._buffer = {"x": [], "y": []}
            for item in (self.v_line, self.h_line, self.coord_label):
                if item is not None:
                    item.hide()
            self.update_signal.emit()
        columns = update.aligned()
        xs = columns.get((device_x, device_x))
        ys = columns.get((device_y, device_y))
        ordinals = update.aligned_ordinals
        if xs is None or ys is None or not len(ordinals):
            # Wait until the DataAPI has a reading from both motors.
            return
        start = 0
        if self._trail_start:
            start = int(np.searchsorted(np.asarray(ordinals), self._trail_start))
        if start >= len(xs):
            return
        self._buffer["x"] = list(xs[start:])
        self._buffer["y"] = list(ys[start:])
        self._last_row = int(ordinals[-1])
        if self.v_line is None:
            self._add_coordinates_crosshair(self._buffer["x"][-1], self._buffer["y"][-1])
        self.update_signal.emit()

    def _connect_motor_to_slots(self):
        """Connect the motors to the DataAPI stream and the limits dispatcher."""
        self._disconnect_current_motors()

        # device_limits is config metadata (not a data series) and stays on
        # the dispatcher.
        endpoints_limits = [
            MessageEndpoints.device_limits(self.config.device_x.device),
            MessageEndpoints.device_limits(self.config.device_y.device),
        ]
        self.bec_dispatcher.connect_slot(self.on_device_limits, endpoints_limits)
        self._connected_limit_endpoints = endpoints_limits

        self._setup_data_api_subscription()

    def _disconnect_current_motors(self):
        """Disconnect the current motors from the data stream and the limits slot.

        Disconnects the endpoints that were actually connected: at this point
        the config may already carry the new motor names.
        """
        self._cleanup_data_api_subscription()
        if self._connected_limit_endpoints:
            self.bec_dispatcher.disconnect_slot(
                self.on_device_limits, self._connected_limit_endpoints
            )
            self._connected_limit_endpoints = []

    def _setup_data_api_subscription(self) -> None:
        """(Re)create the scan-less DataAPI subscription for the configured motors."""
        self._cleanup_data_api_subscription()
        device_x = self.config.device_x.device
        device_y = self.config.device_y.device
        if not device_x or not device_y:
            return
        try:
            self._data_subscription = self.bec_dispatcher.connect_data_subscription(
                self._on_data_update,
                devices=[device_x, device_y],
                scan=None,
                update_rate=self.update_rate,
                max_buffer_size=self._trail_buffer_size(),
                pair_sources=True,
            )
        except Exception as exc:
            logger.warning(f"Failed to configure motor map data subscription: {exc}")
            self._cleanup_data_api_subscription()

    def _cleanup_data_api_subscription(self) -> None:
        self._trail_start = 0
        self._last_row = None
        self._data_binding = None
        if self._data_subscription is None:
            return
        try:
            self.bec_dispatcher.disconnect_data_subscription(self._data_subscription)
        finally:
            self._data_subscription = None

    ################################################################################
    # Utility Methods
    ################################################################################
    @SafeSlot(dict, dict)
    def on_device_limits(self, msg: dict, metadata: dict) -> None:
        """
        Update the motor limits in the config.

        Args:
            msg(dict): Message from the device limits.
            metadata(dict): Metadata of the message.
        """
        self.config.device_x.limits = self._get_motor_limit(self.config.device_x.device)
        self.config.device_y.limits = self._get_motor_limit(self.config.device_y.device)
        self._swap_limit_map()

    def _get_motor_limit(self, motor: str) -> list | None:
        """
        Get the motor limit from the config.

        Args:
            motor(str): Motor name.

        Returns:
            float: Motor limit.
        """
        try:
            limits = self.dev[motor].limits
            if limits == [0, 0]:
                return None
            return limits
        except AttributeError:  # TODO maybe not needed, if no limits it returns [0,0]
            # If the motor doesn't have a 'limits' attribute, return a default value or raise a custom exception
            logger.error(f"The device '{motor}' does not have defined limits.")
            return None

    def _make_motor_map(self) -> None:
        """
        Make the motor map.
        """

        motor_x_limit = self.config.device_x.limits
        motor_y_limit = self.config.device_y.limits

        self._limit_map = self._make_limit_map(motor_x_limit, motor_y_limit)
        self.plot_item.addItem(self._limit_map)
        self._limit_map.setZValue(-1)

        # Create scatter plot
        scatter_size = self.config.scatter_size
        self._trace = pg.ScatterPlotItem(size=scatter_size, brush=pg.mkBrush(255, 255, 255, 255))
        self.plot_item.addItem(self._trace)
        self._trace.setZValue(0)

        # The DataAPI backfill supplies the initial coordinates. Until then,
        # show no position rather than inventing an initial motor reading.
        self.v_line = None
        self.h_line = None
        self.coord_label = None

        # Set default labels for the plot
        self.set_x_label_suffix(f"[{self.config.device_x.device}-{self.config.device_x.device}]")
        self.set_y_label_suffix(f"[{self.config.device_y.device}-{self.config.device_y.device}]")

        self.update_signal.emit()

    def _add_coordinates_crosshair(self, x: float, y: float) -> None:
        """
        Add position crosshair indicator to the plot.

        Args:
            x(float): X coordinate of the crosshair.
            y(float): Y coordinate of the crosshair.
        """
        if self.v_line is not None and self.h_line is not None and self.coord_label is not None:
            self.plot_item.removeItem(self.h_line)
            self.plot_item.removeItem(self.v_line)
            self.plot_item.removeItem(self.coord_label)

        self.h_line = pg.InfiniteLine(
            angle=0, movable=False, pen=pg.mkPen(color="r", width=1, style=QtCore.Qt.DashLine)
        )
        self.v_line = pg.InfiniteLine(
            angle=90, movable=False, pen=pg.mkPen(color="r", width=1, style=QtCore.Qt.DashLine)
        )

        self.coord_label = pg.TextItem("", anchor=(1, 1), fill=(0, 0, 0, 100))

        # Add crosshair to the plot
        self.plot_item.addItem(self.h_line)
        self.plot_item.addItem(self.v_line)
        self.plot_item.addItem(self.coord_label)

        self._set_motor_indicator_position(x, y)

    def _set_motor_indicator_position(self, x: float, y: float) -> None:
        """
        Set the position of the motor indicator.

        Args:
            x(float): X coordinate of the motor indicator.
            y(float): Y coordinate of the motor indicator.
        """
        if self.v_line is None or self.h_line is None or self.coord_label is None:
            return

        text = f"({x:.{self.config.precision}f}, {y:.{self.config.precision}f})"

        self.v_line.setPos(x)
        self.h_line.setPos(y)
        self.coord_label.setText(text)
        self.coord_label.setPos(x, y)
        self.v_line.show()
        self.h_line.show()
        self.coord_label.show()

    def _make_limit_map(self, limits_x: list | None, limits_y: list | None) -> FilledRectItem:
        """
        Create a limit map for the motor map plot. Each limit can be:
          - [int, int]
          - [None, None]
          - [int, None]
          - [None, int]
          - or None
        If any element of a limit list is None, it is treated as unbounded,
        and replaced with ±1e6 (or any large float of your choice).

        Args:
            limits_x(list): Motor limits for the x-axis.
            limits_y(list): Motor limits for the y-axis.

        Returns:
            FilledRectItem: Limit map.
        """

        def fix_limit_pair(limits):
            if not limits:
                return [-1e6, 1e6]
            low, high = limits
            if low is None:
                low = -1e6
            if high is None:
                high = 1e6
            return [low, high]

        limits_x = fix_limit_pair(limits_x)
        limits_y = fix_limit_pair(limits_y)

        limit_x_min, limit_x_max = limits_x
        limit_y_min, limit_y_max = limits_y

        rect_width = limit_x_max - limit_x_min
        rect_height = limit_y_max - limit_y_min
        background_value = self.config.background_value

        brush_color = pg.mkBrush(background_value, background_value, background_value, 150)

        filled_rect = FilledRectItem(
            x=limit_x_min, y=limit_y_min, width=rect_width, height=rect_height, brush=brush_color
        )
        return filled_rect

    def _swap_limit_map(self):
        """Swap the limit map."""
        self.plot_item.removeItem(self._limit_map)
        x_limits = self.config.device_x.limits
        y_limits = self.config.device_y.limits
        if x_limits is not None and y_limits is not None:
            self._limit_map = self._make_limit_map(x_limits, y_limits)
            self._limit_map.setZValue(-1)
            self.plot_item.addItem(self._limit_map)

    def _sync_motor_map_selection_toolbar(self):
        """
        Sync the motor map selection toolbar with the current motor map.
        """
        try:
            motor_selection_action = self.toolbar.components.get_action("motor_selection")
        except Exception:  # noqa: BLE001 - toolbar might not be ready during early init
            logger.warning(f"MotorMap ({self.object_name}) toolbar was not ready during init.")
            return
        if motor_selection_action is None:
            return
        motor_selection: MotorSelection = motor_selection_action.widget
        target_x = self.config.device_x.device or ""
        target_y = self.config.device_y.device or ""

        if (
            motor_selection.motor_x.currentText() == target_x
            and motor_selection.motor_y.currentText() == target_y
        ):
            return

        motor_selection.set_motors(target_x, target_y)

    ################################################################################
    # Export Methods
    ################################################################################

    def get_data(self) -> dict:
        """
        Get the data of the motor map.

        Returns:
            dict: Data of the motor map.
        """
        data = {"x": self._buffer["x"], "y": self._buffer["y"]}
        return data

    ################################################################################
    # Cleanup
    ################################################################################

    def cleanup(self):
        """
        Cleanup the widget: close the DataAPI subscription, stop the plot update proxy and
        close the settings popup. The limits dispatcher slot is released by
        BECWidget.cleanup via disconnect_owner.
        """
        self._cleanup_data_api_subscription()
        # Stop the update proxy first, so no queued update reaches the closed plot.
        cleanup_signal_proxy(self.proxy_update_plot)
        if self.motor_map_settings is not None:
            self.motor_map_settings.reject()
            self.motor_map_settings = None
        super().cleanup()


class DemoApp(QMainWindow):  # pragma: no cover
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Waveform Demo")
        self.resize(800, 600)
        self.main_widget = QWidget()
        self.layout = QHBoxLayout(self.main_widget)
        self.setCentralWidget(self.main_widget)

        self.motor_map_popup = MotorMap(popups=True)
        self.motor_map_popup.map(device_x="samx", device_y="samy", validate_bec=True)

        self.motor_map_side = MotorMap(popups=False)
        self.motor_map_side.map(device_x="samx", device_y="samy", validate_bec=True)

        self.layout.addWidget(self.motor_map_side)
        self.layout.addWidget(self.motor_map_popup)


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtWidgets import QApplication

    app = QApplication(sys.argv)
    apply_theme("dark")
    widget = DemoApp()
    widget.show()
    widget.resize(1400, 600)
    sys.exit(app.exec_())
