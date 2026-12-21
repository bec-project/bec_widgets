from __future__ import annotations

from collections.abc import Iterable, Mapping
from enum import Enum
from numbers import Integral, Real
from typing import TYPE_CHECKING, Literal, TypeAlias

import numpy as np
import pyqtgraph as pg
from bec_lib import bec_logger
from bec_lib.data_api import CorrelationGroup, ScanTarget, SourceKey, SubscriptionUpdate
from bec_lib.data_api.scenarios import queue_matches
from bec_lib.scan_data_container import ScanDataContainer
from bec_lib.scan_items import ScanItem
from qtpy.QtCore import QPoint, QPointF, Qt, Signal
from qtpy.QtWidgets import QFrame, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout, QWidget

from bec_widgets.utils.bec_connector import ConnectionConfig
from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.crosshair import Crosshair
from bec_widgets.utils.entry_validator import EntryValidator
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.utils.fps_counter import FPSCounter
from bec_widgets.utils.plot_indicator_items import BECArrowItem, BECTickItem
from bec_widgets.utils.qt_data_subscription import QtDataSubscription
from bec_widgets.utils.side_panel import SidePanel
from bec_widgets.utils.signal_classification import SignalCategory, classify_signal_info
from bec_widgets.utils.toolbars.actions import MaterialIconAction
from bec_widgets.utils.toolbars.performance import PerformanceConnection, performance_bundle
from bec_widgets.utils.toolbars.toolbar import ModularToolBar
from bec_widgets.utils.widget_state_manager import WidgetStateManager
from bec_widgets.widgets.containers.layout_manager.layout_manager import LayoutManagerWidget
from bec_widgets.widgets.plots.plot_info_label import PlotInfoLabel
from bec_widgets.widgets.plots.setting_menus.axis_settings import AxisSettings
from bec_widgets.widgets.plots.toolbar_components.axis_settings_popup import (
    AxisSettingsPopupConnection,
    axis_popup_bundle,
)
from bec_widgets.widgets.plots.toolbar_components.mouse_interactions import (
    MouseInteractionConnection,
    mouse_interaction_bundle,
)
from bec_widgets.widgets.plots.toolbar_components.plot_export import (
    PlotExportConnection,
    plot_export_bundle,
)
from bec_widgets.widgets.plots.toolbar_components.roi import RoiConnection, roi_bundle

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import (
        DeviceComboBox,
    )
    from bec_widgets.widgets.control.device_input.signal_combobox.signal_combobox import (
        SignalComboBox,
    )

logger = bec_logger.logger

ScanInfoSource: TypeAlias = ScanItem | ScanDataContainer | None
ScanInfoMode: TypeAlias = Literal["live", "history"]

#: How many of the latest scans a plot keeps the first status timestamp of.
_STATUSES_KEPT = 16


class BECViewBox(pg.ViewBox):
    sigPaint = Signal()

    def paint(self, painter, opt, widget):
        super().paint(painter, opt, widget)
        self.sigPaint.emit()

    def itemBoundsChanged(self, item):
        self._itemBoundsCache.pop(item, None)
        if (self.state["autoRange"][0] is not False) or (self.state["autoRange"][1] is not False):
            # check if the call is coming from a mouse-move event
            if hasattr(item, "skip_auto_range") and item.skip_auto_range:
                return
            self._autoRangeNeedsUpdate = True
            self.update()


class UIMode(Enum):
    NONE = 0
    POPUP = 1
    SIDE = 2


