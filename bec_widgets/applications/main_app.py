from bec_widgets.applications.startup_profiler import startup_profiler  # isort: skip

from bec_lib.endpoints import MessageEndpoints
from bec_lib.logger import bec_logger
from bec_qthemes import css, theme_colors, theme_icon
from qtpy.QtCore import Qt, QTimer
from qtpy.QtGui import QAction  # type: ignore
from qtpy.QtWidgets import QApplication, QHBoxLayout, QMenu, QSplitter, QStackedWidget, QWidget

from bec_widgets.applications.navigation_centre.reveal_animator import ANIMATION_DURATION
from bec_widgets.applications.navigation_centre.side_bar import SideBar
from bec_widgets.applications.navigation_centre.side_bar_components import NavigationItem
from bec_widgets.applications.tool_panel.tool_panel import (
    PanelButton,
    PanelTool,
    ToolPanel,
    theme_color,
)
from bec_widgets.applications.views.admin_view.admin_view import AdminView
from bec_widgets.applications.views.developer_view.developer_view import DeveloperView
from bec_widgets.applications.views.device_manager_view.device_manager_view import DeviceManagerView
from bec_widgets.applications.views.dock_area_view.dock_area_view import DockAreaView
from bec_widgets.applications.views.view import ViewBase, WaveformViewInline, WaveformViewPopup
from bec_widgets.utils.button_focus import disable_button_keyboard_focus
from bec_widgets.utils.colors import apply_theme
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.utils.guided_tour import GuidedTour
from bec_widgets.utils.launcher_ready import notify_launcher_ready
from bec_widgets.utils.name_utils import sanitize_namespace
from bec_widgets.utils.screen_utils import (
    apply_centered_size,
    available_screen_geometry,
    main_app_size_for_screen,
)
from bec_widgets.widgets.containers.dock_area.profile_utils import is_experimental_features_enabled
from bec_widgets.widgets.containers.main_window.addons.beamline_states_status_item import (
    BeamlineStatesStatusItem,
)
from bec_widgets.widgets.containers.main_window.addons.notification_center.notification_list import (
    NotificationList,
)
from bec_widgets.widgets.containers.main_window.addons.notification_status_item import (
    NotificationStatusItem,
)
from bec_widgets.widgets.containers.main_window.main_window import BECMainWindow
from bec_widgets.widgets.services.beamline_states.beamline_state_manager import BeamlineStateManager
from bec_widgets.widgets.services.bec_queue.bec_queue import BECQueue
from bec_widgets.widgets.services.bec_status_box.bec_status_box import BECStatusBox

startup_profiler.mark("module imports")


