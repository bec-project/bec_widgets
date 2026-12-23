from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal, Mapping, Sequence

import slugify
from bec_lib import bec_logger
from qtpy.QtCore import QBuffer, QByteArray, QIODevice, Qt, Signal
from qtpy.QtGui import QPixmap
from qtpy.QtWidgets import (
    QApplication,
    QDialog,
    QInputDialog,
    QMessageBox,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

import bec_widgets.widgets.containers.qt_ads as QtAds
from bec_widgets import BECWidget, SafeProperty, SafeSlot
from bec_widgets.cli.designer_plugins import widget_icons
from bec_widgets.utils.bec_plugin_helper import (
    get_plugin_rpc_widget_registry,
    get_plugin_widget_icons,
)
from bec_widgets.utils.colors import apply_theme
from bec_widgets.utils.container_utils import WidgetContainerUtils
from bec_widgets.utils.name_utils import pascal_to_title
from bec_widgets.utils.plugin_utils import get_rpc_widget_registry
from bec_widgets.utils.rpc_decorator import rpc_timeout
from bec_widgets.utils.toolbars.actions import (
    ExpandableMenuAction,
    MaterialIconAction,
    SwitchableToolBarAction,
    WidgetAction,
)
from bec_widgets.utils.toolbars.bundles import ToolbarBundle
from bec_widgets.utils.toolbars.toolbar import ModularToolBar
from bec_widgets.utils.widget_state_manager import WidgetStateManager
from bec_widgets.widgets.containers.dock_area.basic_dock_area import DockAreaWidget
from bec_widgets.widgets.containers.dock_area.profile_loader import DockPlaceholder, ProfileLoadJob
from bec_widgets.widgets.containers.dock_area.profile_trash import (
    KEEP_DAYS,
    restore_trashed_profile,
    trash_profile,
)
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    SETTINGS_KEYS,
    baseline_profile_candidates,
    baseline_saved_at,
    copy_profile_files,
    get_last_profile,
    is_profile_read_only,
    is_quick_select,
    list_profiles,
    list_quick_profiles,
    load_baseline_profile_screenshot,
    load_runtime_profile_screenshot,
    now_iso_utc,
    open_baseline_settings,
    open_runtime_settings,
    profile_origin,
    read_manifest,
    rename_profile_files,
    restore_runtime_from_baseline,
    runtime_profile_candidates,
    set_last_profile,
    set_profile_notes,
    set_quick_select,
    write_manifest,
)
from bec_widgets.widgets.containers.dock_area.settings.dialogs import (
    RestoreProfileDialog,
    SaveProfileDialog,
)
from bec_widgets.widgets.containers.dock_area.settings.workspace_manager import WorkSpaceManager
from bec_widgets.widgets.containers.dock_area.toolbar_components.workspace_actions import (
    WorkspaceConnection,
    workspace_bundle,
)
from bec_widgets.widgets.containers.qt_ads import CDockWidget

logger = bec_logger.logger

_PROFILE_NAMESPACE_UNSET = object()

#: Largest width of the picture stored with a profile, in pixels
PREVIEW_WIDTH = 1280

PROFILE_STATE_KEYS = {key: SETTINGS_KEYS[key] for key in ("geom", "state", "ads_state")}
StartupProfile = Literal["restore", "skip"] | str | None


@lru_cache
def _plugin_toolbar_actions() -> dict[str, tuple[str, str, str]]:
    plugin_registry = get_plugin_rpc_widget_registry()
    internal_registry = get_rpc_widget_registry()
    plugin_icons = get_plugin_widget_icons()

    return {
        widget_name: (
            plugin_icons.get(widget_name, "widgets"),
            pascal_to_title(widget_name),
            widget_name,
        )
        for widget_name in sorted(plugin_registry)
        if widget_name not in internal_registry
    }