class PlotBase(BECWidget, QWidget):
    PLUGIN = False
    RPC = False
    #: Default data-update rate in Hz; widgets override it to match their
    #: render cost (see the ``update_rate`` property).
    DEFAULT_UPDATE_RATE: float = 25.0
    #: The DataAPI subscription of the widget; the subclasses that plot through one set it.
    _data_subscription: QtDataSubscription | None = None
    #: The (subscription, scan, binding revision) the alignment of the sources was last checked for.
    _alignment_binding: tuple | None = None
    #: The latest scans whose status the plot saw, each with the timestamp of its first status.
    _status_seen: tuple[tuple[str, float], ...] = ()
    #: The scan the plot shows and its scan item; the plots that follow scans set them.
    scan_id: str | None = None
    scan_item: ScanItem | ScanDataContainer | None = None
    BASE_USER_ACCESS = [
        "enable_toolbar",
        "enable_toolbar.setter",
        "enable_side_panel",
        "enable_side_panel.setter",
        "enable_fps_monitor",
        "enable_fps_monitor.setter",
        "show_info_label",
        "show_info_label.setter",
        "set",
        "title",
        "title.setter",
        "x_label",
        "x_label.setter",
        "y_label",
        "y_label.setter",
        "x_limits",
        "x_limits.setter",
        "y_limits",
        "y_limits.setter",
        "x_grid",
        "x_grid.setter",
        "y_grid",
        "y_grid.setter",
        "inner_axes",
        "inner_axes.setter",
        "outer_axes",
        "outer_axes.setter",
        "lock_aspect_ratio",
        "lock_aspect_ratio.setter",
        "auto_range",
        "auto_range_x",
        "auto_range_x.setter",
        "auto_range_y",
        "auto_range_y.setter",
        "x_log",
        "x_log.setter",
        "y_log",
        "y_log.setter",
        "legend_label_size",
        "legend_label_size.setter",
        "minimal_crosshair_precision",
        "minimal_crosshair_precision.setter",
        "update_rate",
        "update_rate.setter",
        "screenshot",
    ]
    USER_ACCESS = [*BECWidget.USER_ACCESS, *BASE_USER_ACCESS]

    # Custom Signals
    property_changed = Signal(str, object)
    crosshair_position_changed = Signal(tuple)
    crosshair_position_clicked = Signal(tuple)
    crosshair_coordinates_changed = Signal(tuple)
    crosshair_coordinates_clicked = Signal(tuple)
    crosshair_coordinates_pinned = Signal(tuple)
    crosshair_pin_cleared = Signal()

    def __init__(
        self,
        parent: QWidget | None = None,
        config: ConnectionConfig | None = None,
        client=None,
        gui_id: str | None = None,
        popups: bool = True,
        **kwargs,
    ) -> None:
        if config is None:
            config = ConnectionConfig(widget_class=self.__class__.__name__)
        super().__init__(parent=parent, client=client, gui_id=gui_id, config=config, **kwargs)

        # For PropertyManager identification
        self.get_bec_shortcuts()

        # Layout Management
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        self.layout_manager = LayoutManagerWidget(parent=self)
        self.layout_manager.layout.setContentsMargins(0, 0, 0, 0)
        self.layout_manager.layout.setSpacing(0)

        # Property Manager
        self.state_manager = WidgetStateManager(self)

        # Entry Validator
        self.entry_validator = EntryValidator(self.dev)

        # Base widgets elements
        self._popups = popups
        self._ui_mode = UIMode.POPUP if popups else UIMode.SIDE
        self.axis_settings_dialog = None
        self.plot_widget = pg.GraphicsLayoutWidget(parent=self)
        self.plot_widget.ci.setContentsMargins(0, 0, 0, 0)
        self.plot_item = pg.PlotItem(viewBox=BECViewBox(enableMenu=True))
        self.plot_widget.addItem(self.plot_item)
        self.plot_item.visible_items = lambda: self.visible_items
        self.side_panel = SidePanel(self, orientation="left", panel_max_width=280)

        # PlotItem Addons
        self.plot_item.addLegend()
        self.info_label = PlotInfoLabel()
        self.info_label.setParentItem(self.plot_item.vb)
        self._scan_info_rows: list[tuple[str, object | None]] = []
        self._custom_info_rows: list[tuple[str, object | None]] = []
        self._warning_rows: list[tuple[str, object | None]] = []
        #: What the plot says while the stored scan it is pinned to is not in the history.
        self._missing_scan_text: str | None = None
        self._data_rows: list[tuple[str, object | None]] = []
        self._data_warnings: dict[str, str] = {}
        self.crosshair = None
        # Holds a pin that outlived its crosshair (e.g. crosshair toggled off) so it
        # can be re-adopted when the crosshair is hooked again.
        self._detached_pin = None
        self.fps_monitor = None
        self.fps_label = QLabel(alignment=Qt.AlignmentFlag.AlignRight)
        self._user_x_label = ""
        self._x_label_suffix = ""
        self._x_axis_units = ""
        self._user_y_label = ""
        self._y_label_suffix = ""
        self._y_axis_units = ""
        self._minimal_crosshair_precision = 3
        self._update_rate = min(100.0, max(1.0, float(self.DEFAULT_UPDATE_RATE)))

        # Plot Indicator Items
        self.tick_item = BECTickItem(parent=self, plot_item=self.plot_item)
        self.arrow_item = BECArrowItem(parent=self, plot_item=self.plot_item)

        # Visibility States
        self._toolbar_visible = True
        self._enable_fps_monitor = False
        self._show_info_label = False
        self._outer_axes_visible = self.plot_item.getAxis("top").isVisible()
        self._inner_axes_visible = self.plot_item.getAxis("bottom").isVisible()

        self.toolbar = ModularToolBar(parent=self, orientation="horizontal")
        self._init_toolbar()

        self._init_ui()

        self._update_theme(None)

    def apply_theme(self, theme: str):
        if hasattr(self, "info_label"):
            self.info_label.set_theme(theme)
        for indicator in (getattr(self, "tick_item", None), getattr(self, "arrow_item", None)):
            if indicator is not None:
                indicator.refresh_theme_colors()

    def _init_ui(self):
        self.layout.addWidget(self.layout_manager)
        # Rounded plot background, painted by the theme QSS (QFrame[variant="plot_background"])
        self.round_plot_widget = QFrame(parent=self)
        self.round_plot_widget.setProperty("variant", "plot_background")
        self.round_plot_widget.setProperty("frameless", True)
        self.round_plot_widget.setProperty("skip_settings", True)
        self.round_plot_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        plot_frame_layout = QHBoxLayout(self.round_plot_widget)
        plot_frame_layout.setContentsMargins(5, 5, 5, 5)
        plot_frame_layout.addWidget(self.plot_widget)

        self.layout_manager.add_widget(self.round_plot_widget)
        self.layout_manager.add_widget_relative(self.fps_label, self.round_plot_widget, "top")
        self.fps_label.hide()
        self.layout_manager.add_widget_relative(self.side_panel, self.round_plot_widget, "left")
        self.layout_manager.add_widget_relative(self.toolbar, self.fps_label, "top")

        self.ui_mode = self._ui_mode  # to initiate the first time

        # PlotItem ViewBox Signals
        self.plot_item.vb.sigStateChanged.connect(self.viewbox_state_changed)

    def _init_toolbar(self):
        self.toolbar.add_bundle(performance_bundle(self.toolbar.components))
        self.toolbar.add_bundle(plot_export_bundle(self.toolbar.components))
        self.toolbar.add_bundle(mouse_interaction_bundle(self.toolbar.components))
        self.toolbar.add_bundle(roi_bundle(self.toolbar.components))
        self.toolbar.add_bundle(axis_popup_bundle(self.toolbar.components))
        self.toolbar.components.add_safe(
            "plot_info_label",
            MaterialIconAction(
                icon_name="info", tooltip="Show Plot Info", checkable=True, parent=self
            ),
        )
        self.toolbar.get_bundle("axis_popup").add_action("plot_info_label")
        self.toolbar.components.get_action("plot_info_label").action.triggered.connect(
            self.toggle_info_label
        )

        self.toolbar.connect_bundle(
            "plot_base", PlotExportConnection(self.toolbar.components, self)
        )
        self.toolbar.connect_bundle(
            "plot_base", PerformanceConnection(self.toolbar.components, self)
        )
        self.toolbar.connect_bundle(
            "plot_base", MouseInteractionConnection(self.toolbar.components, self)
        )
        self.toolbar.connect_bundle("plot_base", RoiConnection(self.toolbar.components, self))
        self.toolbar.connect_bundle(
            "plot_base", AxisSettingsPopupConnection(self.toolbar.components, self)
        )

        # hide some options by default
        self.toolbar.toggle_action_visibility("fps_monitor", False)
        self._sync_info_label_action()

        # Get default viewbox state
        self.toolbar.show_bundles(
            ["plot_export", "mouse_interaction", "roi", "performance", "axis_popup"]
        )

    def add_side_menus(self):
        """Adds multiple menus to the side panel."""
        # Setting Axis Widget
        try:
            axis_setting = AxisSettings(parent=self, target_widget=self)
            self.side_panel.add_menu(
                action_id="axis",
                icon_name="settings",
                tooltip="Show Axis Settings",
                widget=axis_setting,
                title="Axis Settings",
            )
        except ValueError:
            return

    def reset_legend(self):
        """In the case that the legend is not visible, reset it to be visible to top left corner"""
        self.plot_item.legend.autoAnchor(50)

    ################################################################################
    # Plot Info Label
    ################################################################################

    @SafeProperty(bool, auto_emit=True, doc="Show the plot info label.")
    def show_info_label(self) -> bool:
        """Whether the plot info label is shown."""
        return self._show_info_label

    @show_info_label.setter
    def show_info_label(self, value: bool) -> None:
        """Show or hide the plot info label."""
        visible = bool(value)
        if visible and not self._show_info_label:
            self.info_label.reset_position()
        self._show_info_label = visible
        self._sync_info_label_visibility()
        self._sync_info_label_action()

    @SafeSlot()
    def toggle_info_label(self) -> None:
        """Toggle the plot info label visibility."""
        self.show_info_label = not self.show_info_label

    def set_info_label_rows(
        self, rows: Mapping[str, object | None] | Iterable[tuple[str, object | None]]
    ) -> None:
        """Show caller-defined rows in the info label, below the scan rows.

        The rows replace previously submitted custom rows and survive scan updates.
        """
        self._custom_info_rows = list(rows.items() if isinstance(rows, Mapping) else rows)
        self._render_info_label()

    def clear_info_label(self) -> None:
        """Clear the scan rows and the custom rows of the info label."""
        self._scan_info_rows = []
        self._custom_info_rows = []
        self._render_info_label()

    def set_plot_warning(self, text: str | None) -> None:
        """Show (or clear, with None) a warning row in the info label, even if it is hidden."""
        self._warning_rows = [("Warning", text)] if text else []
        self._render_info_label()

    @property
    def plot_warning(self) -> str:
        """The warning the plot shows in its info label, or empty."""
        return str(self._warning_rows[0][1]) if self._warning_rows else ""

    def _say_scan_missing(self, scan_id: str | None) -> None:
        """
        Say in the plot that the stored scan it is pinned to is not in the history, for
        example after a profile was loaded on another beamline; None takes it back.
        """
        text = f"The stored scan {scan_id} is not available" if scan_id else None
        if text is None and self.plot_warning != (self._missing_scan_text or ""):
            # Another warning took the row meanwhile: leave it.
            self._missing_scan_text = None
            return
        if text is None and self._missing_scan_text is None:
            return
        self._missing_scan_text = text
        self.set_plot_warning(text)

    def set_data_warning(self, text: str | None, group: str = "") -> None:
        """
        Show (or clear, with None) what the DataAPI reports about the plotted data.

        Args:
            text(str | None): The warning, or None to clear it.
            group(str): Whose warning it is (a correlation group or a scan); the row
                shows the warnings of all groups.
        """
        if text:
            self._data_warnings[group] = text
        else:
            self._data_warnings.pop(group, None)
        self._render_data_warnings()

    def clear_data_warnings(
        self, scope: str = "", keep: Iterable[CorrelationGroup] | None = None
    ) -> None:
        """
        Drop what one DataAPI subscription reported (see :meth:`report_data_state`).

        Args:
            scope(str): The scope its warnings were reported under.
            keep(Iterable[CorrelationGroup] | None): Correlation groups whose warnings stay, for a
                subscription that lives on with other sources; None drops all of them.
        """
        prefix = f"{scope}/"
        kept = {f"{prefix}{group}" for group in keep or ()}
        for key in [k for k in self._data_warnings if k.startswith(prefix) and k not in kept]:
            del self._data_warnings[key]
        self._render_data_warnings()

    def _render_data_warnings(self) -> None:
        joined = "; ".join(dict.fromkeys(self._data_warnings.values()))
        rows = [("Data", joined)] if joined else []
        if rows != self._data_rows:
            self._data_rows = rows
            self._render_info_label()

    def report_data_state(
        self,
        update: SubscriptionUpdate,
        subscription: QtDataSubscription | None = None,
        scope: str = "",
    ) -> None:
        """Show the warnings of one DataAPI update (see :meth:`data_warning_of`)."""
        group = update.metadata.get("group", "")
        self.set_data_warning(self.data_warning_of(update, subscription), f"{scope}/{group}")

    @staticmethod
    def data_warning_of(
        update: SubscriptionUpdate, subscription: QtDataSubscription | None = None
    ) -> str | None:
        """
        Put what a DataAPI update says about its sources into one line for the user.

        Covers a failed source (``error``), a live stream whose beginning was already gone
        (``stream_trimmed``), sources that trail the others and sources no data path serves.
        Without any of these the result is None.

        Args:
            update (SubscriptionUpdate): The update.
            subscription (QtDataSubscription | None): The subscription it came from, for the
                unserved sources.

        Returns:
            str | None: The warning text, or None.
        """

        def name(key: SourceKey) -> str:
            return f"{key[0]}.{key[1]}"

        parts = []
        for key, source in update.sources.items():
            metadata = source.metadata
            if metadata.get("error"):
                parts.append(f"{name(key)}: {metadata['error']}")
            if metadata.get("stream_trimmed"):
                parts.append(f"{name(key)}: the start of the live stream is no longer available")
        lagging = update.metadata.get("lagging_sources") or []
        if lagging:
            parts.append(f"{', '.join(name(key) for key in lagging)}: behind the other signals")
        unbound = subscription.unbound_sources if subscription is not None else []
        if unbound:
            reason = (
                "not available in this scan" if update.has_scan else "has no live value to follow"
            )
            parts.append(f"{', '.join(name(key) for key in unbound)}: {reason}")
        return "; ".join(dict.fromkeys(parts)) or None

    def _alignment_labels(
        self, sources: list[tuple[str, str]], scan: str | None
    ) -> dict[tuple[str, str], CorrelationGroup] | None:
        """Correlation group per source from the DataAPI, or None if unavailable."""
        try:
            groups = self.client.data_api.correlation_groups(list(sources), scan=scan)
        except (ValueError, RuntimeError) as exc:  # an unknown scan, or the DataAPI is closed
            logger.debug(f"Correlation groups unavailable: {exc}")
            return None
        return {tuple(key): label for label, keys in groups.items() for key in keys}

    def _plotted_alignment_labels(
        self, sources: list[tuple[str, str]], scan: str | None
    ) -> dict[tuple[str, str], CorrelationGroup] | None:
        """
        Correlation group per plotted source.

        Once the data subscription is bound, its groups decide (the scan's own readout
        priorities); sources without data in the bound scan are left out. Before that,
        the DataAPI classifies ``scan`` (for an idle ``"live"``: a guess from the
        device configuration).
        """
        subscription = self._data_subscription
        groups = subscription.groups if subscription is not None else {}
        if not groups:
            return self._alignment_labels(sources, scan)
        unbound = set(subscription.unbound_sources)
        return {
            tuple(key): label
            for label, keys in groups.items()
            for key in keys
            if tuple(key) not in unbound
        }

    def _scan_number_and_state(self, scan_id: str | None) -> tuple[int | None, bool]:
        """Scan number of ``scan_id`` and whether the scan still runs (no file I/O)."""
        if not scan_id:
            return None, False
        item = self.client.queue.scan_storage.find_scan_by_ID(scan_id)
        if item is not None:
            number = item.scan_number
            running = item.status == "open" and item.status_message is not None
        else:
            message = self.client.history.get_message(scan_id)
            number, running = getattr(message, "scan_number", None), False
        return (int(number) if isinstance(number, Integral) else None), running

    def _find_scan_item(self, scan_id: str) -> ScanInfoSource:
        """The item of a scan: from the scan storage, or from the history once it is stored."""
        item = self.client.queue.scan_storage.find_scan_by_ID(scan_id)
        return item if item is not None else self.client.history.get_by_scan_id(scan_id)

    def _scan_start(self, scan_id: str) -> float | None:
        """When a scan started, from the scan storage or the history; None if unknown."""
        item = self.client.queue.scan_storage.find_scan_by_ID(scan_id)
        if item is not None:
            started = item.start_time or getattr(item.status_message, "timestamp", None)
        else:
            started = getattr(self.client.history.get_message(scan_id), "start_time", None)
        return float(started) if isinstance(started, Real) else None

    def _ignores_scan_status(self, msg: dict) -> bool:
        """
        Whether a scan status is not for this plot: its scan runs in another queue than the
        client's default one, or it is a late status of a scan before the one the plot is on.

        Args:
            msg (dict): The content of the scan status message.
        """
        scan_id = msg.get("scan_id")
        if scan_id is not None and scan_id != self.scan_id:
            queue = (msg.get("info") or {}).get("scan_queue")
            if not queue_matches(queue, self.client.queue.get_default_scan_queue()):
                return True
        return self._is_older_scan(scan_id, msg.get("timestamp"))

    def _is_older_scan(self, scan_id: str, timestamp: float | None = None) -> bool:
        """
        Whether the status of a scan is a late one of a scan before the one this plot is on.

        The scans are ordered by their start. A scan that is not stored yet started no later
        than the first status the plot saw of it was sent, so it is ordered by that one. The
        timestamp is the one of the message, on the clock of the scan starts.

        Args:
            scan_id (str): The scan of the status message.
            timestamp (float | None): The timestamp of the status message.
        """
        if scan_id is None or scan_id == self.scan_id:
            return False
        if isinstance(timestamp, Real) and all(seen != scan_id for seen, _ in self._status_seen):
            self._status_seen = (*self._status_seen, (scan_id, float(timestamp)))[-_STATUSES_KEPT:]
        own, other = self._known_start(self.scan_id), self._known_start(scan_id)
        return own is not None and other is not None and other < own

    def _known_start(self, scan_id: str | None) -> float | None:
        """When a scan started; for a scan that is not stored yet, its first status seen."""
        if scan_id is None:
            return None
        started = self._scan_start(scan_id)
        if started is None:
            started = next((stamp for seen, stamp in self._status_seen if seen == scan_id), None)
        return started

    def _is_late_live_update(self, update: SubscriptionUpdate) -> bool:
        """
        Whether a live update shows an older scan than the one this plot is on.

        The scan status moves the plot to a new scan. The live subscription follows on its
        own, and can deliver a snapshot of an earlier scan in between. The later scan is the
        one that started later, as for the Data API: scan numbers start again with a new
        experiment. A scan that is not known yet (its status came before its scan item) is
        the newest.
        """
        if None in (self.scan_id, update.scan_id) or update.scan_id == self.scan_id:
            return False
        own, other = self._scan_start(self.scan_id), self._scan_start(update.scan_id)
        return own is None or other is None or other < own

    def _take_live_update(self, update: SubscriptionUpdate) -> bool:
        """
        Whether a live update is to be drawn; the plot moves to a newer scan first.

        An update of an older scan than the plot is on is dropped. For one of a newer scan
        (the subscription is ahead of the scan status) the plot moves to that scan, so
        that what it shows and the scan it shows it for change together.
        """
        if update.scan_id in (None, self.scan_id):
            if self.scan_item is None and self.scan_id is not None:
                self._take_late_scan_item()
            return True
        if self._is_late_live_update(update):
            return False
        self._move_to_scan(update.scan_id)
        return True

    def _take_late_scan_item(self) -> None:
        """Take the scan item of the plot's scan when the scan status came before it existed."""
        self.scan_item = self.client.queue.scan_storage.find_scan_by_ID(self.scan_id)

    def _move_to_scan(self, scan_id: str) -> None:
        """Make ``scan_id`` the scan of the plot; a plot adds what a new scan means to it."""
        self.scan_id = scan_id
        self.scan_item = self._find_scan_item(scan_id)

    def _alignment_binding_changed(self, update: SubscriptionUpdate) -> bool:
        """Whether ``update`` comes from a binding the alignment was not checked against."""
        binding = (id(self._data_subscription), update.scan_id, update.generation)
        if binding == self._alignment_binding:
            return False
        self._alignment_binding = binding
        return True

    def _warn_if_unaligned(self, sources: list[tuple[str, str]], scan: str | None) -> None:
        """Warn when sources that are plotted against each other cannot be aligned."""
        labels = self._plotted_alignment_labels(sources, scan)
        if labels is None:
            return
        if len({labels[key] for key in map(tuple, sources) if key in labels}) > 1:
            names = ", ".join(f"{device}.{entry}" for device, entry in sources)
            text = f"{names} cannot be aligned point by point (not recorded together)"
            logger.warning(text)
            self.set_plot_warning(text)
        else:
            self.set_plot_warning(None)

    def _alignment_candidates(self, name: str) -> list[tuple[str, str]]:
        """Sources of one device a picker can offer: its main signal and its async signals."""
        candidates = [(name, name)]
        device_info = self.dev[name]._info or {}  # pylint: disable=protected-access
        signals = device_info.get("signals", {})
        for info in signals.values() if isinstance(signals, dict) else ():
            obj_name = info.get("obj_name") if isinstance(info, dict) else None
            if obj_name and classify_signal_info(info) is SignalCategory.ASYNC:
                candidates.append((name, obj_name))
        return list(dict.fromkeys(candidates))

    def compatible_devices(
        self, anchors: list[tuple[str, str]], scan: str | None = ScanTarget.LIVE
    ) -> list[str] | None:
        """
        Devices with a signal that can be aligned with all ``anchors`` (to filter pickers).

        A device qualifies through its main signal or any of its async signals, so the
        sub-signals of one AsyncMultiSignal make their device compatible with each other.

        Args:
            anchors (list[tuple[str, str]]): Sources already chosen.
            scan (str | None): Scan to classify for (``"live"``: the running or next scan).

        Returns:
            list[str] | None: Compatible device names, or None when no filter applies.
        """
        anchors = [tuple(anchor) for anchor in anchors if anchor and anchor[0]]
        names = list(self.dev.keys())
        if not anchors or not names:
            return None
        candidates = {name: self._alignment_candidates(name) for name in names}
        sources = anchors + [key for keys in candidates.values() for key in keys]
        labels = self._alignment_labels(list(dict.fromkeys(sources)), scan)
        if labels is None:
            return None
        anchor_labels = {labels.get(anchor) for anchor in anchors}
        if len(anchor_labels) != 1:
            return None  # the anchors themselves cannot be aligned: do not filter
        label = anchor_labels.pop()
        return [name for name in names if any(labels.get(key) == label for key in candidates[name])]

    def _render_info_label(self) -> None:
        self.info_label.set_rows(
            [*self._scan_info_rows, *self._custom_info_rows, *self._warning_rows, *self._data_rows]
        )
        self._sync_info_label_visibility()
        self._sync_info_label_action()

    def set_scan_info(
        self,
        *,
        scan_number: int | str | None = None,
        scan_name: str | None = None,
        mode: ScanInfoMode | None = None,
        extra_rows: Iterable[tuple[str, object | None]] | None = None,
    ) -> None:
        """Submit the common scan rows (scan number with mode, scan name) to the info label."""
        rows: list[tuple[str, object | None]] = []
        if scan_number is not None:
            rows.append(("Scan", f"{scan_number} ({mode})" if mode else scan_number))
        if scan_name is not None:
            rows.append(("Scan Name", scan_name))
        if extra_rows:
            rows.extend(extra_rows)
        self._scan_info_rows = rows
        self._render_info_label()

    def update_scan_info_from_source(self, scan_source: ScanInfoSource) -> None:
        """
        Show the scan rows of a live ScanItem or a history ScanDataContainer.

        Args:
            scan_source(ScanInfoSource): The source of the scan information, which can be a ScanItem, ScanDataContainer, or None.
        """
        if isinstance(scan_source, ScanItem) and scan_source.status_message is not None:
            status_message = scan_source.status_message
            self.set_scan_info(
                scan_number=status_message.scan_number,
                scan_name=status_message.scan_name,
                mode="live",
            )
        elif isinstance(scan_source, ScanDataContainer):
            metadata = scan_source.metadata.get("bec", {})
            self.set_scan_info(
                scan_number=metadata.get("scan_number"),
                scan_name=metadata.get("scan_name"),
                mode="history",
            )
        else:
            self.set_scan_info()

    def remove_info_label_action(self) -> None:
        """Remove the info label toolbar button, for widgets that never populate the label."""
        component = self.toolbar.components.get_action("plot_info_label")
        component.action.triggered.disconnect(self.toggle_info_label)
        self.toolbar.components.remove_action("plot_info_label")
        component.action.deleteLater()

    def _sync_info_label_visibility(self) -> None:
        self.info_label.setVisible(
            (self._show_info_label and bool(self.info_label.rows))
            or bool(self._warning_rows)
            or bool(self._data_rows)
        )

    def _sync_info_label_action(self) -> None:
        if not self.toolbar.components.exists("plot_info_label"):
            return  # the widget removed the button with remove_info_label_action()
        self.toolbar.components.get_action("plot_info_label").action.setChecked(
            self._show_info_label
        )

    ################################################################################
    # Toggle UI Elements
    ################################################################################
    @property
    def ui_mode(self) -> UIMode:
        """
        Get the UI mode.
        """
        return self._ui_mode

    @ui_mode.setter
    def ui_mode(self, mode: UIMode):
        """
        Set the UI mode.

        Args:
            mode(UIMode): The UI mode to set.
        """
        if not isinstance(mode, UIMode):
            raise ValueError("ui_mode must be an instance of UIMode")
        self._ui_mode = mode

        # Now, apply the new mode:
        if mode == UIMode.POPUP:
            shown_bundles = self.toolbar.shown_bundles
            if "axis_popup" not in shown_bundles:
                shown_bundles.append("axis_popup")
            self.toolbar.show_bundles(shown_bundles)
            self.side_panel.hide()

        elif mode == UIMode.SIDE:
            shown_bundles = self.toolbar.shown_bundles
            if "axis_popup" in shown_bundles:
                shown_bundles.remove("axis_popup")
            self.toolbar.show_bundles(shown_bundles)
            pb_connection = self.toolbar.bundles["axis_popup"].get_connection("plot_base")
            if pb_connection.axis_settings_dialog is not None:
                pb_connection.axis_settings_dialog.close()
                pb_connection.axis_settings_dialog = None
            self.add_side_menus()
            self.side_panel.show()

    @SafeProperty(bool, doc="Enable popups setting dialogs for the plot widget.")
    def enable_popups(self):
        """
        Enable popups setting dialogs for the plot widget.
        """
        return self.ui_mode == UIMode.POPUP

    @enable_popups.setter
    def enable_popups(self, value: bool):
        """
        Set the popups setting dialogs for the plot widget.

        Args:
            value(bool): The value to set.
        """
        if value:
            self.ui_mode = UIMode.POPUP
        else:
            if self.ui_mode == UIMode.POPUP:
                self.ui_mode = UIMode.NONE

    @SafeProperty(bool, doc="Show Side Panel")
    def enable_side_panel(self) -> bool:
        """
        Show Side Panel
        """
        return self.ui_mode == UIMode.SIDE

    @enable_side_panel.setter
    def enable_side_panel(self, value: bool):
        """
        Show Side Panel

        Args:
            value(bool): The value to set.
        """
        if value:
            self.ui_mode = UIMode.SIDE
        else:
            if self.ui_mode == UIMode.SIDE:
                self.ui_mode = UIMode.NONE

    @SafeProperty(bool, doc="Show Toolbar")
    def enable_toolbar(self) -> bool:
        """
        Show Toolbar.
        """
        return self._toolbar_visible

    @enable_toolbar.setter
    def enable_toolbar(self, value: bool):
        """
        Show Toolbar.

        Args:
            value(bool): The value to set.
        """
        self._toolbar_visible = value
        self.toolbar.setVisible(value)

    @SafeProperty(bool, doc="Enable the FPS monitor.")
    def enable_fps_monitor(self) -> bool:
        """
        Enable the FPS monitor.
        """
        return self._enable_fps_monitor

    @enable_fps_monitor.setter
    def enable_fps_monitor(self, value: bool):
        """
        Enable the FPS monitor.

        Args:
            value(bool): The value to set.
        """
        if value == self._enable_fps_monitor:
            return
        if value:
            self.hook_fps_monitor()
        else:
            self.unhook_fps_monitor()

    ################################################################################
    # ViewBox State Signals
    ################################################################################

    def viewbox_state_changed(self):
        """
        Emit a signal when the state of the viewbox has changed.
        Merges the default pyqtgraphs signal states and also CTRL menu toggles.
        """

        viewbox_state = self.plot_item.vb.getState()
        # Range Limits
        x_min, x_max = viewbox_state["targetRange"][0]
        y_min, y_max = viewbox_state["targetRange"][1]
        self.property_changed.emit("x_min", x_min)
        self.property_changed.emit("x_max", x_max)
        self.property_changed.emit("y_min", y_min)
        self.property_changed.emit("y_max", y_max)

        # Grid Toggles

    ################################################################################
    # Plot Properties
    ################################################################################

    def set(self, **kwargs):
        """
        Set the properties of the plot widget.

        Args:
            **kwargs: Keyword arguments for the properties to be set.

        Possible properties:
            - title: str
            - x_label: str
            - y_label: str
            - x_scale: Literal["linear", "log"]
            - y_scale: Literal["linear", "log"]
            - x_lim: tuple
            - y_lim: tuple
            - legend_label_size: int

        """
        property_map = {
            "title": self.title,
            "x_label": self.x_label,
            "y_label": self.y_label,
            "x_limits": self.x_limits,
            "y_limits": self.y_limits,
            "x_grid": self.x_grid,
            "y_grid": self.y_grid,
            "inner_axes": self.inner_axes,
            "outer_axes": self.outer_axes,
            "lock_aspect_ratio": self.lock_aspect_ratio,
            "auto_range_x": self.auto_range_x,
            "auto_range_y": self.auto_range_y,
            "x_log": self.x_log,
            "y_log": self.y_log,
            "legend_label_size": self.legend_label_size,
        }

        for key, value in kwargs.items():
            if key in property_map:
                setattr(self, key, value)
            else:
                logger.warning(f"Property {key} not found.")

    @SafeProperty(str, auto_emit=True, doc="The title of the axes.")
    def title(self) -> str:
        """
        Set title of the plot.
        """
        return self.plot_item.titleLabel.text

    @title.setter
    def title(self, value: str):
        """
        Set title of the plot.

        Args:
            value(str): The title to set.
        """
        self.plot_item.setTitle(value)

    @SafeProperty(str, auto_emit=True, doc="The text of the x label")
    def x_label(self) -> str:
        """
        The set label for the x-axis.
        """
        return self._user_x_label

    @x_label.setter
    def x_label(self, value: str):
        """
        The set label for the x-axis.

        Args:
            value(str): The label to set.
        """
        self._user_x_label = value
        self._apply_x_label()

    @property
    def x_label_suffix(self) -> str:
        """
        A read-only (or internal) suffix automatically appended to the user label.
        Not settable by the user directly from the UI.
        """
        return self._x_label_suffix

    def set_x_label_suffix(self, suffix: str):
        """
        Public or protected method to update the suffix.
        The user code or subclass (Waveform) can call this
        when x_mode changes, but the AxisSettings won't show it.
        """
        self._x_label_suffix = suffix
        self._apply_x_label()

    @property
    def x_label_units(self) -> str:
        """
        The units of the x-axis.
        """
        return self._x_axis_units

    @x_label_units.setter
    def x_label_units(self, units: str):
        """
        The units of the x-axis.

        Args:
            units(str): The units to set.
        """
        self._x_axis_units = units
        self._apply_x_label()

    @property
    def x_label_combined(self) -> str:
        """
        The final label shown on the axis = user portion + suffix + [units].
        """
        units = f" [{self._x_axis_units}]" if self._x_axis_units else ""
        return self._user_x_label + self._x_label_suffix + units

    def _apply_x_label(self):
        """
        Actually updates the pyqtgraph axis label text to
        the combined label. Called whenever user label or suffix changes.
        """
        final_label = self.x_label_combined
        if self.plot_item.getAxis("bottom").isVisible():
            self.plot_item.setLabel("bottom", text=final_label)

    @SafeProperty(str, auto_emit=True, doc="The text of the y label")
    def y_label(self) -> str:
        """
        The set label for the y-axis.
        """
        return self._user_y_label

    @y_label.setter
    def y_label(self, value: str):
        """
        The set label for the y-axis.
        Args:
            value(str): The label to set.
        """
        self._user_y_label = value
        self._apply_y_label()

    @property
    def y_label_suffix(self) -> str:
        """
        A read-only suffix automatically appended to the y label.
        """
        return self._y_label_suffix

    def set_y_label_suffix(self, suffix: str):
        """
        Public method to update the y label suffix.
        """
        self._y_label_suffix = suffix
        self._apply_y_label()

    @property
    def y_label_units(self) -> str:
        """
        The units of the y-axis.
        """
        return self._y_axis_units

    @y_label_units.setter
    def y_label_units(self, units: str):
        """
        The units of the y-axis.

        Args:
            units(str): The units to set.
        """
        self._y_axis_units = units
        self._apply_y_label()

    @property
    def y_label_combined(self) -> str:
        """
        The final y label shown on the axis = user portion + suffix + [units].
        """
        units = f" [{self._y_axis_units}]" if self._y_axis_units else ""
        return self._user_y_label + self._y_label_suffix + units

    def _apply_y_label(self):
        """
        Actually updates the pyqtgraph y axis label text to
        the combined y label. Called whenever y label or suffix changes.
        """
        final_label = self.y_label_combined
        if self.plot_item.getAxis("bottom").isVisible():
            self.plot_item.setLabel("left", text=final_label)

    def _tuple_to_qpointf(self, tuple: tuple | list):
        """
        Helper function to convert a tuple to a QPointF.

        Args:
            tuple(tuple|list): Tuple or list of two numbers.

        Returns:
            QPointF: The tuple converted to a QPointF.
        """
        if len(tuple) != 2:
            raise ValueError("Limits must be a tuple or list of two numbers.")
        min_val, max_val = tuple
        if not isinstance(min_val, (int, float)) or not isinstance(max_val, (int, float)):
            raise TypeError("Limits must be numbers.")
        if min_val > max_val:
            raise ValueError("Minimum limit cannot be greater than maximum limit.")
        # QPointF, not QPoint: QPoint truncates to int and silently discarded the
        # fractional part of every range set from a tuple (v_range, x/y limits).
        return QPointF(*tuple)

    ################################################################################
    # X limits, has to be SaveProperty("QPointF") because of the tuple conversion for designer,
    # the python properties are used for CLI and API for context dialog settings.

    @SafeProperty("QPointF")
    def x_limits(self) -> QPointF:
        """
        Get the x limits of the plot.
        """
        current_lim = self.plot_item.vb.viewRange()[0]
        return QPointF(current_lim[0], current_lim[1])

    @x_limits.setter
    def x_limits(self, value):
        """
        Set the x limits of the plot.

        Args:
            value(QPointF|tuple|list): The x limits to set.
        """
        if isinstance(value, (tuple, list)):
            value = self._tuple_to_qpointf(value)
        self.plot_item.vb.setXRange(value.x(), value.y(), padding=0)

    @property
    def x_lim(self) -> tuple:
        """
        Get the x limits of the plot.
        """
        return (self.x_limits.x(), self.x_limits.y())

    @x_lim.setter
    def x_lim(self, value):
        """
        Set the x limits of the plot.

        Args:
            value(tuple): The x limits to set.
        """
        self.x_limits = value

    @property
    def x_min(self) -> float:
        """
        Get the minimum x limit of the plot.

        """
        return self.x_limits.x()

    @x_min.setter
    def x_min(self, value: float):
        """
        Set the minimum x limit of the plot.

        Args:
            value(float): The minimum x limit to set.
        """
        self.x_limits = (value, self.x_lim[1])

    @property
    def x_max(self) -> float:
        """
        Get the maximum x limit of the plot.
        """
        return self.x_limits.y()

    @x_max.setter
    def x_max(self, value: float):
        """
        Set the maximum x limit of the plot.

        Args:
            value(float): The maximum x limit to set.
        """
        self.x_limits = (self.x_lim[0], value)

    ################################################################################
    # Y limits, has to be SaveProperty("QPointF") because of the tuple conversion for designer,
    # the python properties are used for CLI and API for context dialog settings.

    @SafeProperty("QPointF")
    def y_limits(self) -> QPointF:
        """
        Get the y limits of the plot.
        """
        current_lim = self.plot_item.vb.viewRange()[1]
        return QPointF(current_lim[0], current_lim[1])

    @y_limits.setter
    def y_limits(self, value):
        """
        Set the y limits of the plot.

        Args:
            value(QPointF|tuple|list): The y limits to set.
        """
        if isinstance(value, (tuple, list)):
            value = self._tuple_to_qpointf(value)
        self.plot_item.vb.setYRange(value.x(), value.y(), padding=0)

    @property
    def y_lim(self) -> tuple:
        """
        Get the y limits of the plot.
        """
        return (self.y_limits.x(), self.y_limits.y())

    @y_lim.setter
    def y_lim(self, value):
        """
        Set the y limits of the plot.

        Args:
            value(tuple): The y limits to set.
        """
        self.y_limits = value

    @property
    def y_min(self) -> float:
        """
        Get the minimum y limit of the plot.
        """
        return self.y_limits.x()

    @y_min.setter
    def y_min(self, value: float):
        """
        Set the minimum y limit of the plot.

        Args:
            value(float): The minimum y limit to set.
        """
        self.y_limits = (value, self.y_lim[1])

    @property
    def y_max(self) -> float:
        """
        Get the maximum y limit of the plot.
        """
        return self.y_limits.y()

    @y_max.setter
    def y_max(self, value: float):
        """
        Set the maximum y limit of the plot.

        Args:
            value(float): The maximum y limit to set.
        """
        self.y_limits = (self.y_lim[0], value)

    @SafeProperty(bool, auto_emit=True, doc="Show grid on the x-axis.")
    def x_grid(self) -> bool:
        """
        Show grid on the x-axis.
        """
        return self.plot_item.ctrl.xGridCheck.isChecked()

    @x_grid.setter
    def x_grid(self, value: bool):
        """
        Show grid on the x-axis.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.showGrid(x=value)

    @SafeProperty(bool, auto_emit=True, doc="Show grid on the y-axis.")
    def y_grid(self) -> bool:
        """
        Show grid on the y-axis.
        """
        return self.plot_item.ctrl.yGridCheck.isChecked()

    @y_grid.setter
    def y_grid(self, value: bool):
        """
        Show grid on the y-axis.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.showGrid(y=value)

    @SafeProperty(bool, auto_emit=True, doc="Set X-axis to log scale if True, linear if False.")
    def x_log(self) -> bool:
        """
        Set X-axis to log scale if True, linear if False.
        """
        return bool(self.plot_item.vb.state.get("logMode", [False, False])[0])

    @x_log.setter
    def x_log(self, value: bool):
        """
        Set X-axis to log scale if True, linear if False.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.setLogMode(x=value)

    @SafeProperty(bool, auto_emit=True, doc="Set Y-axis to log scale if True, linear if False.")
    def y_log(self) -> bool:
        """
        Set Y-axis to log scale if True, linear if False.
        """
        return bool(self.plot_item.vb.state.get("logMode", [False, False])[1])

    @y_log.setter
    def y_log(self, value: bool):
        """
        Set Y-axis to log scale if True, linear if False.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.setLogMode(y=value)

    @SafeProperty(bool, auto_emit=True, doc="Show the outer axes of the plot widget.")
    def outer_axes(self) -> bool:
        """
        Show the outer axes of the plot widget.
        """
        return self._outer_axes_visible

    @outer_axes.setter
    def outer_axes(self, value: bool):
        """
        Show the outer axes of the plot widget.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.showAxis("top", value)
        self.plot_item.showAxis("right", value)

        self._outer_axes_visible = value

    @SafeProperty(bool, auto_emit=True, doc="Show inner axes of the plot widget.")
    def inner_axes(self) -> bool:
        """
        Show inner axes of the plot widget.
        """
        return self._inner_axes_visible

    @inner_axes.setter
    def inner_axes(self, value: bool):
        """
        Show inner axes of the plot widget.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.showAxis("bottom", value)
        self.plot_item.showAxis("left", value)

        self._inner_axes_visible = value
        self._apply_x_label()
        self._apply_y_label()

    @SafeProperty(bool, doc="Invert X axis.")
    def invert_x(self) -> bool:
        """
        Invert X axis.
        """
        return self.plot_item.vb.state.get("xInverted", False)

    @invert_x.setter
    def invert_x(self, value: bool):
        """
        Invert X axis.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.vb.invertX(value)

    @SafeProperty(bool, doc="Invert Y axis.")
    def invert_y(self) -> bool:
        """
        Invert Y axis.
        """
        return self.plot_item.vb.state.get("yInverted", False)

    @invert_y.setter
    def invert_y(self, value: bool):
        """
        Invert Y axis.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.vb.invertY(value)

    @SafeProperty(bool, doc="Lock aspect ratio of the plot widget.")
    def lock_aspect_ratio(self) -> bool:
        """
        Lock aspect ratio of the plot widget.
        """
        return bool(self.plot_item.vb.getState()["aspectLocked"])

    @lock_aspect_ratio.setter
    def lock_aspect_ratio(self, value: bool):
        """
        Lock aspect ratio of the plot widget.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.setAspectLocked(value)

    @SafeProperty(bool, doc="Set auto range for the x-axis.")
    def auto_range_x(self) -> bool:
        """
        Set auto range for the x-axis.
        """
        return bool(self.plot_item.vb.getState()["autoRange"][0])

    @auto_range_x.setter
    def auto_range_x(self, value: bool):
        """
        Set auto range for the x-axis.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.enableAutoRange(x=value)

    @SafeProperty(bool, doc="Set auto range for the y-axis.")
    def auto_range_y(self) -> bool:
        """
        Set auto range for the y-axis.
        """
        return bool(self.plot_item.vb.getState()["autoRange"][1])

    @auto_range_y.setter
    def auto_range_y(self, value: bool):
        """
        Set auto range for the y-axis.

        Args:
            value(bool): The value to set.
        """
        self.plot_item.enableAutoRange(y=value)

    def auto_range(self, value: bool = True):
        """
        On demand apply autorange to the plot item based on the visible curves.

        Args:
            value(bool): If True, apply autorange to the visible curves.
        """
        if not value:
            self.plot_item.enableAutoRange(x=False, y=False)
            return
        self._apply_autorange_only_visible_curves()

    @property
    def visible_items(self):
        crosshair_items = []
        if self.crosshair:
            crosshair_items = [
                self.crosshair.v_line,
                self.crosshair.h_line,
                self.crosshair.coord_label,
            ]
        return [
            item
            for item in self.plot_item.items
            if item.isVisible() and item not in crosshair_items
        ]

    def _apply_autorange_only_visible_curves(self):
        """
        Apply autorange to the plot item based on the provided curves.

        Args:
            curves (list): List of curves to apply autorange to.
        """
        visible_items = self.visible_items

        self.plot_item.autoRange(items=visible_items if visible_items else None)

    @SafeProperty(int, doc="The font size of the legend font.")
    def legend_label_size(self) -> int:
        """
        The font size of the legend font.
        """
        if not self.plot_item.legend:
            return
        scale = self.plot_item.legend.scale() * 9
        return scale

    @legend_label_size.setter
    def legend_label_size(self, value: int):
        """
        The font size of the legend font.

        Args:
            value(int): The font size to set.
        """
        if not self.plot_item.legend:
            return
        scale = (
            value / 9
        )  # 9 is the default font size of the legend, so we always scale it against 9
        self.plot_item.legend.setScale(scale)

    @SafeProperty(float, doc="Data update rate in Hz (clamped to 1-100).")
    def update_rate(self) -> float:
        """
        Rate at which data subscriptions deliver updates to the widget, in Hz.

        Clamped to 1-100 Hz. Each widget class defines its own default via
        ``DEFAULT_UPDATE_RATE`` (25 Hz unless overridden).
        """
        return self._update_rate

    @update_rate.setter
    def update_rate(self, value: float) -> None:
        """
        Set the data update rate and apply it to all active subscriptions.

        Args:
            value(float): Update rate in Hz; clamped to 1-100.
        """
        try:
            rate = float(value)
        except (TypeError, ValueError):
            logger.warning(f"Invalid update_rate {value!r}; keeping {self._update_rate} Hz.")
            return
        rate = min(100.0, max(1.0, rate))
        self._update_rate = rate
        self._apply_update_rate()
        self.property_changed.emit("update_rate", rate)

    def _apply_update_rate(self) -> None:
        """Propagate the current update rate to every active data subscription."""
        for subscription in self.bec_dispatcher.data_subscriptions(self):
            subscription.set_update_rate(self._update_rate)

    ################################################################################
    # FPS Counter
    ################################################################################

    def update_fps_label(self, fps: float) -> None:
        """
        Update the FPS label.

        Args:
            fps(float): The frames per second.
        """
        if self.fps_label:
            self.fps_label.setText(f"FPS: {fps:.2f}")

    def hook_fps_monitor(self):
        """Hook the FPS monitor to the plot."""
        if self.fps_monitor is None:
            self.fps_monitor = FPSCounter(self.plot_item.vb)
            self.fps_label.show()

            self.fps_monitor.sigFpsUpdate.connect(self.update_fps_label)
            self.update_fps_label(0)
        self._enable_fps_monitor = True

    def unhook_fps_monitor(self, delete_label=True):
        """Unhook the FPS monitor from the plot."""
        if self.fps_monitor is not None and delete_label:
            # Remove Monitor
            self.fps_monitor.cleanup()
            self.fps_monitor.deleteLater()
            self.fps_monitor = None
        if self.fps_label is not None:
            # Hide Label
            self.fps_label.hide()
        self._enable_fps_monitor = False

    ################################################################################
    # Crosshair
    ################################################################################

    def hook_crosshair(self) -> None:
        """Hook the crosshair to all plots."""
        if self.crosshair is None:
            self.crosshair = Crosshair(
                self.plot_item, min_precision=self._minimal_crosshair_precision
            )
            self.crosshair.crosshairChanged.connect(self.crosshair_position_changed)
            self.crosshair.crosshairClicked.connect(self.crosshair_position_clicked)
            self.crosshair.coordinatesChanged1D.connect(self.crosshair_coordinates_changed)
            self.crosshair.coordinatesClicked1D.connect(self.crosshair_coordinates_clicked)
            self.crosshair.coordinatesChanged2D.connect(self.crosshair_coordinates_changed)
            self.crosshair.coordinatesClicked2D.connect(self.crosshair_coordinates_clicked)
            self.crosshair.coordinatesPinned1D.connect(self.crosshair_coordinates_pinned)
            self.crosshair.coordinatesPinned2D.connect(self.crosshair_coordinates_pinned)
            self.crosshair.pinCleared.connect(self.crosshair_pin_cleared)
            # Re-adopt a pin that survived a previous toggle-off.
            if self._detached_pin is not None:
                self.crosshair.adopt_pin(self._detached_pin)
                self._detached_pin = None

    def unhook_crosshair(self, preserve_pin: bool = True) -> None:
        """Unhook the crosshair from all plots.

        Args:
            preserve_pin (bool): When True (the default, e.g. the crosshair is toggled
                off from the toolbar), keep any active pin on the plot so it survives
                the toggle and is re-adopted on the next hook. When False (e.g. on
                widget teardown), the pin is discarded as well.
        """
        if self.crosshair is not None:
            if preserve_pin:
                self._detached_pin = self.crosshair.release_pin()
                if self._detached_pin is not None and self._detached_pin.get("point") is not None:
                    self._detached_pin["point"]._on_remove = self._discard_detached_pin
            self.crosshair.crosshairChanged.disconnect(self.crosshair_position_changed)
            self.crosshair.crosshairClicked.disconnect(self.crosshair_position_clicked)
            self.crosshair.coordinatesChanged1D.disconnect(self.crosshair_coordinates_changed)
            self.crosshair.coordinatesClicked1D.disconnect(self.crosshair_coordinates_clicked)
            self.crosshair.coordinatesChanged2D.disconnect(self.crosshair_coordinates_changed)
            self.crosshair.coordinatesClicked2D.disconnect(self.crosshair_coordinates_clicked)
            self.crosshair.coordinatesPinned1D.disconnect(self.crosshair_coordinates_pinned)
            self.crosshair.coordinatesPinned2D.disconnect(self.crosshair_coordinates_pinned)
            self.crosshair.pinCleared.disconnect(self.crosshair_pin_cleared)
            self.crosshair.cleanup()
            self.crosshair.deleteLater()
            self.crosshair = None
        if not preserve_pin:
            self._discard_detached_pin()

    def _discard_detached_pin(self) -> None:
        """Remove a detached (crosshair-less) pin's items from the plot, if any."""
        if self._detached_pin is None:
            return
        had_pin = self._detached_pin.get("pos") is not None
        for key in ("point", "v_line", "h_line", "label"):
            item = self._detached_pin.get(key)
            if item is not None:
                self.plot_item.removeItem(item)
        self._detached_pin = None
        if had_pin:
            self.crosshair_pin_cleared.emit()

    def _update_detached_pin_label(self) -> None:
        """Refresh a detached pin label against the current image data.

        Uses the same pull mechanism as the crosshair labels: the label is rebuilt
        from the pinned coordinate against the currently plotted image.
        """
        if self._detached_pin is None:
            return
        pos = self._detached_pin.get("pos")
        label = self._detached_pin.get("label")
        if pos is None or label is None:
            return

        x, y = pos
        precision = self._current_crosshair_precision()
        x_scaled, y_scaled = self._scale_crosshair_coordinates(x, y)
        text = f"pin ({x_scaled:.{precision}f}, {y_scaled:.{precision}f})"
        for item in self.plot_item.items:
            if not isinstance(item, pg.ImageItem) or item.image is None:
                continue
            if item.image.ndim > 2:
                continue

            if item.image_transform is not None:
                inv_transform, _ = item.image_transform.inverted()
                pt = inv_transform.map(QPointF(x, y))
                px, py = pt.x(), pt.y()
            else:
                px, py = x, y

            ix = int(np.clip(px, 0, item.image.shape[0] - 1))
            iy = int(np.clip(py, 0, item.image.shape[1] - 1))
            text += f"\nIntensity: {item.image[ix, iy]:.{precision}f}"
            break

        label.setText(text)

    def _current_crosshair_precision(self) -> int:
        """Return crosshair precision using the same dynamic rule as Crosshair."""
        view_range = self.plot_item.vb.viewRange()
        x_span = abs(view_range[0][1] - view_range[0][0])
        y_span = abs(view_range[1][1] - view_range[1][0])
        spans = [span for span in (x_span, y_span) if span > 0]
        span = min(spans) if spans else 1.0

        exponent = np.floor(np.log10(span))
        decimals = max(0, int(-exponent) + 1)
        return max(self._minimal_crosshair_precision, decimals)

    def _scale_crosshair_coordinates(self, x: float, y: float) -> tuple[float, float]:
        """Scale coordinates for log axes using Crosshair's display convention."""
        if self.plot_item.axes["bottom"]["item"].logMode:
            x = 10**x
        if self.plot_item.axes["left"]["item"].logMode:
            y = 10**y
        return x, y

    def toggle_crosshair(self, enabled: bool | None = None) -> None:
        """Toggle the crosshair on all plots.

        Args:
            enabled (bool | None): If provided, explicitly enable (``True``) or disable
                (``False``) the crosshair. If ``None``, the current state is flipped.
                When connected to a checkable action's ``toggled`` signal the checked
                state is forwarded here, keeping the crosshair in sync with the action.
        """
        if enabled is None:
            enabled = self.crosshair is None
        if enabled:
            self.hook_crosshair()
        else:
            self.unhook_crosshair()

    @SafeProperty(
        int,
        auto_emit=True,
        doc="Minimum decimal places for crosshair when dynamic precision is enabled.",
    )
    def minimal_crosshair_precision(self) -> int:
        """
        Minimum decimal places for crosshair when dynamic precision is enabled.
        """
        return self._minimal_crosshair_precision

    @minimal_crosshair_precision.setter
    def minimal_crosshair_precision(self, value: int):
        """
        Set the minimum decimal places for crosshair when dynamic precision is enabled.

        Args:
            value(int): The minimum decimal places to set.
        """
        value_int = max(0, int(value))
        self._minimal_crosshair_precision = value_int
        if self.crosshair is not None:
            self.crosshair.min_precision = value_int

    @SafeSlot()
    def reset(self) -> None:
        """Reset the plot widget."""
        if self.crosshair is not None:
            self.crosshair.clear_markers()
            self.crosshair.update_markers()

    def cleanup(self):
        self.toolbar.cleanup()
        self.unhook_crosshair(preserve_pin=False)
        self.unhook_fps_monitor(delete_label=True)
        self.tick_item.cleanup()
        self.arrow_item.cleanup()
        if self.axis_settings_dialog is not None:
            self.axis_settings_dialog.close()
            self.axis_settings_dialog = None
        self.cleanup_pyqtgraph()
        self.round_plot_widget.close()
        super().cleanup()

    def cleanup_pyqtgraph(self, item: pg.PlotItem | None = None):
        """Cleanup pyqtgraph items."""
        if item is None:
            item = self.plot_item
        item.vb.menu.close()
        item.vb.menu.deleteLater()
        item.ctrlMenu.close()
        item.ctrlMenu.deleteLater()