class BECMainApp(BECMainWindow):
    RPC = False
    PLUGIN = False
    MIN_VIEW_WIDTH = 610

    def __init__(
        self,
        parent=None,
        *args,
        anim_duration: int = ANIMATION_DURATION,
        show_examples: bool = False,
        **kwargs,
    ):
        super().__init__(parent=parent, *args, **kwargs)
        startup_profiler.mark("BEC connection + base window")
        self._show_examples = bool(show_examples)
        self._launcher_ready_notified = False

        # --- Compose central UI (sidebar + stack + tool panel)
        self.sidebar = SideBar(parent=self, anim_duration=anim_duration)
        self.stack = QStackedWidget(self)

        container = QWidget(self)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.tool_panel = ToolPanel(
            self._panel_tools(), pinned=["queue"], parent=self, client=self.client
        )
        self.splitter = QSplitter(Qt.Orientation.Horizontal, container)
        self.splitter.setObjectName("main_splitter")
        self.splitter.setHandleWidth(1)
        self.splitter.addWidget(self.stack)
        self.splitter.addWidget(self.tool_panel)
        self.splitter.setChildrenCollapsible(False)
        # the widest view decides the minimum of a stack, also while another one is shown: without an
        # own minimum the panel could hardly be widened
        self.stack.setMinimumWidth(self.MIN_VIEW_WIDTH)
        # the views take every change of the window size
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)
        self.splitter.splitterMoved.connect(self._on_panel_resized)
        layout.addWidget(self.sidebar, 0)
        layout.addWidget(self.splitter, 1)
        self.setCentralWidget(container)
        self._connect_tool_panel()

        # Mapping for view switching
        self._view_index: dict[str, int] = {}
        self._current_view_id: str | None = None
        self.sidebar.view_selected.connect(self._on_view_selected)

        self._add_views()
        startup_profiler.mark("views added")

        # Initialize guided tour
        self.guided_tour = GuidedTour(self)
        self._setup_guided_tour()
        startup_profiler.mark("guided tour")

        self.bec_dispatcher.connect_slot(self._on_client_restart, MessageEndpoints.client_restart())

    @SafeSlot(dict, dict)
    def _on_client_restart(self, msg: dict, _meta: dict) -> None:
        """Close the application when the server requests clients to restart."""
        reason = msg.get("reason")
        detail = f": {reason}" if reason else ""
        bec_logger.logger.info(f"Client restart requested by server{detail}. Exiting...")
        # Include hidden windows and continue if a launcher rejects its close event.
        for widget in self.app.topLevelWidgets():
            widget.close()
        self.app.quit()

    def showEvent(self, event):
        super().showEvent(event)
        if self._launcher_ready_notified:
            return
        self._launcher_ready_notified = True
        self._apply_panel_width()
        QTimer.singleShot(0, lambda: notify_launcher_ready("bec-app", self))

    ################################################################################
    # Tool panel
    ################################################################################

    def _add_notification_indicator(self):
        """The beamline states, the notifications and the button of the tool panel."""
        self._states_status_item = BeamlineStatesStatusItem(
            self, rpc_exposed=False, rpc_passthrough_children=False
        )
        self.add_status_item(self._states_status_item)
        self._notification_status_item = NotificationStatusItem(
            self.notification_centre, self, rpc_exposed=False, rpc_passthrough_children=False
        )
        self.add_status_item(self._notification_status_item)
        self._panel_button = PanelButton("right_panel_open", "Show the tool panel", parent=self)
        self._panel_button.setFixedSize(26, 22)  # as high as the pills
        self.status_bar.addPermanentWidget(self._panel_button)

    def _panel_tools(self) -> list[PanelTool]:
        """The tools of the panel; each one belongs to a pill of the status bar."""
        internal = {"rpc_exposed": False, "rpc_passthrough_children": False}

        def create_queue(parent: QWidget) -> QWidget:
            queue = BECQueue(parent, client=self.client, **internal)
            queue.title_label.hide()  # the panel has the title already
            return queue

        def create_notifications(parent: QWidget) -> QWidget:
            return NotificationList(
                self.notification_centre, parent, client=self.client, **internal
            )

        return [
            PanelTool(
                name="queue",
                title="Scan queue",
                short="Queue",
                icon=BECQueue.ICON_NAME,
                item=self._scan_status_item,
                create_content=create_queue,
            ),
            PanelTool(
                name="status",
                title="BEC status",
                short="Status",
                icon="dns",
                item=self._server_status_item,
                create_content=lambda parent: BECStatusBox(parent, client=self.client, **internal),
            ),
            PanelTool(
                name="states",
                title="Beamline states",
                short="States",
                icon="verified_user",
                item=self._states_status_item,
                create_content=lambda parent: BeamlineStateManager(
                    parent, client=self.client, **internal
                ),
            ),
            PanelTool(
                name="notifications",
                title="Notifications",
                short="Notifications",
                icon="notifications",
                item=self._notification_status_item,
                create_content=create_notifications,
            ),
        ]

    def _connect_tool_panel(self) -> None:
        panel = self.tool_panel
        self._panel_action = QAction("Tool Panel", self, checkable=True)
        self._panel_action.setShortcut("Ctrl+Shift+D")
        self._panel_action.toggled.connect(panel.set_open)
        view_menu = self._find_menu("View")
        if view_menu is not None:
            view_menu.insertAction(view_menu.actions()[0], self._panel_action)
            view_menu.insertSeparator(view_menu.actions()[1])
        self._panel_button.clicked.connect(self._panel_action.toggle)
        panel.open_changed.connect(self._on_panel_open_changed)
        panel.layout_changed.connect(self._on_panel_layout_changed)
        panel.dock_requested.connect(self.open_in_dock_area)
        # after the pill has counted the new notification
        self.notification_centre.counts_updated.connect(self._hide_popups_shown_in_panel)
        self._on_panel_open_changed(panel.state.is_open)
        self._on_panel_layout_changed()
        self.apply_theme("")

    @SafeSlot(bool)
    def _on_panel_open_changed(self, is_open: bool) -> None:
        self._panel_action.setChecked(is_open)
        self._panel_button.set_icon_name(
            "right_panel_close" if is_open else "right_panel_open",
            f"{'Hide' if is_open else 'Show'} the tool panel (Ctrl+Shift+D)",
        )
        if is_open:
            self._apply_panel_width()

    def _apply_panel_width(self) -> None:
        width = self.tool_panel.state.width
        self.splitter.setSizes([max(1, self.splitter.width() - width - 1), width])

    @SafeSlot(int, int)
    def _on_panel_resized(self, _pos: int, _index: int) -> None:
        self.tool_panel.set_width(self.tool_panel.width())

    @SafeSlot()
    def _on_panel_layout_changed(self, *_args) -> None:
        watching = self.tool_panel.state.on_screen("notifications")
        self._notification_status_item.set_watching(watching)
        self._hide_popups_shown_in_panel()
        self._position_notification_centre()

    @SafeSlot()
    def _hide_popups_shown_in_panel(self, *_args) -> None:
        """No popup for a notification that the panel shows already."""
        if self._notification_status_item.watching and not self.notification_centre.isHidden():
            self.notification_centre.hide_all()

    def _position_notification_centre(self):
        """Keep the popups at the top right of the view, next to the tool panel."""
        super()._position_notification_centre()
        panel = getattr(self, "tool_panel", None)
        if panel is not None and panel.state.is_open:
            centre = self.notification_centre
            centre.move(max(0, centre.x() - panel.width()), centre.y())

    def apply_theme(self, theme: str):
        """Restyle the line between the views and the tool panel, and the panel button."""
        super().apply_theme(theme)
        colors = theme_colors()
        line = theme_color("FRAME_EDGE", colors["border"].name())
        self.splitter.setStyleSheet(
            f"QSplitter#main_splitter::handle {{ background: {css(line)}; }}"
            "QSplitter#main_splitter::handle:hover, QSplitter#main_splitter::handle:pressed"
            f" {{ background: {css(colors['primary'])}; }}"
        )
        self._panel_button.refresh_style()

    def _find_menu(self, title: str) -> QMenu | None:
        """A menu of the menu bar by its title."""
        menus = self.menuBar().findChildren(
            QMenu, options=Qt.FindChildOption.FindDirectChildrenOnly
        )
        return next((menu for menu in menus if menu.title() == title), None)

    ################################################################################
    # Views
    ################################################################################

    def _add_views(self):
        self.add_section("BEC Applications", "bec_apps")
        self.dock_area = DockAreaView(self)
        startup_profiler.mark("DockAreaView")
        self.device_manager = DeviceManagerView(self)
        self.developer_view = None
        startup_profiler.mark("DeviceManagerView")
        self.admin_view = AdminView(self)
        startup_profiler.mark("AdminView")

        self.add_view(icon="widgets", title="Dock Area", widget=self.dock_area, mini_text="Docks")
        self.add_view(
            icon="display_settings",
            title="Device Manager",
            widget=self.device_manager,
            mini_text="DM",
        )
        if is_experimental_features_enabled():
            self.developer_view = DeveloperView(self)
            self.add_view(
                icon="code_blocks",
                title="IDE",
                widget=self.developer_view,
                mini_text="IDE",
                exclusive=True,
            )
        self.add_view(
            icon="admin_panel_settings",
            title="Admin View",
            widget=self.admin_view,
            mini_text="Admin",
            from_top=False,
        )

        if self._show_examples:
            self.add_section("Examples", "examples")
            waveform_view_popup = WaveformViewPopup(
                parent=self, view_id="waveform_view_popup", title="Waveform Plot"
            )
            waveform_view_stack = WaveformViewInline(
                parent=self, view_id="waveform_view_stack", title="Waveform Plot"
            )

            self.add_view(
                icon="show_chart",
                title="Waveform With Popup",
                widget=waveform_view_popup,
                mini_text="Popup",
            )
            self.add_view(
                icon="show_chart",
                title="Waveform InLine Stack",
                widget=waveform_view_stack,
                mini_text="Stack",
            )

        self.set_current(self.dock_area.view_id)
        self.sidebar.add_dark_mode_item()

        # Add guided tour to Help menu
        self._add_guided_tour_to_menu()

    def status_dock_area(self):
        """The status pills open their widgets in the dock area view."""
        view = getattr(self, "dock_area", None)  # None while the main window builds its status bar
        return view.dock_area if view is not None else None

    def show_dock_area(self) -> None:
        """Switch to the dock area view."""
        self.set_current(self.dock_area.view_id)

    # --- Public API ------------------------------------------------------
    def add_section(self, title: str, id: str, position: int | None = None):
        return self.sidebar.add_section(title, id, position)

    def add_separator(self):
        return self.sidebar.add_separator()

    def add_dark_mode_item(self, id: str = "dark_mode", position: int | None = None):
        return self.sidebar.add_dark_mode_item(id=id, position=position)

    def add_view(
        self,
        *,
        icon: str,
        title: str,
        view_id: str | None = None,
        widget: QWidget,
        mini_text: str | None = None,
        position: int | None = None,
        from_top: bool = True,
        toggleable: bool = True,
        exclusive: bool = True,
    ) -> NavigationItem:
        """
        Register a view in the stack and create a matching nav item in the sidebar.

        Args:
            icon(str): Icon name for the nav item.
            title(str): Title for the nav item.
            view_id(str, optional): Unique ID for the view/item. If omitted, uses mini_text;
                if mini_text is also omitted, uses title.
            widget(QWidget): The widget to add to the stack.
            mini_text(str, optional): Short text for the nav item when sidebar is collapsed.
            position(int, optional): Position to insert the nav item.
            from_top(bool, optional): Whether to count position from the top or bottom.
            toggleable(bool, optional): Whether the nav item is toggleable.
            exclusive(bool, optional): Whether the nav item is exclusive.

        Returns:
            NavigationItem: The created navigation item.


        """
        resolved_id = sanitize_namespace(view_id or mini_text or title)
        item = self.sidebar.add_item(
            icon=icon,
            title=title,
            id=resolved_id,
            mini_text=mini_text,
            position=position,
            from_top=from_top,
            toggleable=toggleable,
            exclusive=exclusive,
        )
        # Wrap plain widgets into a ViewBase so enter/exit hooks are available
        if isinstance(widget, ViewBase):
            view_widget = widget
            view_widget.view_id = resolved_id
            view_widget.view_title = title
        else:
            view_widget = ViewBase(content=widget, parent=self, view_id=resolved_id, title=title)

        view_widget.change_object_name(resolved_id)

        idx = self.stack.addWidget(view_widget)
        self._view_index[resolved_id] = idx
        return item

    def set_current(self, id: str) -> None:
        if id in self._view_index:
            self.sidebar.activate_item(id)

    # Internal: route sidebar selection to the stack
    def _on_view_selected(self, vid: str) -> None:
        # Special handling for views that can not be switched to (e.g. dark mode toggle)
        # Not registered as proper view with a stack index, so we ignore any logic below
        # as it will anyways not result in a stack switch.
        idx = self._view_index.get(vid)
        if idx is None or not (0 <= idx < self.stack.count()):
            return
        # Determine current view
        current_index = self.stack.currentIndex()
        current_view = (
            self.stack.widget(current_index) if 0 <= current_index < self.stack.count() else None
        )

        # Ask current view whether we may leave
        if current_view is not None and hasattr(current_view, "on_exit"):
            may_leave = current_view.on_exit()
            if may_leave is False:
                # Veto: restore previous highlight without re-emitting selection
                if self._current_view_id is not None:
                    self.sidebar.activate_item(self._current_view_id, emit_signal=False)
                return

        # Proceed with switch
        idx = self._view_index.get(vid)
        if idx is None or not (0 <= idx < self.stack.count()):
            return
        self.stack.setCurrentIndex(idx)
        new_view = self.stack.widget(idx)
        self._current_view_id = vid
        if hasattr(new_view, "on_enter"):
            new_view.on_enter()

    def _setup_guided_tour(self):
        """
        Setup the guided tour for the main application.
        Registers key UI components and delegates to views for their internal components.
        """
        tour_steps = []

        # --- General Layout Components ---

        # Register the sidebar toggle button
        toggle_step = self.guided_tour.register_widget(
            widget=self.sidebar.toggle,
            title="Sidebar Toggle",
            text="Click this button to expand or collapse the sidebar. When expanded, you can see full navigation item titles and section names.",
        )
        tour_steps.append(toggle_step)

        # Register the sidebar icons
        sidebar_dock_area = self.sidebar.components.get(self.dock_area.view_id)
        if sidebar_dock_area:
            dock_step = self.guided_tour.register_widget(
                widget=sidebar_dock_area,
                title="Dock Area View",
                text="Click here to access the Dock Area view, where you can manage and arrange your dockable panels.",
            )
            tour_steps.append(dock_step)

        sidebar_device_manager = self.sidebar.components.get(self.device_manager.view_id)
        if sidebar_device_manager:
            device_manager_step = self.guided_tour.register_widget(
                widget=sidebar_device_manager,
                title="Device Manager View",
                text="Click here to open the Device Manager view, where you can view and manage device configs.",
            )
            tour_steps.append(device_manager_step)

        sidebar_developer_view = (
            self.sidebar.components.get(self.developer_view.view_id)
            if self.developer_view is not None
            else None
        )
        if sidebar_developer_view:
            developer_view_step = self.guided_tour.register_widget(
                widget=sidebar_developer_view,
                title="Developer View",
                text="Click here to access the Developer view to write scripts and macros.",
            )
            tour_steps.append(developer_view_step)

        # Register the dark mode toggle
        dark_mode_item = self.sidebar.components.get("dark_mode")
        if dark_mode_item:
            dark_mode_step = self.guided_tour.register_widget(
                widget=dark_mode_item,
                title="Theme Toggle",
                text="Switch between light and dark themes. The theme preference is saved and will be applied when you restart the application.",
            )
            tour_steps.append(dark_mode_step)

        # Register the client info label
        if hasattr(self, "_client_info_label"):
            client_info_step = self.guided_tour.register_widget(
                widget=self._client_info_label,
                title="Client Status",
                text="Displays status messages and information from the BEC Server.",
            )
            tour_steps.append(client_info_step)

        # Register the scan progress bar if available
        if hasattr(self, "_scan_status_item"):
            progress_step = self.guided_tour.register_widget(
                widget=self._scan_status_item,
                title="Scan Progress",
                text="Monitor the running scan. Click it to open the scan queue in the tool panel; right-click it to change its width.",
            )
            tour_steps.append(progress_step)

        # Register the BEC server pill if available
        if hasattr(self, "_server_status_item"):
            server_step = self.guided_tour.register_widget(
                widget=self._server_status_item,
                title="BEC Server Status",
                text="Shows whether the BEC core services are running. Click it to see every service with its details and to restart the BEC server.",
            )
            tour_steps.append(server_step)

        states_step = self.guided_tour.register_widget(
            widget=self._states_status_item,
            title="Beamline States",
            text="Shows whether a beamline state is invalid or the scan interlock blocks scans. Click it to see every state.",
        )
        tour_steps.append(states_step)

        notif_step = self.guided_tour.register_widget(
            widget=self._notification_status_item,
            title="Notifications",
            text="Counts the errors and warnings that you have not seen yet. Click it to read them.",
        )
        tour_steps.append(notif_step)

        panel_step = self.guided_tour.register_widget(
            widget=self._panel_button,
            title="Tool Panel",
            text="Shows or hides the panel on the right. It stays open in every view. Pin the tools that you want to keep on screen; the others wait as tabs at the bottom.",
        )
        tour_steps.append(panel_step)

        # --- View-Specific Components ---

        # Register all views that can extend the tour
        for view_id, view_index in self._view_index.items():
            view_widget = self.stack.widget(view_index)
            if not view_widget or not hasattr(view_widget, "register_tour_steps"):
                continue

            # Get the view's tour steps
            view_tour = view_widget.register_tour_steps(self.guided_tour, self)
            if view_tour is None:
                if hasattr(view_widget.content, "register_tour_steps"):
                    view_tour = view_widget.content.register_tour_steps(self.guided_tour, self)
                if view_tour is None:
                    continue

            # Get the corresponding sidebar navigation item
            nav_item = self.sidebar.components.get(view_id)
            if not nav_item:
                continue

            # Use the view's title for the navigation button
            nav_step = self.guided_tour.register_widget(
                widget=nav_item,
                title=view_tour.view_title,
                text=f"Let's explore the features of the {view_tour.view_title}.",
            )
            tour_steps.append(nav_step)
            tour_steps.extend(view_tour.step_ids)

        # Create the tour with all registered steps
        if tour_steps:
            self.guided_tour.create_tour(tour_steps)

    def start_guided_tour(self):
        """
        Public method to start the guided tour.
        This can be called programmatically or connected to a menu/button action.
        """
        self.guided_tour.start_tour()

    def _add_guided_tour_to_menu(self):
        """
        Add a 'Guided Tour' action to the Help menu.
        """

        # Find the Help menu
        help_menu = self._find_menu("Help")

        if help_menu:
            # Add separator before the tour action
            help_menu.addSeparator()

            # Create and add the guided tour action
            tour_action = QAction("Start Guided Tour", self)
            tour_action.setIcon(theme_icon("help"))
            tour_action.triggered.connect(self.start_guided_tour)
            tour_action.setShortcut("F1")  # Add keyboard shortcut
            help_menu.addAction(tour_action)

    def cleanup(self):
        self.tool_panel.close()
        self.tool_panel.deleteLater()
        for view_id, idx in self._view_index.items():
            view = self.stack.widget(idx)
            view.close()
            view.deleteLater()
        super().cleanup()