class BECDockArea(DockAreaWidget):
    RPC = True
    PLUGIN = False
    USER_ACCESS = [
        "new",
        "widget_map",
        "widget_list",
        "workspace_is_locked",
        "attach_all",
        "delete_all",
        "delete",
        "set_layout_ratios",
        "describe_layout",
        "mode",
        "mode.setter",
        "list_profiles",
        "save_profile",
        "load_profile",
        "restore_baseline_profile",
        "delete_profile",
    ]

    # Define a signal for mode changes
    mode_changed = Signal(str)
    profile_changed = Signal(str)
    # Every dock of a loaded profile holds its widget, with the profile name
    profile_load_finished = Signal(str)

    def __init__(
        self,
        parent=None,
        mode: Literal["plot", "device", "utils", "user", "creator"] = "creator",
        default_add_direction: Literal["left", "right", "top", "bottom"] = "right",
        profile_namespace: str | None = None,
        auto_profile_namespace: bool = True,
        instance_id: str | None = None,
        auto_save_upon_exit: bool = True,
        enable_profile_management: bool = True,
        startup_profile: StartupProfile = "restore",
        progressive_startup: bool = False,
        **kwargs,
    ):
        self._profile_namespace_hint = profile_namespace
        self._profile_namespace_auto = auto_profile_namespace
        self._profile_namespace_resolved: str | None | object = _PROFILE_NAMESPACE_UNSET
        self._instance_id = slugify.slugify(instance_id, separator="_") if instance_id else None
        self._auto_save_upon_exit = auto_save_upon_exit
        self._profile_management_enabled = enable_profile_management
        self._startup_profile = self._normalize_startup_profile(startup_profile)
        self._progressive_startup = progressive_startup
        self._profile_load_job: ProfileLoadJob | None = None
        super().__init__(
            parent, default_add_direction=default_add_direction, title="BEC Dock Area", **kwargs
        )

        # Initialize mode property first (before toolbar setup)
        self._mode = mode

        # Toolbar
        from bec_widgets.widgets.utility.visual.dark_mode_button.dark_mode_button import (
            DarkModeButton,
        )

        self.dark_mode_button = DarkModeButton(parent=self, toolbar=True)
        self.dark_mode_button.setVisible(enable_profile_management)
        self._setup_toolbar()
        self._hook_toolbar()

        # Popups
        self.save_dialog = None
        self.manage_dialog = None

        # Place toolbar above the dock manager provided by the base class
        self._root_layout.insertWidget(0, self.toolbar)

        # Populate and hook the workspace combo
        self._current_profile_name = None
        self._empty_profile_active = False
        self._empty_profile_consumed = False
        self._pending_autosave_skip: tuple[str, str] | None = None
        self._exit_snapshot_written = False
        self._refresh_workspace_list()

        # State manager
        self.state_manager = WidgetStateManager(
            self, serialize_from_root=True, root_id="BECDockArea"
        )

        # Developer mode state
        self._editable = None
        # Initialize default editable state based on current lock
        self._set_editable(True)  # default to editable; will sync toolbar toggle below

        # Apply the requested mode after everything is set up
        self.mode = mode
        self._fetch_initial_profile()

    @staticmethod
    def _normalize_startup_profile(startup_profile: StartupProfile) -> StartupProfile:
        """
        Normalize startup profile values.
        """
        if startup_profile == "":
            return None
        return startup_profile

    def _resolve_restore_startup_profile(self) -> str | None:
        """
        Resolve the profile name when startup profile is set to "restore".
        """
        combo = self.toolbar.components.get_action("workspace_combo").widget
        namespace = self.profile_namespace

        instance_id = self._last_profile_instance_id()
        if instance_id:
            inst_profile = get_last_profile(
                namespace=namespace, instance=instance_id, allow_namespace_fallback=False
            )
            if inst_profile and self._profile_exists(inst_profile, namespace):
                return inst_profile

        last = get_last_profile(namespace=namespace)
        if last and self._profile_exists(last, namespace):
            return last

        combo_text = combo.currentText().strip()
        if combo_text and self._profile_exists(combo_text, namespace):
            return combo_text

        return None

    def _fetch_initial_profile(self):
        startup_profile = self._startup_profile

        if startup_profile == "skip":
            logger.debug("Skipping startup profile initialization.")
            return

        if startup_profile == "restore":
            restored = self._resolve_restore_startup_profile()
            if restored:
                self._load_initial_profile(restored)
                return
            self._start_empty_workspace()
            return

        if startup_profile is None:
            self._start_empty_workspace()
            return

        self._load_initial_profile(startup_profile)

    def _load_initial_profile(self, name: str) -> None:
        """Load the initial profile."""
        self._load_profile(name, progressive=self._progressive_startup)
        if not self._empty_profile_active:
            self._set_workspace_combo_text_silent(name)

    def _start_empty_workspace(self) -> None:
        """
        Initialize the dock area in transient empty-profile mode.
        """
        if (
            getattr(self, "_current_profile_name", None) is None
            and not self._empty_profile_consumed
        ):
            self.delete_all()
            self._enter_empty_profile_state()

    def _customize_dock(self, dock: CDockWidget, widget: QWidget) -> None:
        prefs = getattr(dock, "_dock_preferences", {}) or {}
        if prefs.get("show_settings_action") is None:
            prefs = dict(prefs)
            prefs["show_settings_action"] = True
            dock._dock_preferences = prefs
        super()._customize_dock(dock, widget)

    def _open_dock_settings_dialog(self, dock: CDockWidget, widget: QWidget) -> None:
        if isinstance(widget, DockPlaceholder):
            return  # its widget is not loaded yet, so there is nothing to set
        super()._open_dock_settings_dialog(dock, widget)

    @SafeSlot(popup_error=True)
    def new(
        self,
        widget: QWidget | str,
        *,
        closable: bool = True,
        floatable: bool = True,
        movable: bool = True,
        start_floating: bool = False,
        where: Literal["left", "right", "top", "bottom"] | None = None,
        tab_with: CDockWidget | QWidget | str | None = None,
        relative_to: CDockWidget | QWidget | str | None = None,
        show_title_bar: bool | None = None,
        title_buttons: Mapping[str, bool] | Sequence[str] | str | None = None,
        show_settings_action: bool | None = None,
        promote_central: bool = False,
        object_name: str | None = None,
        **widget_kwargs,
    ) -> QWidget | BECWidget:
        """
        Create a new widget (or reuse an instance) and add it as a dock.

        Args:
            widget(QWidget | str): Instance or registered widget type string.
            closable(bool): Whether the dock is closable.
            floatable(bool): Whether the dock is floatable.
            movable(bool): Whether the dock is movable.
            start_floating(bool): Whether to start the dock floating.
            where(Literal["left", "right", "top", "bottom"] | None): Dock placement hint relative to the dock area (ignored when
                ``relative_to`` is provided without an explicit value).
            tab_with(CDockWidget | QWidget | str | None): Existing dock (or widget/name) to tab the new dock alongside.
            relative_to(CDockWidget | QWidget | str | None): Existing dock (or widget/name) used as the positional anchor.
                When supplied and ``where`` is ``None``, the new dock inherits the
                anchor's current dock area.
            show_title_bar(bool | None): Explicitly show or hide the dock area's title bar.
            title_buttons(Mapping[str, bool] | Sequence[str] | str | None): Mapping or iterable describing which title bar buttons should
                remain visible. Provide a mapping of button names (``"float"``,
                ``"close"``, ``"menu"``, ``"auto_hide"``, ``"minimize"``) to booleans,
                or a sequence of button names to hide.
            show_settings_action(bool | None): Control whether a dock settings/property action should
                be installed. Defaults to ``False`` for the basic dock area; subclasses
                such as `BECDockArea` override the default to ``True``.
            promote_central(bool): When True, promote the created dock to be the dock manager's
                central widget (useful for editor stacks or other root content).
            object_name(str | None): Optional object name to assign to the created widget.
            **widget_kwargs: Additional keyword arguments passed to the widget constructor
                when creating by type name.

        Returns:
            BECWidget: The created or reused widget instance.
        """
        if show_settings_action is None:
            show_settings_action = True
        if isinstance(widget, str) and object_name is None and self._widgets_missing():
            # The widgets still to be loaded do not hold their names yet
            object_name = widget
            if object_name in self.dock_map():
                object_name = WidgetContainerUtils.generate_unique_name(widget, self.dock_map())
        return super().new(
            widget,
            closable=closable,
            floatable=floatable,
            movable=movable,
            start_floating=start_floating,
            where=where,
            tab_with=tab_with,
            relative_to=relative_to,
            show_title_bar=show_title_bar,
            title_buttons=title_buttons,
            show_settings_action=show_settings_action,
            promote_central=promote_central,
            object_name=object_name,
            **widget_kwargs,
        )

    def _apply_dock_lock(self, locked: bool) -> None:
        if locked:
            self.dock_manager.lockDockWidgetFeaturesGlobally()
        else:
            self.dock_manager.lockDockWidgetFeaturesGlobally(QtAds.CDockWidget.NoDockWidgetFeatures)

    ################################################################################
    # Toolbar Setup
    ################################################################################

    def _setup_toolbar(self):
        self.toolbar = ModularToolBar(parent=self, background_color=None)

        plot_actions = {
            "waveform": (widget_icons["Waveform"], "Waveform", "Waveform"),
            "scatter_waveform": (
                widget_icons["ScatterWaveform"],
                "Scatter Waveform",
                "ScatterWaveform",
            ),
            "multi_waveform": (widget_icons["MultiWaveform"], "Multi Waveform", "MultiWaveform"),
            "image": (widget_icons["Image"], "Image", "Image"),
            "motor_map": (widget_icons["MotorMap"], "Motor Map", "MotorMap"),
            "heatmap": (widget_icons["Heatmap"], "Heatmap", "Heatmap"),
        }
        device_actions = {
            "scan_control": (widget_icons["ScanControl"], "Scan Control", "ScanControl"),
            "positioner_box": (widget_icons["PositionerBox"], "Device Box", "PositionerBox"),
            "positioner_box_2D": (
                widget_icons["PositionerBox2D"],
                "Device 2D Box",
                "PositionerBox2D",
            ),
        }
        util_actions = {
            "queue": (widget_icons["BECQueue"], "Scan Queue", "BECQueue"),
            "status": (widget_icons["BECStatusBox"], "BEC Status Box", "BECStatusBox"),
            "progress_bar": (
                widget_icons["RingProgressBar"],
                "Circular ProgressBar",
                "RingProgressBar",
            ),
            "scan_progress_bar": (
                widget_icons["ScanProgressBar"],
                "Scan Progress",
                "ScanProgressBar",
            ),
            "terminal": (widget_icons["BecConsole"], "Terminal", "BecConsole"),
            "bec_shell": (widget_icons["BECShell"], "BEC Shell", "BECShell"),
            "sbb_monitor": (widget_icons["SBBMonitor"], "SBB Monitor", "SBBMonitor"),
            "log_panel": (widget_icons["LogPanel"], "LogPanel", "LogPanel"),
            "beamline_state_manager": (
                widget_icons["BeamlineStateManager"],
                "Beamline State Manager",
                "BeamlineStateManager",
            ),
        }

        # Create expandable menu actions (original behavior)
        def _build_menu(key: str, label: str, mapping: dict[str, tuple[str, str, str]]):
            self.toolbar.components.add_safe(
                key,
                ExpandableMenuAction(
                    label=label,
                    actions={
                        k: MaterialIconAction(
                            icon_name=v[0], tooltip=v[1], filled=True, parent=self
                        )
                        for k, v in mapping.items()
                    },
                ),
            )
            b = ToolbarBundle(key, self.toolbar.components)
            b.add_action(key)
            self.toolbar.add_bundle(b)

        _build_menu("menu_plots", "Add Plot ", plot_actions)
        _build_menu("menu_devices", "Add Device Control ", device_actions)
        _build_menu("menu_utils", "Add Utils ", util_actions)

        plugin_actions = _plugin_toolbar_actions()
        if plugin_actions:
            _build_menu("menu_plugins", "Add Plugins ", plugin_actions)

        # Create flat toolbar bundles for each widget type
        def _build_flat_bundles(category: str, mapping: dict[str, tuple[str, str, str]]):
            bundle = ToolbarBundle(f"flat_{category}", self.toolbar.components)

            for action_id, (icon_name, tooltip, widget_type) in mapping.items():
                # Create individual action for each widget type
                flat_action_id = f"flat_{action_id}"
                self.toolbar.components.add_safe(
                    flat_action_id,
                    MaterialIconAction(
                        icon_name=icon_name,
                        tooltip=tooltip,
                        filled=True,
                        parent=self,
                        label_text=widget_type,
                        text_position="under",
                    ),
                )
                bundle.add_action(flat_action_id)

            self.toolbar.add_bundle(bundle)

        _build_flat_bundles("plots", plot_actions)
        _build_flat_bundles("devices", device_actions)
        _build_flat_bundles("utils", util_actions)

        # Workspace
        spacer_bundle = ToolbarBundle("spacer_bundle", self.toolbar.components)
        spacer = QWidget(parent=self.toolbar.components.toolbar)
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.toolbar.components.add_safe("spacer", WidgetAction(widget=spacer, adjust_size=False))
        spacer_bundle.add_action("spacer")
        self.toolbar.add_bundle(spacer_bundle)

        self.toolbar.add_bundle(
            workspace_bundle(self.toolbar.components, enable_tools=self._profile_management_enabled)
        )
        self.toolbar.connect_bundle(
            "workspace", WorkspaceConnection(components=self.toolbar.components, target_widget=self)
        )

        # Dock actions
        self.toolbar.components.add_safe(
            "attach_all",
            MaterialIconAction(
                icon_name="zoom_in_map", tooltip="Attach all floating docks", parent=self
            ),
        )
        self.toolbar.components.get_action("attach_all").action.setVisible(
            self._profile_management_enabled
        )
        self.toolbar.components.add_safe(
            "screenshot_save",
            MaterialIconAction(icon_name="photo_camera", tooltip="Take Screenshot", parent=self),
        )
        self.toolbar.components.add_safe(
            "screenshot_to_scilog",
            MaterialIconAction(
                icon_name="add_a_photo", tooltip="Send Screenshot to SciLog", parent=self
            ),
        )
        self.toolbar.components.add_safe(
            "screenshot",
            SwitchableToolBarAction(
                actions={
                    "save": self.toolbar.components.get_action_reference("screenshot_save")(),
                    "scilog": self.toolbar.components.get_action_reference(
                        "screenshot_to_scilog"
                    )(),
                },
                initial_action="save",
                tooltip="Screenshot Actions",
                checkable=False,
                parent=self.toolbar,
            ),
        )
        self.toolbar.components.get_action("screenshot_save").action.setVisible(
            self._profile_management_enabled
        )
        self.toolbar.components.get_action("screenshot_to_scilog").action.setVisible(
            self._profile_management_enabled
        )
        dark_mode_action = WidgetAction(
            widget=self.dark_mode_button, adjust_size=False, parent=self
        )
        dark_mode_action.widget.setVisible(self._profile_management_enabled)
        self.toolbar.components.add_safe("dark_mode", dark_mode_action)

        bda = ToolbarBundle("dock_actions", self.toolbar.components)
        bda.add_action("attach_all")
        bda.add_action("screenshot")
        bda.add_action("dark_mode")
        self.toolbar.add_bundle(bda)

        # Store mappings on self for use in _hook_toolbar and _apply_toolbar_layout
        self._ACTION_MAPPINGS = {
            "menu_plots": plot_actions,
            "menu_devices": device_actions,
            "menu_utils": util_actions,
        }
        if plugin_actions:
            self._ACTION_MAPPINGS["menu_plugins"] = plugin_actions

        self._apply_toolbar_layout()

    def _hook_toolbar(self):
        def _connect_menu(menu_key: str):
            menu = self.toolbar.components.get_action(menu_key)
            mapping = self._ACTION_MAPPINGS[menu_key]

            # first two items not needed for this part
            for key, (_, _, widget_type) in mapping.items():
                toolbar_action = menu.actions[key]
                act = toolbar_action.action
                if key == "terminal":
                    act.triggered.connect(
                        lambda _, t=widget_type: self.new(widget=t, closable=True, startup_cmd=None)
                    )
                elif key == "bec_shell":
                    act.triggered.connect(
                        lambda _, t=widget_type: self.new(
                            widget=t, closable=True, show_settings_action=False
                        )
                    )
                elif menu_key == "menu_plugins":
                    act.triggered.connect(
                        lambda _, t=widget_type, a=toolbar_action: self._new_plugin_widget(t, a)
                    )
                else:
                    act.triggered.connect(lambda _, t=widget_type: self.new(widget=t))

        _connect_menu("menu_plots")
        _connect_menu("menu_devices")
        _connect_menu("menu_utils")
        if "menu_plugins" in self._ACTION_MAPPINGS:
            _connect_menu("menu_plugins")

        def _connect_flat_actions(mapping: dict[str, tuple[str, str, str]]):
            for action_id, (_, _, widget_type) in mapping.items():
                flat_action_id = f"flat_{action_id}"
                flat_action = self.toolbar.components.get_action(flat_action_id).action
                flat_action.triggered.connect(lambda _, t=widget_type: self.new(t))

        _connect_flat_actions(self._ACTION_MAPPINGS["menu_plots"])
        _connect_flat_actions(self._ACTION_MAPPINGS["menu_devices"])
        _connect_flat_actions(self._ACTION_MAPPINGS["menu_utils"])

        self.toolbar.components.get_action("attach_all").action.triggered.connect(self.attach_all)
        self.toolbar.components.get_action("screenshot_save").action.triggered.connect(
            self.screenshot
        )
        self.toolbar.components.get_action("screenshot_to_scilog").action.triggered.connect(
            self.screenshot_to_scilog
        )

    def _new_plugin_widget(self, widget_type: str, toolbar_action: MaterialIconAction) -> None:
        # Created as helper method for simple tests
        self.new(widget=widget_type, dock_icon=toolbar_action.get_icon())

    def _set_editable(self, editable: bool) -> None:
        self.workspace_is_locked = not editable
        self._editable = editable

        if self._profile_management_enabled:
            self.toolbar.components.get_action("attach_all").action.setVisible(editable)

    def _on_developer_mode_toggled(self, checked: bool) -> None:
        """Handle developer mode checkbox toggle."""
        self._set_editable(checked)

    ################################################################################
    # Workspace Management
    ################################################################################
    @SafeProperty(bool)
    def workspace_is_locked(self) -> bool:
        """
        Get or set the lock state of the workspace.

        Returns:
            bool: True if the workspace is locked, False otherwise.
        """
        return self._locked

    @workspace_is_locked.setter
    def workspace_is_locked(self, value: bool):
        """
        Set the lock state of the workspace. Docks remain resizable, but are not movable or closable.

        Args:
            value (bool): True to lock the workspace, False to unlock it.
        """
        self._locked = value
        self._apply_dock_lock(value)
        if self._profile_management_enabled:
            self.toolbar.components.get_action("save_workspace").action.setVisible(not value)
        for dock in self.dock_list():
            dock.setting_action.setVisible(not value)

    def _last_profile_instance_id(self) -> str | None:
        """
        Identifier used to scope the last-profile entry for this dock area.

        When unset, profiles are scoped only by namespace.
        """
        return self._instance_id

    def _resolve_profile_namespace(self) -> str | None:
        if self._profile_namespace_resolved is not _PROFILE_NAMESPACE_UNSET:
            return self._profile_namespace_resolved  # type: ignore[return-value]

        candidate = self._profile_namespace_hint
        if self._profile_namespace_auto:
            if not candidate:
                obj_name = self.objectName()
                candidate = obj_name if obj_name else None
            if not candidate:
                title = self.windowTitle()
                candidate = title if title and title.strip() else None
            if not candidate:
                mode_name = getattr(self, "_mode", None) or "creator"
                candidate = f"{mode_name}_workspace"
            if not candidate:
                candidate = self.__class__.__name__

        resolved = slugify.slugify(candidate, separator="_") if candidate else None
        if not resolved:
            resolved = "general"
        self._profile_namespace_resolved = resolved  # type: ignore[assignment]
        return resolved

    @property
    def profile_namespace(self) -> str | None:
        """Namespace used to scope runtime/baseline profile files for this dock area."""
        return self._resolve_profile_namespace()

    def _profile_exists(self, name: str, namespace: str | None) -> bool:
        return any(
            os.path.exists(path) for path in runtime_profile_candidates(name, namespace)
        ) or any(os.path.exists(path) for path in baseline_profile_candidates(name, namespace))

    def _write_snapshot_to_settings(self, settings, save_preview: bool = True) -> None:
        """
        Write the current workspace snapshot to the provided settings object.

        Args:
            settings(QSettings): The settings object to write to.
            save_preview(bool): Whether to save a screenshot preview.
        """
        self.save_to_settings(settings, keys=PROFILE_STATE_KEYS)
        self.state_manager.save_state(settings=settings)
        self._copy_missing_widget_state(settings)
        write_manifest(settings, self.dock_list())
        if save_preview and not self.profile_load_in_progress:
            settings.setValue(SETTINGS_KEYS["screenshot"], self._encode_layout_picture())
            settings.setValue(SETTINGS_KEYS["screenshot_at"], now_iso_utc())

        logger.info(f"Workspace snapshot written to settings: {settings.fileName()}")

    def layout_picture(self) -> QPixmap:
        """
        Take a picture of the docks for the preview of a profile.

        Returns:
            QPixmap: The docks without the toolbar, at most `PREVIEW_WIDTH` pixels wide.
        """
        picture = self.dock_manager.grab()
        if picture.width() > PREVIEW_WIDTH:
            picture = picture.scaledToWidth(
                PREVIEW_WIDTH, Qt.TransformationMode.SmoothTransformation
            )
        return picture

    def _encode_layout_picture(self) -> QByteArray:
        data = QByteArray()
        buffer = QBuffer(data)
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        self.layout_picture().save(buffer, "PNG")
        return data

    def _write_profile_settings(
        self,
        name: str,
        namespace: str | None,
        *,
        write_baseline: bool = True,
        write_runtime: bool = True,
        save_preview: bool = True,
    ) -> None:
        """
        Write profile settings to baseline and/or runtime settings files.

        Args:
            name: The profile name.
            namespace: The profile namespace.
            write_baseline: Whether to write to the baseline settings file.
            write_runtime: Whether to write to the runtime settings file.
            save_preview: Whether to save a screenshot preview.
        """

        saved_at = now_iso_utc()

        def _write_settings(open_settings) -> None:
            settings = open_settings(name, namespace=namespace)
            self._write_snapshot_to_settings(settings, save_preview=save_preview)
            settings.setValue(SETTINGS_KEYS["saved_at"], saved_at)
            if not settings.value(SETTINGS_KEYS["created_at"], ""):
                settings.setValue(SETTINGS_KEYS["created_at"], now_iso_utc())
            if not settings.value(SETTINGS_KEYS["is_quick_select"], None):
                settings.setValue(SETTINGS_KEYS["is_quick_select"], True)

        if write_baseline:
            _write_settings(open_baseline_settings)

        if write_runtime:
            _write_settings(open_runtime_settings)

    def _finalize_profile_change(self, name: str, namespace: str | None) -> None:
        """
        Finalize a profile change by updating state and refreshing the UI.

        Args:
            name: The profile name.
            namespace: The profile namespace.
        """
        self._empty_profile_active = False
        self._empty_profile_consumed = True
        self._current_profile_name = name
        self.profile_changed.emit(name)
        set_last_profile(name, namespace=namespace, instance=self._last_profile_instance_id())
        combo = self.toolbar.components.get_action("workspace_combo").widget
        combo.refresh_profiles(active_profile=name)
        self._update_revert_action()

    def _update_revert_action(self) -> None:
        """Offer to revert only while a profile is loaded."""
        action = self.toolbar.components.get_action("reset_baseline_workspace").action
        action.setEnabled(self._current_profile_name is not None)

    def _set_workspace_combo_text_silent(self, text: str) -> None:
        combo = self.toolbar.components.get_action("workspace_combo").widget
        was_blocked = combo.blockSignals(True)
        try:
            combo.setCurrentText(text)
        finally:
            combo.blockSignals(was_blocked)

    def _enter_empty_profile_state(self) -> None:
        """
        Switch to the unsaved workspace state.

        In this mode there is no active profile name, the toolbar says that the
        workspace is not saved, and no autosave on shutdown is performed.
        """
        self._empty_profile_active = True
        self._current_profile_name = None
        self._pending_autosave_skip = None
        self._refresh_workspace_list()

    @SafeSlot()
    def list_profiles(self) -> list[str]:
        """
        List available workspace profiles in the current namespace.

        Returns:
            list[str]: List of profile names.
        """
        namespace = self.profile_namespace
        return list_profiles(namespace)

    @SafeSlot(str)
    @rpc_timeout(None)
    def save_profile(
        self,
        name: str | None = None,
        *,
        show_dialog: bool = False,
        quick_select: bool | None = None,
    ):
        """
        Save the current workspace profile.

        On first save of a given name:
          - writes a baseline copy to profiles/baseline/<name>.ini with created_at
          - writes a runtime copy to profiles/runtime/<name>.ini with created_at
        On subsequent saves:
          - updates both the baseline and runtime copies so restore uses the latest snapshot.
        Read-only bundled profiles cannot be overwritten.

        Args:
            name (str | None): The name of the profile to save. If None and show_dialog is True,
                prompts the user.
            show_dialog (bool): If True, shows the SaveProfileDialog for user interaction.
                If False (default), saves directly without user interaction (useful for CLI usage).
            quick_select (bool | None): Whether to show the profile in the toolbar list.
                If None (default), uses the existing value or True for new profiles.
                Only used when show_dialog is False; otherwise the dialog provides the value.
        """

        namespace = self.profile_namespace
        current_profile = getattr(self, "_current_profile_name", "") or ""

        def _profile_exists(profile_name: str) -> bool:
            return profile_origin(profile_name, namespace=namespace) != "unknown"

        notes = None
        # Determine final values either from dialog or directly
        if show_dialog:
            dialog = SaveProfileDialog(
                self, namespace=namespace, current=current_profile or None, initial_name=name
            )
            accepted = dialog.exec() == QDialog.DialogCode.Accepted
            dialog.deleteLater()
            if not accepted:
                return

            name = dialog.get_profile_name()
            quickselect = dialog.is_quick_select()
            notes = dialog.get_notes()
            if dialog.replaces_profile():
                trash_profile(name, namespace)
            overwrite_existing = name == current_profile
        else:
            # CLI / programmatic usage - no dialog
            if not name:
                logger.warning("save_profile called without name and show_dialog=False")
                return

            # Determine quick_select value
            if quick_select is None:
                # Use existing value if profile exists, otherwise default to True
                quickselect = (
                    is_quick_select(name, namespace=namespace) if _profile_exists(name) else True
                )
            else:
                quickselect = quick_select

            # For programmatic saves, check if profile is read-only
            origin = profile_origin(name, namespace=namespace)
            if origin in {"module", "plugin"}:
                logger.warning(f"Cannot save to read-only profile '{name}' (origin: {origin})")
                return

            # Overwrite existing settings profile when saving programmatically
            overwrite_existing = origin == "settings"

        origin_before_save = profile_origin(name, namespace=namespace)
        overwrite_baseline = overwrite_existing and origin_before_save == "settings"

        # Write to baseline and/or runtime settings
        should_write_baseline = overwrite_baseline or not any(
            os.path.exists(path) for path in baseline_profile_candidates(name, namespace)
        )
        self._write_profile_settings(
            name, namespace, write_baseline=should_write_baseline, write_runtime=True
        )

        set_quick_select(name, quickselect, namespace=namespace)
        if notes is not None:
            set_profile_notes(name, notes, namespace)

        self._refresh_workspace_list()
        if current_profile and current_profile != name and not overwrite_existing:
            self._pending_autosave_skip = (current_profile, name)
        else:
            self._pending_autosave_skip = None
        self._finalize_profile_change(name, namespace)

    @SafeSlot()
    @SafeSlot(str)
    def save_profile_dialog(self, name: str | None = None):
        """
        Save the current workspace profile with a dialog prompt.

        This is a convenience method for UI usage (toolbar, dialogs) that
        always shows the SaveProfileDialog. For programmatic/CLI usage,
        use save_profile() directly.

        Args:
            name (str | None): Optional initial name to populate in the dialog.
        """
        self.save_profile(name, show_dialog=True)

    @SafeSlot()
    @SafeSlot(str)
    @SafeSlot(str, bool)
    @rpc_timeout(None)
    def load_profile(self, name: str | None = None, restore_baseline: bool = False):
        """
        Load a workspace profile.

        Before switching, persist the current profile to the runtime copy.
        Prefer loading the runtime copy; fall back to the baseline copy. When
        ``restore_baseline`` is True, first overwrite the runtime copy with the
        baseline profile and then load it.

        Args:
            name (str | None): The name of the profile to load. If None, prompts the user.
            restore_baseline (bool): If True, restore the runtime copy from the
                baseline before loading. Defaults to False.
        """
        self._load_profile(name, restore_baseline)

    @SafeSlot(str)
    def load_profile_progressive(self, name: str):
        """
        Load a workspace profile without freezing the GUI.

        The saved layout shows right away and its docks are filled one after the other. Use
        `load_profile` where the widgets have to exist on return.

        Args:
            name (str): The name of the profile to load.
        """
        self._load_profile(name, progressive=True)

    def _load_profile(
        self, name: str | None, restore_baseline: bool = False, *, progressive: bool = False
    ) -> None:
        if name == "":
            return

        if not name:  # Gui fallback if the name is not provided
            name, ok = QInputDialog.getText(
                self, "Load Workspace", "Enter the name of the workspace profile to load:"
            )
            if not ok or not name:
                return

        namespace = self.profile_namespace
        prev_name = getattr(self, "_current_profile_name", None)
        skip_pair = getattr(self, "_pending_autosave_skip", None)
        if prev_name and prev_name != name:
            if skip_pair and skip_pair == (prev_name, name):
                self._pending_autosave_skip = None
            else:
                us_prev = open_runtime_settings(prev_name, namespace=namespace)
                self._write_snapshot_to_settings(us_prev, save_preview=True)

        if restore_baseline:
            restore_runtime_from_baseline(name, namespace=namespace)

        settings = None
        if any(os.path.exists(path) for path in runtime_profile_candidates(name, namespace)):
            settings = open_runtime_settings(name, namespace=namespace)
        elif any(os.path.exists(path) for path in baseline_profile_candidates(name, namespace)):
            settings = open_baseline_settings(name, namespace=namespace)
        if settings is None:
            logger.warning(f"Profile '{name}' not found in namespace '{namespace}'. Creating new.")
            self.delete_all()
            self.save_profile(name, show_dialog=False, quick_select=True)
            return

        self._discard_profile_load()
        self.setUpdatesEnabled(False)
        try:
            self.delete_all()
            job = ProfileLoadJob(self, settings, read_manifest(settings), PROFILE_STATE_KEYS)
            job.build_layout()
            self._set_editable(self._editable)
        finally:
            self.setUpdatesEnabled(True)
        self._profile_load_job = job
        job.finished.connect(lambda: self.profile_load_finished.emit(name))
        if progressive:
            job.start()
        else:
            job.run_to_completion()

        self._finalize_profile_change(name, namespace)

    @property
    def profile_load_in_progress(self) -> bool:
        """Whether docks of the current profile are still being filled."""
        return self._profile_load_job is not None and self._profile_load_job.is_running

    def _discard_profile_load(self) -> None:
        """Stop filling docks, before they are removed."""
        if self._profile_load_job is not None:
            self._profile_load_job.cancel()
            self._profile_load_job.deleteLater()
            self._profile_load_job = None

    def _widgets_missing(self) -> set[str]:
        """Names of the docks whose widget is not loaded yet or could not be loaded."""
        return self._profile_load_job.pending_names() if self._profile_load_job else set()

    def _copy_missing_widget_state(self, settings) -> None:
        """Keep the saved state of widgets that are not loaded when the workspace is saved."""
        missing = self._widgets_missing()
        if not missing:
            return
        source = self._profile_load_job.settings
        if source.fileName() == settings.fileName():
            return
        for key in source.allKeys():
            if missing.intersection(key.split("/", 1)[0].split(".")):
                settings.setValue(key, source.value(key))

    @SafeSlot()
    @SafeSlot(str)
    @SafeSlot(str, bool)
    @rpc_timeout(None)
    def restore_baseline_profile(self, name: str | None = None, show_dialog: bool = False):
        """
        Overwrite the runtime copy of *name* with the baseline.
        If *name* is None, target the currently active profile.

        Args:
            name (str | None): The name of the profile to restore. If None, uses the current profile.
            show_dialog (bool): If True, ask for confirmation before restoring.
        """
        target = name or getattr(self, "_current_profile_name", None)
        if not target:
            return

        if show_dialog and not self.confirm_revert(target):
            return

        restore_runtime_from_baseline(target, namespace=self.profile_namespace)
        self._load_profile(target, progressive=show_dialog)

    def confirm_revert(self, name: str) -> bool:
        """
        Ask whether to go back to the saved layout of a profile.

        Args:
            name (str): The name of the profile.

        Returns:
            bool: True if the user agrees.
        """
        namespace = self.profile_namespace
        return RestoreProfileDialog.confirm(
            self,
            name,
            self.profile_picture(name),
            load_baseline_profile_screenshot(name, namespace=namespace),
            saved_at=baseline_saved_at(name, namespace),
            read_only=is_profile_read_only(name, namespace),
        )

    def revert_profile(self, name: str) -> None:
        """
        Go back to the saved layout of a profile, without switching to it.

        Args:
            name (str): The name of the profile.
        """
        restore_runtime_from_baseline(name, namespace=self.profile_namespace)
        if name == self._current_profile_name:
            self._load_profile(name, progressive=True)

    def profile_picture(self, name: str) -> QPixmap | None:
        """
        Get a picture of a profile as it was last used.

        Args:
            name (str): The name of the profile.

        Returns:
            QPixmap | None: A new picture of the loaded profile, or the stored one of another.
        """
        if (
            name == self._current_profile_name
            and self.isVisible()
            and not self.profile_load_in_progress
        ):
            return self.layout_picture()
        return load_runtime_profile_screenshot(name, namespace=self.profile_namespace)

    @SafeSlot()
    def delete_profile(self, name: str | None = None, show_dialog: bool = False) -> bool:
        """
        Delete a workspace profile.

        It can be put back from "Recently deleted" in the profile window for 30 days. Deleting the
        loaded profile keeps its docks on screen as an unsaved workspace.

        Args:
            name: The name of the profile to delete. If None, uses the currently
                selected profile from the toolbar combo box (for UI usage).
            show_dialog: If True, show confirmation dialog before deletion.
                Defaults to False for CLI/programmatic usage.

        Returns:
            bool: True if the profile was deleted, False otherwise.

        Raises:
            ValueError: If the profile is read-only or doesn't exist (when show_dialog=False).

        """
        # Resolve profile name
        if name is None:
            combo = self.toolbar.components.get_action("workspace_combo").widget
            name = combo.currentText()
        if not name:
            if show_dialog:
                return False
            raise ValueError("No profile name provided.")

        namespace = self.profile_namespace

        # Check if profile is read-only
        if is_profile_read_only(name, namespace=namespace):
            if show_dialog:
                QMessageBox.information(
                    self, "Delete Profile", f"Profile '{name}' is read-only and cannot be deleted."
                )
                return False
            raise ValueError(f"Profile '{name}' is read-only and cannot be deleted.")

        # Confirm deletion if dialog is enabled
        if show_dialog:
            reply = QMessageBox.question(
                self,
                "Delete Profile",
                f"Delete the profile '{name}'?\n\n"
                f"You can put it back from Recently deleted for {KEEP_DAYS} days.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return False

        # Perform deletion
        try:
            removed = trash_profile(name, namespace)
        except OSError as exc:
            if show_dialog:
                QMessageBox.warning(
                    self, "Delete Profile", f"Failed to delete profile '{name}': {exc}"
                )
                return False
            raise ValueError(f"Failed to delete profile '{name}': {exc}") from exc

        if not removed:
            if show_dialog:
                QMessageBox.information(
                    self, "Delete Profile", "No writable profile files were found to delete."
                )
                return False
            raise ValueError(f"No writable profile files found for '{name}'.")

        if self._current_profile_name == name:
            self._enter_empty_profile_state()
        else:
            self._refresh_workspace_list()
        return True

    def restore_deleted_profile(self, token: str, activate: bool = False) -> str:
        """
        Put a deleted profile back.

        Args:
            token (str): The ``token`` of the `TrashedProfile`.
            activate (bool): If True, the unsaved workspace on screen becomes this profile again.

        Returns:
            str: The name of the profile, which differs if there is one with the old name again.
        """
        namespace = self.profile_namespace
        name = restore_trashed_profile(token, namespace)
        if activate and self._empty_profile_active:
            self._finalize_profile_change(name, namespace)
        else:
            self._refresh_workspace_list()
        return name

    def rename_profile(self, name: str, new_name: str, replace: bool = False) -> None:
        """
        Give a workspace profile another name.

        Args:
            name (str): The name of the profile.
            new_name (str): The new name.
            replace (bool): If True, a profile that has the new name already is deleted first.

        Raises:
            ValueError: If the profile is read-only or does not exist, or if the name is taken.
        """
        namespace = self.profile_namespace
        if replace:
            self._delete_replaced_profile(new_name)
        rename_profile_files(name, new_name, namespace)
        if name == self._current_profile_name:
            self._finalize_profile_change(new_name, namespace)
        else:
            self._refresh_workspace_list()

    def duplicate_profile(self, name: str, new_name: str, replace: bool = False) -> None:
        """
        Copy a workspace profile as it is now. The loaded profile stays loaded.

        Args:
            name (str): The name of the profile.
            new_name (str): The name of the copy.
            replace (bool): If True, a profile that has the new name already is deleted first.

        Raises:
            ValueError: If the profile does not exist, or if the name is taken.
        """
        namespace = self.profile_namespace
        if name == self._current_profile_name:
            self._write_snapshot_to_settings(open_runtime_settings(name, namespace=namespace))
        if replace:
            self._delete_replaced_profile(new_name)
        copy_profile_files(name, new_name, namespace)
        self._refresh_workspace_list()

    def _delete_replaced_profile(self, name: str) -> None:
        trash_profile(name, self.profile_namespace)
        if name == self._current_profile_name:
            self._enter_empty_profile_state()

    def _refresh_workspace_list(self):
        """
        Populate the workspace combo box with all saved profile names (without .ini).
        """
        combo = self.toolbar.components.get_action("workspace_combo").widget
        active_profile = getattr(self, "_current_profile_name", None)
        empty_profile_active = bool(getattr(self, "_empty_profile_active", False))
        namespace = self.profile_namespace
        self._update_revert_action()
        if hasattr(combo, "set_quick_profile_provider"):
            combo.set_quick_profile_provider(lambda ns=namespace: list_quick_profiles(namespace=ns))
        if hasattr(combo, "refresh_profiles"):
            if empty_profile_active:
                combo.refresh_profiles(active_profile, show_empty_profile=True)
            else:
                combo.refresh_profiles(active_profile)
        else:
            # Fallback for regular QComboBox
            combo.blockSignals(True)
            combo.clear()
            quick_profiles = list_quick_profiles(namespace=namespace)
            items = [""] if empty_profile_active else []
            items.extend(quick_profiles)
            if active_profile and active_profile not in items:
                items.insert(0, active_profile)
            combo.addItems(items)
            if empty_profile_active:
                idx = combo.findText("")
                if idx >= 0:
                    combo.setCurrentIndex(idx)
            elif active_profile:
                idx = combo.findText(active_profile)
                if idx >= 0:
                    combo.setCurrentIndex(idx)
            if empty_profile_active:
                combo.setToolTip("This workspace is not saved as a profile")
            elif active_profile and active_profile not in quick_profiles:
                combo.setToolTip("The loaded profile is not in the toolbar list")
            else:
                combo.setToolTip("")
            combo.blockSignals(False)

    ################################################################################
    # Dialog Popups
    ################################################################################

    @SafeSlot()
    def show_workspace_manager(self):
        """
        Show the window with all profiles.
        """
        manage_action = self.toolbar.components.get_action("manage_workspaces").action
        if self.manage_dialog is None or not self.manage_dialog.isVisible():
            self.manage_widget = WorkSpaceManager(target_widget=self)
            self.manage_dialog = QDialog(self)
            self.manage_dialog.setWindowTitle("Profiles")
            layout = QVBoxLayout(self.manage_dialog)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(self.manage_widget)
            self.manage_dialog.finished.connect(self._manage_dialog_closed)
            self.manage_dialog.resize(960, 600)
            self.manage_dialog.show()
            manage_action.setChecked(True)
        else:
            # If already open, bring it to the front
            self.manage_dialog.raise_()
            self.manage_dialog.activateWindow()
            manage_action.setChecked(True)  # keep it toggle

    def _manage_dialog_closed(self):
        self.manage_widget.close()
        self.manage_widget.deleteLater()
        if self.manage_dialog is not None:
            self.manage_dialog.deleteLater()
            self.manage_dialog = None
        self.toolbar.components.get_action("manage_workspaces").action.setChecked(False)

    ################################################################################
    # Mode Switching
    ################################################################################

    @SafeProperty(str)
    def mode(self) -> str:
        return self._mode

    @mode.setter
    def mode(self, new_mode: str):
        allowed_modes = ["plot", "device", "utils", "user", "creator"]
        if new_mode not in allowed_modes:
            raise ValueError(f"Invalid mode: {new_mode}")
        self._mode = new_mode
        self.mode_changed.emit(new_mode)
        self._apply_toolbar_layout()

    def _apply_toolbar_layout(self) -> None:
        mode_key = getattr(self, "_mode", "creator")
        if mode_key == "user":
            bundles = ["spacer_bundle", "workspace", "dock_actions"]
        elif mode_key == "creator":
            bundles = ["menu_plots", "menu_devices", "menu_utils"]
            if "menu_plugins" in getattr(self, "_ACTION_MAPPINGS", {}):
                bundles.append("menu_plugins")
            bundles += ["spacer_bundle", "workspace", "dock_actions"]
        elif mode_key == "plot":
            bundles = ["flat_plots", "spacer_bundle", "workspace", "dock_actions"]
        elif mode_key == "device":
            bundles = ["flat_devices", "spacer_bundle", "workspace", "dock_actions"]
        elif mode_key == "utils":
            bundles = ["flat_utils", "spacer_bundle", "workspace", "dock_actions"]
        else:
            bundles = ["spacer_bundle", "workspace", "dock_actions"]

        if not self._profile_management_enabled:
            flat_only = [b for b in bundles if b.startswith("flat_")]
            if not flat_only:
                flat_only = ["flat_plots", "flat_devices", "flat_utils"]
            bundles = flat_only

        self.toolbar.show_bundles(bundles)

    def prepare_for_shutdown(self) -> None:
        """
        Persist the current workspace snapshot while the UI is still fully visible.
        Called by the main window before initiating widget teardown to avoid capturing
        close-triggered visibility changes.
        """
        if (
            not self._auto_save_upon_exit
            or getattr(self, "_exit_snapshot_written", False)
            or getattr(self, "_destroyed", False)
        ):
            logger.info("ADS prepare_for_shutdown: skipping (already handled or destroyed)")
            return

        if getattr(self, "_empty_profile_active", False):
            logger.info("ADS prepare_for_shutdown: skipping autosave for unsaved empty workspace")
            self._exit_snapshot_written = True
            return

        name = getattr(self, "_current_profile_name", None)
        if not name:
            logger.info("ADS prepare_for_shutdown: skipping autosave (no active profile)")
            self._exit_snapshot_written = True
            return

        namespace = self.profile_namespace
        settings = open_runtime_settings(name, namespace=namespace)
        self._write_snapshot_to_settings(settings)
        set_last_profile(name, namespace=namespace, instance=self._last_profile_instance_id())
        self._exit_snapshot_written = True

    def register_tour_steps(self, guided_tour, main_app):
        """Register Dock Area components with the guided tour.

        Args:
            guided_tour: The GuidedTour instance to register with.
            main_app: The main application instance (for accessing set_current).

        Returns:
            ViewTourSteps | None: Model containing view title and step IDs.
        """

        step_ids = []

        # Register Dock Area toolbar
        def get_dock_toolbar():
            main_app.set_current("dock_area")
            return (self.toolbar, None)

        step_id = guided_tour.register_widget(
            widget=get_dock_toolbar,
            title="Dock Area Toolbar",
            text="Use this toolbar to add widgets, manage workspaces, save and load profiles, and control the layout of your workspace.",
        )
        step_ids.append(step_id)

        from bec_widgets.applications.views.view import ViewTourSteps

        return ViewTourSteps(view_title="Dock Area Workspace", step_ids=step_ids)

    def cleanup(self):
        """
        Cleanup the dock area.
        """
        self.prepare_for_shutdown()
        self._discard_profile_load()
        if self.manage_dialog is not None:
            self.manage_dialog.reject()
            self.manage_dialog = None
        self.delete_all()
        self.dark_mode_button.close()
        self.dark_mode_button.deleteLater()
        self.toolbar.cleanup()
        super().cleanup()


if __name__ == "__main__":  # pragma: no cover
    import sys

    from bec_widgets.utils.bec_dispatcher import BECDispatcher
    from bec_widgets.widgets.containers.main_window.main_window import BECMainWindowNoRPC

    app = QApplication(sys.argv)
    apply_theme("dark")
    dispatcher = BECDispatcher(gui_id="ads")
    window = BECMainWindowNoRPC()

    ads = BECDockArea(mode="creator", enable_profile_management=True, root_widget=True)

    window.setCentralWidget(ads)
    window.show()
    window.resize(800, 1000)

    sys.exit(app.exec())
