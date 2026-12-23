"""
VolumePlot: a 3D view of volume data with cuts, for example a 3D grid scan.

Left: the volume in 3D (pyqtgraph.opengl) with the current cut, pinned cuts and
projections on the far walls. Right: the current cut as a regular BEC image plot (colour
bar, crosshair, ROIs, export). Below: the cut axis and a slider, and the pinned cuts.

Three ways to cut:
- move the slider (or press the arrow keys on it) along the chosen axis;
- "Click to cut": click the volume, the cut jumps to the brightest point under the
  pointer; Shift+click also pins it;
- "Cut follows pointer": the cut follows the pointer over the volume; a click pins it.

"Cut away" hides the part of the volume in front of the cut, so moving the slider peels
the volume layer by layer.

Gridding, colouring and the demo simulation run in a worker thread, one job at a time. While
one runs only the newest request waits, so a fast scan never builds up a backlog.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import Literal

import numpy as np
import pyqtgraph as pg
from bec_lib import bec_logger
from bec_lib.data_api import ScanTarget, SourceKey, SubscriptionUpdate
from bec_lib.endpoints import MessageEndpoints
from pydantic import Field, field_validator
from qtpy.QtCore import QPointF, QSize, Qt, QTimer, Signal
from qtpy.QtGui import QColor, QImage, QKeySequence, QPixmap, QShortcut, QTextOption, QTransform
from qtpy.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSplitter,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.bec_connector import ConnectionConfig
from bec_widgets.utils.colors import Colors, get_accent_colors
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.utils.settings_dialog import SettingsDialog
from bec_widgets.utils.toolbars.actions import MaterialIconAction
from bec_widgets.widgets.plots.heatmap.heatmap import HeatmapDeviceSignal
from bec_widgets.widgets.plots.image.image_base import ImageBase
from bec_widgets.widgets.plots.image.image_item import ImageItem
from bec_widgets.widgets.plots.plot_base import PlotBase
from bec_widgets.widgets.plots.volume_plot.beam_simulation import simulate_astigmatic_beam
from bec_widgets.widgets.plots.volume_plot.gl_volume_view import VolumeGLView, plane_rgba
from bec_widgets.widgets.plots.volume_plot.volume_data import AXIS_NAMES, GridPlan, VolumeData
from bec_widgets.widgets.plots.volume_plot.volume_job import (
    BuiltVolume,
    VolumeColours,
    VolumeJob,
    volume_from_update,
)
from bec_widgets.widgets.plots.volume_plot.volume_settings import VolumePlotSettings

logger = bec_logger.logger

MouseMode = Literal["click", "follow"]


class VolumePlotConfig(ConnectionConfig):
    """Configuration of the VolumePlot widget."""

    color_map: str | None = Field("plasma", description="Colour map of volume and cut.")
    color_bar: Literal["full", "simple"] | None = Field(None, description="Colour bar type.")
    lock_aspect_ratio: bool = Field(False, description="Lock the aspect ratio of the cut.")
    device_x: HeatmapDeviceSignal | None = Field(None, description="Device of the first axis.")
    device_y: HeatmapDeviceSignal | None = Field(None, description="Device of the second axis.")
    device_z: HeatmapDeviceSignal | None = Field(None, description="Device of the third axis.")
    device_value: HeatmapDeviceSignal | None = Field(None, description="Device of the value.")
    cut_axis: int = Field(2, description="Axis the cut is perpendicular to (0, 1, 2).")
    mouse_mode: MouseMode = Field("click", description="What the pointer does in 3D.")
    clip_volume: bool = Field(False, description="Hide the volume in front of the cut.")
    show_projections: bool = Field(True, description="Projections on the far walls.")
    opacity: float = Field(0.5, ge=0.0, le=1.0, description="Opacity of the volume.")

    model_config: dict = {"validate_assignment": True}
    _validate_color_palette = field_validator("color_map")(Colors.validate_color_map)


class _CutThumb(QToolButton):
    """One pinned cut in the strip: a small picture with its label."""

    remove_requested = Signal(object)

    def __init__(self, key: tuple, text: str, tooltip: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.key = key
        self.setObjectName("volume_cut_thumb")
        self.setText(text)
        self.setToolTip(tooltip)
        self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        self.setAutoRaise(True)
        self.setCheckable(True)
        self.setIconSize(QSize(88, 64))
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)

    def _menu(self, pos):
        menu = QMenu(self)
        menu.addAction("Remove cut", lambda: self.remove_requested.emit(self.key))
        menu.exec(self.mapToGlobal(pos))


def _source_properties(source: str, what: str) -> tuple[SafeProperty, SafeProperty]:
    """
    The device and the signal property of one source of the plot.

    They let Qt Designer and saved profiles set the plot up piece by piece; it starts once
    all four sources are known.

    Args:
        source (str): "x", "y", "z" or "value".
        what (str): What the source is, for the documentation.

    Returns:
        tuple[SafeProperty, SafeProperty]: ``device_<source>`` and ``signal_<source>``.
    """
    field = f"device_{source}"

    def get_device(self) -> str:
        chosen = getattr(self.config, field)
        return chosen.device if chosen is not None else ""

    def set_device(self, device: str):
        self._set_source(field, device, None)

    def get_signal(self) -> str:
        chosen = getattr(self.config, field)
        return chosen.signal if chosen is not None else ""

    def set_signal(self, signal: str):
        if signal and get_device(self):
            self._set_source(field, get_device(self), signal)

    get_device.__doc__ = f"Device of the {what}."
    get_signal.__doc__ = f"Signal of the {what}."
    return (
        SafeProperty(str)(get_device).setter(set_device),
        SafeProperty(str)(get_signal).setter(set_signal),
    )


class VolumePlot(ImageBase):
    """
    3D view of volume data with cuts along x, y or z, for example of a 3D grid scan.
    """

    #: Points of a 3D scan arrive slowly, and every update sends the whole volume to the GPU.
    DEFAULT_UPDATE_RATE = 5.0
    #: Coalesce cut updates from a fast pointer to about 40 per second.
    CUT_INTERVAL_MS = 25

    PLUGIN = True
    RPC = True
    ICON_NAME = "view_in_ar"
    USER_ACCESS = [
        *PlotBase.USER_ACCESS,
        "color_map",
        "color_map.setter",
        "v_range",
        "v_range.setter",
        "autorange",
        "autorange.setter",
        "enable_simple_colorbar",
        "enable_simple_colorbar.setter",
        "enable_full_colorbar",
        "enable_full_colorbar.setter",
        "main_image",
        "plot",
        "set_volume",
        "load_demo",
        "cut_axis",
        "cut_axis.setter",
        "cut_index",
        "cut_index.setter",
        "cut_coordinate",
        "mouse_mode",
        "mouse_mode.setter",
        "clip_volume",
        "clip_volume.setter",
        "show_projections",
        "show_projections.setter",
        "opacity",
        "opacity.setter",
        "pin_cut",
        "clear_pinned_cuts",
        "pinned_cuts",
        "reset_camera",
    ]

    cut_changed = Signal(int, int, float)
    volume_changed = Signal()

    device_x, signal_x = _source_properties("x", "x axis")
    device_y, signal_y = _source_properties("y", "y axis")
    device_z, signal_z = _source_properties("z", "z axis")
    device_value, signal_value = _source_properties("value", "shown values")

    def __init__(self, parent=None, config: VolumePlotConfig | None = None, **kwargs):
        if config is None:
            config = VolumePlotConfig(widget_class=self.__class__.__name__)
        super().__init__(parent=parent, config=config, **kwargs)
        self._volume_config = config
        self.volume: VolumeData | None = None
        self._cut_index = 0
        self._pinned: list[tuple[int, int, str]] = []
        self._lut = self._make_lut(self.config.color_map)
        #: The volume as the 3D view shows it; None until the first job for it is done.
        self._colours: VolumeColours | None = None
        #: Whether the 3D view returns to its default camera with the next colours.
        self._reset_view = True
        #: The running job, and what the next one is to do.
        self._job: VolumeJob | None = None
        self._wanted_build: Callable[[], BuiltVolume | None] | None = None
        self._job_wanted = False
        #: Raised when something else is plotted: results of older jobs are dropped.
        self._generation = 0
        #: Whether the next built volume starts anew, instead of updating the one shown.
        self._fresh = True
        #: Cut (axis, index) asked for while the volume to show is still in the making.
        self._wanted_axis: int | None = None
        self._wanted_index: int | None = None
        self._data_subscription_scope: str | None = None
        #: Set while one finished scan was asked for; new scans are not followed then.
        self._history_scan_id: str | None = None
        self._plan: GridPlan | None = None
        #: Scan the plan was looked up for; the scan can become known after its first data.
        self._plan_scan_id: str | None = None
        self._last_update: SubscriptionUpdate | None = None
        #: While True the cut follows the newest data of a running scan; any cut the user
        #: makes (slider, click, axis, pinned cut) ends it until the next scan.
        self._follow_live = False
        self._cut_timer = QTimer(self)
        self._cut_timer.setSingleShot(True)
        self._cut_timer.setInterval(self.CUT_INTERVAL_MS)
        self._cut_timer.timeout.connect(self._apply_cut)
        # several source properties set in a row start the plot once
        self._feed_timer = QTimer(self)
        self._feed_timer.setSingleShot(True)
        self._feed_timer.setInterval(0)
        self._feed_timer.timeout.connect(self._start_data_feed)
        self._settings_dialog: SettingsDialog | None = None

        self._thumbs: list[_CutThumb] = []
        self.pins_scroll = QScrollArea()
        self.pins_layout = QHBoxLayout()
        self._build_layout()
        self._empty_hint = pg.TextItem(anchor=(0.5, 0.5))
        self._empty_hint.setZValue(50)
        self._empty_hint.hide()
        self.plot_item.addItem(self._empty_hint, ignoreBounds=True)
        self._empty_hint.textItem.document().setDefaultTextOption(
            QTextOption(Qt.AlignmentFlag.AlignHCenter)
        )
        self.plot_item.vb.sigRangeChanged.connect(lambda *_: self._place_empty_hint())
        self.plot_item.vb.sigResized.connect(lambda *_: self._place_empty_hint())
        self._init_volume_toolbar()
        self._init_shortcuts()
        self.toolbar.show_bundles(
            [
                "volume_settings",
                "volume_cut",
                "volume_display",
                "plot_export",
                "image_crosshair",
                "image_autorange",
                "image_colorbar",
                "image_processing",
            ]
        )
        processing = self.toolbar.get_bundle("image_processing")
        for name, action in processing.bundle_actions.items():
            if name != "image_processing_log":
                action().action.setVisible(False)
        self.bec_dispatcher.connect_slot(self.on_scan_status, MessageEndpoints.scan_status())
        self.autorange_mode = "max"
        # Coordinates carry their own units (µm, mm, motor units); no extra SI scaling.
        for side in ("bottom", "left"):
            self.plot_item.getAxis(side).enableAutoSIPrefix(False)
        self._splitter_sized = False
        self._sync_controls()
        self._update_theme(None)
        self._update_hint()
        if self._config_sources() is not None:
            self._start_data_feed()

    # ------------------------------------------------------------------ layout
    def _build_layout(self):
        frame_layout = self.round_plot_widget.layout()
        frame_layout.removeWidget(self.plot_widget)

        area = QWidget(self.round_plot_widget)
        area.setObjectName("volume_area")
        area_layout = QVBoxLayout(area)
        area_layout.setContentsMargins(0, 0, 0, 0)
        area_layout.setSpacing(4)

        self.gl_view = VolumeGLView(area)
        self.gl_view.hovered.connect(self._on_gl_hover)
        self.gl_view.clicked.connect(self._on_gl_click)

        self.splitter = QSplitter(Qt.Orientation.Horizontal, area)
        self.splitter.setObjectName("volume_splitter")
        self.splitter.setChildrenCollapsible(False)
        self.splitter.addWidget(self.gl_view)
        self.splitter.addWidget(self.plot_widget)
        self.splitter.setStretchFactor(0, 11)
        self.splitter.setStretchFactor(1, 9)
        area_layout.addWidget(self.splitter, 1)

        area_layout.addWidget(self._build_cut_bar(area))
        area_layout.addWidget(self._build_cut_strip(area))
        frame_layout.addWidget(area)

    def _build_cut_bar(self, parent: QWidget) -> QWidget:
        bar = QWidget(parent)
        bar.setObjectName("volume_cut_bar")
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(6, 0, 6, 0)
        layout.setSpacing(6)
        title = QLabel("Cut along", bar)
        layout.addWidget(title)
        self.axis_buttons = QButtonGroup(bar)
        self.axis_buttons.setExclusive(True)
        for axis in range(3):
            button = QToolButton(bar)
            button.setObjectName(f"volume_axis_{AXIS_NAMES[axis]}")
            button.setCheckable(True)
            button.setText(AXIS_NAMES[axis])
            button.setToolTip(
                f"Cut perpendicular to {AXIS_NAMES[axis]} (key {AXIS_NAMES[axis].upper()})"
            )
            self.axis_buttons.addButton(button, axis)
            layout.addWidget(button)
        self.axis_buttons.idClicked.connect(self._on_axis_clicked)

        self.cut_slider = QSlider(Qt.Orientation.Horizontal, bar)
        self.cut_slider.setObjectName("volume_cut_slider")
        self.cut_slider.setToolTip(
            "Move the cut. Arrow keys step one voxel, Page Up and Page Down step ten."
        )
        self.cut_slider.setPageStep(10)
        self.cut_slider.valueChanged.connect(self._on_slider)
        layout.addWidget(self.cut_slider, 1)

        self.cut_label = QLabel(bar)
        self.cut_label.setObjectName("volume_cut_label")
        self.cut_label.setMinimumWidth(110)
        self.cut_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.cut_label)
        self.cut_index_label = QLabel(bar)
        self.cut_index_label.setObjectName("volume_cut_index")
        self.cut_index_label.setMinimumWidth(64)
        layout.addWidget(self.cut_index_label)
        return bar

    def _on_axis_clicked(self, axis: int):
        self.cut_axis = axis

    def _build_cut_strip(self, parent: QWidget) -> QWidget:
        strip = QWidget(parent)
        strip.setObjectName("volume_cut_strip")
        layout = QVBoxLayout(strip)
        layout.setContentsMargins(6, 0, 6, 2)
        layout.setSpacing(0)
        self.pins_hint = QLabel(
            "Pinned cuts appear here. Press P, or Shift+click the volume, to pin a cut.", strip
        )
        self.pins_hint.setObjectName("volume_pins_hint")
        self.pins_hint.setWordWrap(True)
        layout.addWidget(self.pins_hint)
        self.pins_scroll.setObjectName("volume_pins_scroll")
        self.pins_scroll.setWidgetResizable(True)
        self.pins_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.pins_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.pins_scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.pins_scroll.setFixedHeight(118)
        holder = QWidget(self.pins_scroll)
        holder.setLayout(self.pins_layout)
        self.pins_layout.setContentsMargins(0, 0, 0, 0)
        self.pins_layout.setSpacing(4)
        self.pins_layout.addStretch(1)
        self.pins_scroll.setWidget(holder)
        layout.addWidget(self.pins_scroll)
        self.pins_scroll.hide()
        return strip

    def _init_volume_toolbar(self):
        components = self.toolbar.components
        components.add_safe(
            "volume_settings",
            MaterialIconAction(
                icon_name="scatter_plot",
                tooltip="Choose devices, scan and colours",
                checkable=True,
                parent=self,
            ),
        )
        self.toolbar.new_bundle("volume_settings").add_action("volume_settings")
        components.get_action("volume_settings").action.triggered.connect(self.show_settings)

        bundle = self.toolbar.new_bundle("volume_cut")
        actions = {
            "volume_mode_click": MaterialIconAction(
                icon_name="ads_click",
                tooltip="Click to cut: click the volume to move the cut there, "
                "Shift+click also pins it",
                checkable=True,
                parent=self,
            ),
            "volume_mode_follow": MaterialIconAction(
                icon_name="pan_tool_alt",
                tooltip="Cut follows pointer: the cut follows the pointer over the volume, "
                "a click pins it",
                checkable=True,
                parent=self,
            ),
            "volume_pin": MaterialIconAction(
                icon_name="push_pin", tooltip="Pin the current cut (P)", parent=self
            ),
            "volume_clip": MaterialIconAction(
                icon_name="content_cut",
                tooltip="Cut away the volume in front of the cut (C)",
                checkable=True,
                parent=self,
            ),
        }
        for name, action in actions.items():
            components.add_safe(name, action)
            bundle.add_action(name)
        components.get_action("volume_mode_click").action.triggered.connect(
            lambda: setattr(self, "mouse_mode", "click")
        )
        components.get_action("volume_mode_follow").action.triggered.connect(
            lambda: setattr(self, "mouse_mode", "follow")
        )
        components.get_action("volume_pin").action.triggered.connect(lambda: self.pin_cut())
        components.get_action("volume_clip").action.toggled.connect(
            lambda checked: setattr(self, "clip_volume", checked)
        )

        display = self.toolbar.new_bundle("volume_display")
        display_actions = {
            "volume_projections": MaterialIconAction(
                icon_name="flip_to_back",
                tooltip="Projections on the walls",
                checkable=True,
                parent=self,
            ),
            "volume_reset_camera": MaterialIconAction(
                icon_name="3d_rotation", tooltip="Reset the 3D view (R)", parent=self
            ),
        }
        for name, action in display_actions.items():
            components.add_safe(name, action)
            display.add_action(name)
        components.get_action("volume_projections").action.toggled.connect(
            lambda checked: setattr(self, "show_projections", checked)
        )
        components.get_action("volume_reset_camera").action.triggered.connect(self.reset_camera)

    @SafeSlot()
    def show_settings(self) -> None:
        """Open the settings, or bring them to the front."""
        if self._settings_dialog is None:
            self._settings_dialog = SettingsDialog(
                self,
                settings_widget=VolumePlotSettings(parent=self, target_widget=self),
                window_title="Volume Plot Settings",
                modal=False,
            )
            self._settings_dialog.resize(560, 330)
            self._settings_dialog.finished.connect(self._on_settings_closed)
            self._settings_dialog.show()
        self._settings_dialog.raise_()
        self._settings_dialog.activateWindow()
        self.toolbar.components.get_action("volume_settings").action.setChecked(True)

    def _on_settings_closed(self):
        self._settings_dialog = None
        self.toolbar.components.get_action("volume_settings").action.setChecked(False)

    def _init_shortcuts(self):
        def shortcut(key: str, slot):
            sc = QShortcut(QKeySequence(key), self)
            sc.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            sc.activated.connect(slot)

        shortcut("P", lambda: self.pin_cut())
        shortcut("C", lambda: setattr(self, "clip_volume", not self.clip_volume))
        shortcut("R", self.reset_camera)
        for axis, name in enumerate(AXIS_NAMES):
            shortcut(name.upper(), lambda a=axis: self._on_axis_clicked(a))

    def _sync_controls(self):
        """Bring toolbar and cut bar in line with the configuration."""
        components = self.toolbar.components
        mode = self.config.mouse_mode
        for name, value in (("volume_mode_click", "click"), ("volume_mode_follow", "follow")):
            action = components.get_action(name).action
            action.blockSignals(True)
            action.setChecked(mode == value)
            action.blockSignals(False)
        for name, value in (
            ("volume_clip", self.config.clip_volume),
            ("volume_projections", self.config.show_projections),
        ):
            action = components.get_action(name).action
            action.blockSignals(True)
            action.setChecked(value)
            action.blockSignals(False)
        button = self.axis_buttons.button(self.config.cut_axis)
        if button is not None:
            button.setChecked(True)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._splitter_sized:
            # QSplitter splits by size hints at first; give the 3D view the larger share
            # once the widget has its real size.
            self._splitter_sized = True
            QTimer.singleShot(0, self._size_splitter)

    def _size_splitter(self):
        total = max(self.splitter.width(), 2)
        self.splitter.setSizes([int(total * 0.56), total - int(total * 0.56)])

    # ------------------------------------------------------------------ theme
    def apply_theme(self, theme: str):
        super().apply_theme(theme)
        if not hasattr(self, "gl_view"):
            return
        dark = theme != "light"
        palette = self.palette()
        background = QColor("#0b0b0f") if dark else palette.window().color()
        self.gl_view.set_dark(dark, background)
        self.gl_view.set_box_color(QColor(255, 255, 255, 70) if dark else QColor(0, 0, 0, 90))
        self._refresh_scene_decor()

    def _accent(self) -> QColor:
        return QColor(get_accent_colors().highlight)

    def _text_color(self) -> QColor:
        return self.palette().windowText().color()

    # ------------------------------------------------------------------ data in
    @SafeSlot(popup_error=True)
    def set_volume(
        self,
        values: np.ndarray,
        x: np.ndarray | None = None,
        y: np.ndarray | None = None,
        z: np.ndarray | None = None,
        labels: tuple[str, str, str] | None = None,
        units: tuple[str, str, str] | None = None,
        value_label: str = "value",
    ) -> None:
        """
        Show a 3D array.

        Args:
            values (np.ndarray): Array of shape (nx, ny, nz); NaN marks voxels without data.
            x (np.ndarray | None): Voxel centre coordinates of the first axis.
            y (np.ndarray | None): Voxel centre coordinates of the second axis.
            z (np.ndarray | None): Voxel centre coordinates of the third axis.
            labels (tuple[str, str, str] | None): Axis names.
            units (tuple[str, str, str] | None): Axis units.
            value_label (str): Name of the values.
        """
        volume = VolumeData.from_array(
            np.asarray(values),
            x=x,
            y=y,
            z=z,
            labels=tuple(labels) if labels else AXIS_NAMES,
            units=tuple(units) if units else ("", "", ""),
            value_label=value_label,
        )
        self.show_volume(volume)

    def show_volume(self, volume: VolumeData) -> None:
        """
        Show a volume, with its marks as pinned cuts.

        The 2D cut is there at once; the 3D view follows when its colours are ready.

        Args:
            volume (VolumeData): The volume.
        """
        self._feed_timer.stop()
        self._stop_data_feed()
        self._start_over()
        self._take_volume(BuiltVolume(volume))
        self._request_job()

    @SafeSlot(popup_error=True)
    def load_demo(self, astigmatism: float = 1.0, central_stop: float = 0.25) -> None:
        """
        Show the simulated astigmatic beam (soft X-ray zone plate, about 1.24 keV).

        The simulation runs in the background; the volume appears when it is done.

        Args:
            astigmatism (float): Astigmatism in waves; it sets the distance of the foci.
            central_stop (float): Central stop radius as a fraction of the aperture.
        """
        self._feed_timer.stop()
        self._stop_data_feed()
        self._start_over()
        self._request_job(
            lambda: BuiltVolume(
                simulate_astigmatic_beam(astigmatism=astigmatism, central_stop=central_stop)
            )
        )

    # ------------------------------------------------------------------ background jobs
    def _start_over(self):
        """Plot something else: nothing that is still being calculated belongs to it."""
        self._generation += 1
        self._wanted_build = None
        self._job_wanted = False
        self._fresh = True
        self._wanted_axis = None
        self._wanted_index = None
        self.set_plot_warning(None)

    def _request_job(self, build: Callable[[], BuiltVolume | None] | None = None):
        """
        Have the volume built and coloured in the background.

        Args:
            build (Callable | None): Makes the volume, in a worker thread; replaces a build
                that still waits. The volume shown is only coloured anew when None.
        """
        if build is not None:
            self._wanted_build = build
        self._job_wanted = True
        self._start_next_job()

    def _start_next_job(self):
        if self._job is not None or not self._job_wanted:
            return
        build, self._wanted_build, self._job_wanted = self._wanted_build, None, False
        if build is None and self.volume is None:
            return
        self._job = VolumeJob(
            self._generation, self._lut, self.config.opacity, volume=self.volume, build=build
        )
        self.submit_task(
            self._job.run, on_complete=self._on_job_done, on_failed=self._on_job_failed
        )
        if self.volume is None:
            self._update_hint()

    @SafeSlot()
    def _on_job_done(self):
        """Show what the worker calculated, unless something else is plotted by now."""
        job, self._job = self._job, None
        if job is None:
            return  # closed in the meantime
        try:
            if job.generation == self._generation and job.colours is not None:
                self._take_result(job)
        finally:
            self._start_next_job()
            if self.volume is None:
                self._update_hint()

    @SafeSlot(str)
    def _on_job_failed(self, error: str):
        """Say in the plot that the calculation failed; the worker has logged it."""
        job, self._job = self._job, None
        if job is not None and job.generation == self._generation:
            reason = error.strip().splitlines()[-1] if error.strip() else "unknown error"
            self.set_plot_warning(f"The volume could not be calculated ({reason})")
        self._start_next_job()
        if self.volume is None:
            self._update_hint()

    def _take_result(self, job: VolumeJob):
        if job.built is None:
            if job.volume is self.volume:
                self._take_colours(job.colours)
            return
        self._take_volume(job.built, job.colours)

    def _take_volume(self, built: BuiltVolume, colours: VolumeColours | None = None):
        """
        Make a volume the one shown.

        A volume that starts anew brings its own cut and pins. An update of a running scan
        keeps camera, cut and pins at their coordinates, also when the grid grows.

        Args:
            built (BuiltVolume): The volume, and the newest point of a running scan.
            colours (VolumeColours | None): Its colours when they are calculated already.
        """
        volume, previous = built.volume, self.volume
        fresh = self._fresh or previous is None
        self._fresh = False
        axis = self.config.cut_axis
        if fresh:
            self._reset_view = True
            self._pinned = [
                (m.axis, volume.index_of(m.axis, m.coordinate), m.label) for m in volume.marks
            ]
            if volume.marks:
                axis = volume.marks[0].axis
            if self._wanted_axis is not None:
                axis = self._wanted_axis
            index = volume.shape[axis] // 2 if self._wanted_index is None else self._wanted_index
        else:
            pins = {}
            for pin_axis, pin_index, label in self._pinned:
                pin_index = volume.index_of(pin_axis, previous.coordinate(pin_axis, pin_index))
                pins.setdefault((pin_axis, pin_index), label)
            self._pinned = [(*key, label) for key, label in pins.items()]
            index = volume.index_of(axis, previous.coordinate(axis, self._cut_index))
        if self._follow_live and built.newest is not None:
            # the layer that receives data, so a running scan is visible
            axis = built.slow_axis
            index = built.newest[axis]
        self.volume = volume
        self._colours = None
        self.config.cut_axis = axis
        self._cut_index = int(np.clip(index, 0, volume.shape[axis] - 1))
        for button_axis, button in enumerate(self.axis_buttons.buttons()):
            name, unit = volume.labels[button_axis], volume.units[button_axis]
            unit = f" ({unit})" if unit else ""
            key = AXIS_NAMES[button_axis].upper()
            button.setText(name)
            button.setToolTip(f"Cut perpendicular to {name}{unit} (key {key})")
        self._sync_controls()
        self._configure_slider()
        if colours is not None:
            self._take_colours(colours)
        else:
            self._apply_cut()
        self._rebuild_thumbs()
        self.volume_changed.emit()

    def _take_colours(self, colours: VolumeColours):
        """Bring the 3D view up to date with the volume."""
        self._colours = colours
        self.gl_view.set_volume(self.volume, colours.rgba, reset_camera=self._reset_view)
        self._reset_view = False
        self._refresh_scene_decor()
        self._apply_cut()

    # ------------------------------------------------------------------ BEC data
    @SafeSlot(popup_error=True)
    def plot(
        self,
        device_x: str,
        device_y: str,
        device_z: str,
        device_value: str,
        signal_x: str | None = None,
        signal_y: str | None = None,
        signal_z: str | None = None,
        signal_value: str | None = None,
        scan_id: str | None = None,
    ) -> None:
        """
        Plot a monitored signal against three positioners, live or from a finished scan.

        A scan that announces its positions, such as a 3D grid scan, fills its whole grid
        from the start; other scans are gridded from the measured positions.

        Args:
            device_x (str): Positioner of the first axis.
            device_y (str): Positioner of the second axis.
            device_z (str): Positioner of the third axis.
            device_value (str): Device whose signal is shown.
            signal_x (str | None): Entry of device_x; the device's hinted signal by default.
            signal_y (str | None): Entry of device_y.
            signal_z (str | None): Entry of device_z.
            signal_value (str | None): Entry of device_value.
            scan_id (str | None): A finished scan. When None, the running scan or, while idle,
                the last one; new scans are followed.
        """
        sources = {}
        for field, device, signal in (
            ("device_x", device_x, signal_x),
            ("device_y", device_y, signal_y),
            ("device_z", device_z, signal_z),
            ("device_value", device_value, signal_value),
        ):
            entry = self.entry_validator.validate_signal(device, signal)
            sources[field] = HeatmapDeviceSignal(device=device, signal=entry)
        for field, source in sources.items():
            setattr(self.config, field, source)
            self.property_changed.emit(field, source.device)
        self._start_data_feed(scan_id)

    @property
    def history_scan_id(self) -> str | None:
        """The finished scan the plot stays on; None while it follows new scans."""
        return self._history_scan_id

    def _set_source(self, field: str, device: str, signal: str | None):
        """
        Set one source of the plot; the plot starts once all of them are set.

        Args:
            field (str): Field of the configuration.
            device (str): Device name; empty clears the source.
            signal (str | None): Its signal; the hinted one when None.
        """
        source = None
        if device:
            entry = self.entry_validator.validate_signal(device, signal)
            source = HeatmapDeviceSignal(device=device, signal=entry)
        if source == getattr(self.config, field):
            return
        setattr(self.config, field, source)
        self.property_changed.emit(field, device)
        if self._config_sources() is not None:
            self._feed_timer.start()

    def _config_sources(self) -> list[SourceKey] | None:
        devices = (
            self.config.device_x,
            self.config.device_y,
            self.config.device_z,
            self.config.device_value,
        )
        if any(d is None for d in devices):
            return None
        return [(d.device, d.signal) for d in devices]

    def _start_data_feed(self, scan_id: str | None = None):
        """
        Bind the plot to a finished scan, or to the running one and those after it. While no
        scan runs, the last one is shown until the next starts.

        Args:
            scan_id (str | None): The finished scan.
        """
        self._feed_timer.stop()
        self._stop_data_feed()
        self._start_over()
        self._history_scan_id = scan_id
        scope = scan_id or ScanTarget.LIVE
        if scan_id is None:
            current = self.client.queue.scan_storage.current_scan
            if current is not None:
                scan_id = current.scan_id
            elif self.client.history:
                scope = scan_id = self.client.history._scan_ids[-1]
        self.scan_id = None
        if scan_id is not None:
            self._move_to_scan(scan_id)
        self._follow_live = scope == ScanTarget.LIVE
        self._subscribe(scope)
        self._update_hint()

    def _subscribe(self, scan: str):
        sources = self._config_sources()
        if sources is None:
            return
        unique = list(dict.fromkeys(sources))
        try:
            self._data_subscription = self.bec_dispatcher.connect_data_subscription(
                self._on_data_update, sources=unique, scan=scan, update_rate=self.update_rate
            )
        except Exception as exc:
            logger.warning(f"VolumePlot could not subscribe to its data: {exc}")
            self._stop_data_feed()
            return
        self._data_subscription_scope = scan
        self._warn_if_unaligned(unique, scan)

    def _stop_data_feed(self):
        self._last_update = None
        if self._data_subscription is None:
            return
        try:
            self.bec_dispatcher.disconnect_data_subscription(self._data_subscription)
        finally:
            self._data_subscription = None

    @SafeSlot(dict, dict)
    def on_scan_status(self, msg: dict, meta: dict):
        """
        Move to a new scan and take the grid it plans.

        Args:
            msg (dict): The content of the scan status message.
            meta (dict): The metadata of the message.
        """
        if self._data_subscription is None or self._history_scan_id is not None:
            return  # nothing plotted, a static volume (demo) or one finished scan
        scan_id = msg.get("scan_id")
        if scan_id is None or self._ignores_scan_status(msg):
            return
        if scan_id != self.scan_id:
            self._move_to_scan(scan_id)
            if self._data_subscription_scope != ScanTarget.LIVE:
                # it showed the last scan while no scan was running
                self._stop_data_feed()
                self._subscribe(ScanTarget.LIVE)
        if self._plan is None:
            self._plan = self._plan_from_scan_info(self._flat_scan_info(msg))
            self._plan_scan_id = scan_id
            if self._plan is not None and self._last_update is not None:
                # the data came first: grid it again, on the full grid of the scan
                self._grid_update(self._last_update)

    def _move_to_scan(self, scan_id: str) -> None:
        """Make ``scan_id`` the scan of the plot; its first data replaces the volume shown."""
        self._start_over()
        self._last_update = None
        self._plan = None
        self._plan_scan_id = None
        self._follow_live = self._history_scan_id is None
        super()._move_to_scan(scan_id)

    def _look_up_plan(self):
        """Take the plan from the scan item, as soon as there is one."""
        if self._plan_scan_id == self.scan_id or self.scan_item is None:
            return
        status = getattr(self.scan_item, "status_message", None)
        if status is not None:
            info = self._flat_scan_info(status.content)
        else:
            metadata = getattr(self.scan_item, "metadata", None) or {}
            info = metadata.get("bec")
            if not info:
                return
        self._plan_scan_id = self.scan_id
        self._plan = self._plan_from_scan_info(info)

    @staticmethod
    def _flat_scan_info(status: dict) -> dict:
        """The content of a scan status as one level, as the scan's file has it."""
        top = {k: v for k, v in status.items() if k != "info" and v is not None}
        return {**(status.get("info") or {}), **top}

    def _plan_from_scan_info(self, info: dict) -> GridPlan | None:
        """
        The planned grid of a scan that moves the three devices of the plot.

        Args:
            info (dict): What the scan says about itself, in its status or in its file.

        Returns:
            GridPlan | None: The plan, or None when the scan announces no position per readout.
        """
        try:
            motors = [str(name) for name in info["scan_report_devices"]]
            positions = info["positions"]
            burst = int(info.get("burst_at_each_point") or 1)
            if info.get("scan_name") == "grid_scan":
                bundle = info["request_inputs"]["arg_bundle"]
                motors = list(json.loads(bundle) if isinstance(bundle, str) else bundle)[0::4]
            columns = tuple(motors.index(device) for device, _ in self._config_sources()[:3])
            if len(positions[0]) != len(motors):
                return None
            if len(positions) * burst != int(info["num_monitored_readouts"]):
                return None  # not one position per readout, for example a fly scan
        except (KeyError, TypeError, ValueError, IndexError, AttributeError):
            return None
        return GridPlan(positions, columns=columns, repeats=burst)

    @SafeSlot(object)
    def _on_data_update(self, update: SubscriptionUpdate) -> None:
        """
        Have the points of one DataAPI update gridded and shown.

        Args:
            update (SubscriptionUpdate): Aligned full-state snapshot.
        """
        sources = self._config_sources()
        if sources is None or self._data_subscription is None:
            return
        if self._data_subscription_scope == ScanTarget.LIVE:
            if not self._take_live_update(update):
                return  # an older scan than the one this plot is on
        elif update.scan_id != self._data_subscription_scope:
            return
        if self._alignment_binding_changed(update):
            self._warn_if_unaligned(list(dict.fromkeys(sources)), self._data_subscription_scope)
        self._look_up_plan()
        self._last_update = update
        self._grid_update(update)

    def _grid_update(self, update: SubscriptionUpdate):
        sources, plan = self._config_sources(), self._plan
        units = tuple(self._device_unit(device) for device, _ in sources[:3])
        self._request_job(lambda: volume_from_update(update, sources, plan, units))

    def _stop_following(self):
        self._follow_live = False

    def _device_unit(self, device: str) -> str:
        try:
            device_obj = self.dev[device]
            return str(device_obj.egu() or "") if hasattr(device_obj, "egu") else ""
        except Exception:  # pylint: disable=broad-except
            return ""

    # ------------------------------------------------------------------ cuts
    def _configure_slider(self):
        if self.volume is None:
            self.cut_slider.setEnabled(False)
            return
        n = self.volume.shape[self.config.cut_axis]
        self._cut_index = int(np.clip(self._cut_index, 0, n - 1))
        self.cut_slider.blockSignals(True)
        self.cut_slider.setRange(0, n - 1)
        self.cut_slider.setValue(self._cut_index)
        self.cut_slider.setEnabled(n > 1)
        self.cut_slider.blockSignals(False)

    @SafeSlot(int)
    def _on_slider(self, value: int):
        self._stop_following()
        self._cut_index = int(value)
        self._schedule_cut()

    def _schedule_cut(self):
        if not self._cut_timer.isActive():
            self._cut_timer.start()

    @SafeSlot()
    def _apply_cut(self):
        """Show the current cut in 3D and in the 2D plot."""
        self._cut_timer.stop()
        volume = self.volume
        if volume is None:
            return
        axis, index = self.config.cut_axis, self._cut_index
        cut = volume.slice(axis, index)
        if self._colours is not None:
            low, high = self._colours.value_range
            normalized = np.clip((cut - low) / (high - low), 0.0, 1.0)
            self.gl_view.set_cut(axis, index, plane_rgba(normalized, self._lut), self._accent())
            self.gl_view.set_clip(axis if self.config.clip_volume else None, index)
        self._show_cut_image(cut, axis)
        coordinate = volume.coordinate(axis, index)
        unit = volume.units[axis]
        self.cut_label.setText(f"{volume.labels[axis]} = {coordinate:.4g} {unit}".rstrip())
        self.cut_index_label.setText(f"{index + 1} / {volume.shape[axis]}")
        if self.cut_slider.value() != index:
            self.cut_slider.blockSignals(True)
            self.cut_slider.setValue(index)
            self.cut_slider.blockSignals(False)
        for thumb in self._thumbs:
            thumb.setChecked(thumb.key[:2] == (axis, index))
        self.cut_changed.emit(axis, index, coordinate)

    def _show_cut_image(self, cut: np.ndarray, axis: int):
        """Put the cut into the image plot; a clearly longer display axis goes horizontal."""
        volume = self.volume
        p, q = VolumeData.plane_axes(axis)
        box = volume.display_box()
        image = cut
        if box[q] >= 1.5 * box[p]:
            # a clearly longer side (the beam axis of a caustic) reads better horizontally
            image, p, q = cut.T, q, p
        transform = QTransform()
        sp, sq = volume.spacing(p), volume.spacing(q)
        transform.translate(volume.extent(p)[0], volume.extent(q)[0])
        transform.scale(sp, sq)
        empty = not np.isfinite(image).any()
        self._update_hint(empty_cut=empty)
        if empty:
            # ImageItem skips all-NaN data and would keep showing the previous cut
            self.main_image.clear()
        else:
            self.main_image.set_data(np.ascontiguousarray(image), transform=transform)
        self.x_label = volume.labels[p]
        self.x_label_units = volume.units[p]
        self.y_label = volume.labels[q]
        self.y_label_units = volume.units[q]
        self.lock_aspect_ratio = volume.units[p] == volume.units[q] and bool(volume.units[p])
        self.image_updated.emit()

    def _update_hint(self, empty_cut: bool = False):
        """Say in the 2D plot why it is empty, if it is."""
        sources = self._config_sources()
        if empty_cut:
            text = "No data in this cut yet"
        elif self.volume is not None:
            text = ""
        elif self._job is not None:
            text = "Calculating the volume…"
        elif sources is None:
            text = "Choose the devices to plot with the first button of the toolbar"
        else:
            names = [device for device, _ in sources]
            text = f"Waiting for a scan of {', '.join(names[:3])} with {names[3]}"
        self._empty_hint.setText(text)
        self._empty_hint.setVisible(bool(text))
        self._place_empty_hint()

    def _place_empty_hint(self):
        if not self._empty_hint.isVisible():
            return
        view_box = self.plot_item.vb
        self._empty_hint.setTextWidth(-1)
        fitting = min(self._empty_hint.textItem.document().idealWidth(), view_box.width() - 16)
        self._empty_hint.setTextWidth(max(fitting, 80))
        self._empty_hint.setPos(view_box.viewRect().center())

    def _on_gl_hover(self, pos: QPointF):
        if self._colours is None or self.config.mouse_mode != "follow":
            return
        index = self.gl_view.pick(pos, self.volume, self.config.cut_axis)
        if index is not None and index != self._cut_index:
            self._stop_following()
            self._cut_index = index
            self._schedule_cut()

    def _on_gl_click(self, pos: QPointF, modifiers: int):
        if self._colours is None:
            return
        shift = bool(modifiers & Qt.KeyboardModifier.ShiftModifier.value)
        if self.config.mouse_mode == "follow":
            self.pin_cut()
            return
        index = self.gl_view.pick(pos, self.volume, self.config.cut_axis)
        if index is None:
            return
        self._stop_following()
        self._cut_index = index
        self._apply_cut()
        if shift:
            self.pin_cut()

    # ------------------------------------------------------------------ pins
    @SafeSlot()
    def pin_cut(self, label: str | None = None) -> None:
        """
        Pin the current cut: it stays outlined in 3D and appears in the cut strip.

        Args:
            label (str | None): Name of the cut; its coordinate when None.
        """
        if self.volume is None:
            return
        axis, index = self.config.cut_axis, self._cut_index
        if any(p[:2] == (axis, index) for p in self._pinned):
            return
        self._pinned.append((axis, index, label or ""))
        self._pinned.sort(key=lambda p: (p[0], p[1]))
        self._refresh_scene_decor()
        self._rebuild_thumbs()

    @SafeSlot()
    def clear_pinned_cuts(self) -> None:
        """Remove all pinned cuts."""
        self._pinned = []
        self._refresh_scene_decor()
        self._rebuild_thumbs()

    def pinned_cuts(self) -> list[dict]:
        """
        The pinned cuts.

        Returns:
            list[dict]: One dict per cut with axis, index, coordinate and label.
        """
        if self.volume is None:
            return []
        return [
            {
                "axis": AXIS_NAMES[a],
                "index": i,
                "coordinate": self.volume.coordinate(a, i),
                "label": label,
            }
            for a, i, label in self._pinned
        ]

    def _remove_pin(self, key: tuple):
        self._pinned = [p for p in self._pinned if p[:2] != key[:2]]
        self._refresh_scene_decor()
        self._rebuild_thumbs()

    def _go_to_pin(self, key: tuple):
        self._stop_following()
        axis, index = key[:2]
        if axis != self.config.cut_axis:
            self.config.cut_axis = axis
            self._sync_controls()
            self._refresh_scene_decor()
        self._cut_index = index
        self._configure_slider()
        self._apply_cut()

    def _rebuild_thumbs(self):
        """Bring the strip in line with the pinned cuts, reusing thumbnails that stay."""
        volume = self.volume
        self.pins_hint.setVisible(not self._pinned)
        self.pins_scroll.setVisible(bool(self._pinned))
        if volume is None or [thumb.key for thumb in self._thumbs] != self._pinned:
            for thumb in self._thumbs:
                self.pins_layout.removeWidget(thumb)
                thumb.hide()
                thumb.deleteLater()
            self._thumbs = []
        if volume is None:
            return
        for position, key in enumerate(self._pinned):
            axis, index, label = key
            coordinate = volume.coordinate(axis, index)
            where = f"{volume.labels[axis]} = {coordinate:.3g} {volume.units[axis]}".rstrip()
            text = f"{label}\n{where}" if label else where
            tooltip = f"{text}\nClick to show, right-click to remove."
            if position == len(self._thumbs):
                thumb = _CutThumb(key, text, tooltip)
                thumb.clicked.connect(lambda _=False, k=(axis, index): self._go_to_pin(k))
                thumb.remove_requested.connect(self._remove_pin)
                self.pins_layout.insertWidget(self.pins_layout.count() - 1, thumb)
                self._thumbs.append(thumb)
            thumb = self._thumbs[position]
            thumb.setText(text)
            thumb.setToolTip(tooltip)
            thumb.setIcon(self._thumb_pixmap(axis, index))
            thumb.setChecked((axis, index) == (self.config.cut_axis, self._cut_index))

    def _thumb_pixmap(self, axis: int, index: int) -> QPixmap:
        volume = self.volume
        cut = volume.slice(axis, index)
        p, q = VolumeData.plane_axes(axis)
        if volume.display_box()[q] >= 1.5 * volume.display_box()[p]:
            cut = cut.T
        finite = cut[np.isfinite(cut)]
        low, high = (finite.min(), finite.max()) if finite.size else (0.0, 1.0)
        norm = np.nan_to_num((cut - low) / ((high - low) or 1.0))
        rgb = self._lut[np.clip((norm * 255).astype(int), 0, 255), :3]
        # array (u, v) with v upwards -> image rows top to bottom
        rgb = np.ascontiguousarray(np.transpose(rgb, (1, 0, 2))[::-1])
        h, w = rgb.shape[:2]
        image = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888).copy()
        return QPixmap.fromImage(image).scaled(
            88, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        )

    def _refresh_scene_decor(self):
        """Pinned outlines, labels and projections in the 3D view."""
        if self._colours is None:
            return
        text = self._text_color()
        self.gl_view.set_pinned_cuts(self._pinned, text)
        self.gl_view.set_labels([p for p in self._pinned if p[2]], text)
        if not self.config.show_projections:
            self.gl_view.set_projections(None, QColor())
            return
        box = np.asarray(self.volume.display_box())
        elongated = box.max() >= 1.5 * np.sort(box)[1]
        projections = {
            axis: projection
            for axis, projection in enumerate(self._colours.projections)
            if not (elongated and axis == int(np.argmax(box)))
        }
        dark = self.palette().window().color().lightness() < 128
        glow = QColor(235, 235, 245) if dark else QColor(40, 40, 60)
        self.gl_view.set_projections(projections, glow)

    # ------------------------------------------------------------------ properties
    @SafeProperty(str)
    def cut_axis(self) -> str:
        """Axis the cut is perpendicular to: "x", "y" or "z"."""
        return AXIS_NAMES[self.config.cut_axis]

    @cut_axis.setter
    def cut_axis(self, value):
        axis = AXIS_NAMES.index(value) if isinstance(value, str) else int(value)
        if axis not in (0, 1, 2):
            raise ValueError("cut_axis must be x, y or z.")
        self._stop_following()
        self._wanted_axis = axis
        self._wanted_index = None
        if axis == self.config.cut_axis and self.volume is not None:
            self._sync_controls()
            return
        self.config.cut_axis = axis
        if self.volume is not None:
            self._cut_index = self.volume.shape[axis] // 2
        self._sync_controls()
        self._configure_slider()
        self._apply_cut()

    @SafeProperty(int)
    def cut_index(self) -> int:
        """Voxel index of the cut along the cut axis."""
        return self._cut_index

    @cut_index.setter
    def cut_index(self, value: int):
        self._stop_following()
        self._wanted_index = int(value)
        if self.volume is None:
            self._cut_index = int(value)
            return
        self._cut_index = int(np.clip(value, 0, self.volume.shape[self.config.cut_axis] - 1))
        self._configure_slider()
        self._apply_cut()

    def cut_coordinate(self) -> float | None:
        """Coordinate of the current cut along the cut axis."""
        if self.volume is None:
            return None
        return self.volume.coordinate(self.config.cut_axis, self._cut_index)

    @SafeProperty(str)
    def mouse_mode(self) -> str:
        """What the pointer does over the volume: "click" (click to cut) or "follow"."""
        return self.config.mouse_mode

    @mouse_mode.setter
    def mouse_mode(self, value: str):
        if value not in ("click", "follow"):
            raise ValueError('mouse_mode must be "click" or "follow".')
        self.config.mouse_mode = value
        self._sync_controls()

    @SafeProperty(bool)
    def clip_volume(self) -> bool:
        """Hide the volume in front of the cut."""
        return self.config.clip_volume

    @clip_volume.setter
    def clip_volume(self, value: bool):
        self.config.clip_volume = bool(value)
        self._sync_controls()
        self._apply_cut()

    @SafeProperty(bool)
    def show_projections(self) -> bool:
        """Show projections on the far walls of the box."""
        return self.config.show_projections

    @show_projections.setter
    def show_projections(self, value: bool):
        self.config.show_projections = bool(value)
        self._sync_controls()
        self._refresh_scene_decor()

    @SafeProperty(float)
    def opacity(self) -> float:
        """Opacity of the brightest voxel, 0..1."""
        return self.config.opacity

    @opacity.setter
    def opacity(self, value: float):
        self.config.opacity = float(np.clip(value, 0.0, 1.0))
        self._recolor()

    @SafeProperty(str)
    def color_map(self) -> str:
        """Colour map of the volume, the cut and the pinned cuts."""
        return self.config.color_map

    @color_map.setter
    def color_map(self, value: str):
        ImageBase.color_map.fset(self, value)
        self._lut = self._make_lut(self.config.color_map)
        self._recolor()

    # The cut image's processing, as the image toolbar expects it (only log is offered).
    @SafeProperty(bool, auto_emit=True)
    def log(self) -> bool:
        """Logarithmic colour scale of the cut."""
        return self.main_image.log

    @log.setter
    def log(self, enable: bool):
        self.main_image.log = enable

    @SafeProperty(bool, auto_emit=True)
    def fft(self) -> bool:
        """FFT of the cut."""
        return self.main_image.fft

    @fft.setter
    def fft(self, enable: bool):
        self.main_image.fft = enable

    @SafeProperty(bool, auto_emit=True)
    def transpose(self) -> bool:
        """Transpose the cut."""
        return self.main_image.transpose

    @transpose.setter
    def transpose(self, enable: bool):
        self.main_image.transpose = enable

    @SafeProperty(int)
    def num_rotation_90(self) -> int:
        """Counterclockwise quarter turns of the cut."""
        return self.main_image.num_rotation_90

    @num_rotation_90.setter
    def num_rotation_90(self, value: int):
        self.main_image.num_rotation_90 = value

    @property
    def main_image(self) -> ImageItem:
        """The image item showing the current cut."""
        return self.layer_manager["main"].image

    @SafeSlot()
    def reset_camera(self) -> None:
        """Look at the whole volume from the default direction."""
        self.gl_view.reset_camera()

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _make_lut(name: str | None) -> np.ndarray:
        cmap = pg.colormap.get(name or "plasma")
        if cmap is None:
            cmap = pg.colormap.get("plasma")
        return cmap.getLookupTable(0.0, 1.0, 256, alpha=False).astype(np.ubyte)

    def _recolor(self):
        if self.volume is None:
            return
        self._request_job()
        self._apply_cut()
        self._rebuild_thumbs()

    def cleanup(self):
        self._cut_timer.stop()
        self._feed_timer.stop()
        if self._settings_dialog is not None:
            self._settings_dialog.reject()
        self._stop_data_feed()
        self._start_over()
        self._job = None  # a job that still runs finds nobody to report to
        self.gl_view.cleanup()
        super().cleanup()


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtCore import QCoreApplication
    from qtpy.QtWidgets import QApplication

    from bec_widgets.utils.colors import apply_theme

    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    app = QApplication(sys.argv)
    apply_theme("dark")
    widget = VolumePlot()
    widget.load_demo()
    widget.resize(1400, 820)
    widget.show()
    sys.exit(app.exec())