def main():  # pragma: no cover
    """
    Main function to run the BEC main application, exposed as a script entry point through
    pyproject.toml.
    """
    # pylint: disable=import-outside-toplevel
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="BEC Main Application")
    parser.add_argument(
        "--examples", action="store_true", help="Show the Examples section with waveform demo views"
    )
    # Let Qt consume the remaining args
    args, qt_args = parser.parse_known_args(sys.argv[1:])

    app = QApplication([sys.argv[0], *qt_args])
    app.setApplicationName("BEC")
    disable_button_keyboard_focus(app)  # Space or Enter must never press a button by accident
    startup_profiler.mark("QApplication")
    apply_theme("dark")
    startup_profiler.mark("theme applied")
    w = BECMainApp(show_examples=args.examples)
    startup_profiler.mark("main window built")

    screen_geometry = available_screen_geometry()
    if screen_geometry is not None:
        width, height = main_app_size_for_screen(screen_geometry)
        apply_centered_size(w, width, height, available=screen_geometry)
    else:
        w.resize(w.minimumSizeHint())

    w.show()
    startup_profiler.mark("window shown")

    # First event-loop iteration -> the window is actually painted/interactive.
    QTimer.singleShot(0, lambda: startup_profiler.mark("interactive", final=True))

    sys.exit(app.exec())


if __name__ == "__main__":  # pragma: no cover
    main()