class DemoPlotBase(QMainWindow):  # pragma: no cover:
    def __init__(self):
        super().__init__()
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_widget.layout = QHBoxLayout(self.main_widget)

        self.plot_popup = PlotBase(popups=True)
        self.plot_popup.title = "PlotBase with popups"
        self.plot_side_panels = PlotBase(popups=False)
        self.plot_side_panels.title = "PlotBase with side panels"

        self.plot_popup.plot_item.plot(np.random.rand(100), pen=(255, 0, 0))
        self.plot_side_panels.plot_item.plot(np.random.rand(100), pen=(0, 255, 0))

        self.main_widget.layout.addWidget(self.plot_side_panels)
        self.main_widget.layout.addWidget(self.plot_popup)

        self.resize(1400, 600)


if __name__ == "__main__":  # pragma: no cover:
    import sys

    from qtpy.QtWidgets import QApplication

    from bec_widgets.widgets.containers.main_window.main_window import BECMainWindow

    app = QApplication(sys.argv)
    launch_window = BECMainWindow()
    pb = PlotBase(popups=False)
    launch_window.setCentralWidget(pb)
    launch_window.show()

    sys.exit(app.exec_())


def expand_sample_columns(*columns) -> tuple[list, ...] | None:
    """
    Expand aligned columns whose rows hold several samples into one sample per row.

    An async ``add`` message may carry a chunk of samples, so each aligned row of such a
    source is an array. Plots pairing x/y(/z) point by point need scalars; the rows are
    flattened in lockstep, which pairs samples correctly when every source carries
    equally many samples per row (the sub-signals of one AsyncMultiSignal always do).

    Args:
        *columns: Aligned columns of equal length (``update.aligned()`` values).

    Returns:
        tuple[list, ...] | None: One flat list per column, or None when a row's sources
            carry different numbers of samples (their samples cannot be paired).
    """
    arrays = [np.asarray(column) for column in columns]
    if all(array.ndim == 1 and array.dtype != object for array in arrays):
        return tuple(array.tolist() for array in arrays)
    flat: list[list] = [[] for _ in arrays]
    for row in zip(*arrays):
        sizes = {np.size(value) for value in row}
        if len(sizes) != 1:
            return None
        for out, value in zip(flat, row):
            out.extend(np.ravel(value).tolist())
    return tuple(flat)


def connect_alignment_filter(
    target_widget: PlotBase,
    anchor_combo: DeviceComboBox,
    partner_combos: Iterable[DeviceComboBox],
    anchor_signal_combo: SignalComboBox | None = None,
) -> None:
    """
    Keep partner device pickers to devices that can be aligned with the anchor.

    Used by the scatter and heatmap settings: once x is chosen, y and z offer only
    devices in x's correlation group (their current choice stays selectable).

    Args:
        target_widget: The plot widget providing ``compatible_devices``.
        anchor_combo: The x device combobox.
        partner_combos: The y/z device comboboxes to filter.
        anchor_signal_combo: The x signal combobox; when it names a signal, that
            signal is the anchor instead of the device's main signal.
    """

    def apply(*_) -> None:
        device = anchor_combo.currentText()
        entry = anchor_signal_combo.get_signal_name() if anchor_signal_combo is not None else ""
        anchor = (device, entry or device)
        compatible = target_widget.compatible_devices([anchor]) if device else None
        if compatible is None:
            return
        for combo in partner_combos:
            current = combo.currentText()
            names = compatible + ([current] if current and current not in compatible else [])
            combo.set_available_devices(names)
            if current:
                combo.setCurrentText(current)

    anchor_combo.currentTextChanged.connect(apply)
    if anchor_signal_combo is not None:
        anchor_signal_combo.currentTextChanged.connect(apply)
    apply()
