import threading

import pytest
from bec_lib import messages
from bec_lib.endpoints import MessageEndpoints
from qtpy.QtCore import QRect, Qt, QThread
from qtpy.QtWidgets import QWidget

from bec_widgets.applications.main_app import BECMainApp
from bec_widgets.applications.views.view import ViewBase
from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.tests.utils import create_widget
from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    is_experimental_features_enabled,
    set_experimental_features_enabled,
)
from bec_widgets.widgets.containers.main_window.addons.notification_center.notification_banner import (
    SeverityKind,
)

ANIM_TEST_DURATION = 60  # ms


@pytest.mark.parametrize("reason", ["", "server maintenance"])
@pytest.mark.parametrize("visible", [False, True], ids=["hidden", "visible"])
def test_server_restart_closes_main_app_and_other_windows(
    qtbot, mocked_client, monkeypatch, tmp_path, reason, visible
):
    class OtherWindow(QWidget):
        closed = False

        def closeEvent(self, event):
            self.closed = True
            super().closeEvent(event)

    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))
    app = create_widget(qtbot, BECMainApp, client=mocked_client)
    # Keep the window alive so qtbot can close it again during teardown.
    app.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
    other_window = create_widget(qtbot, OtherWindow)
    if visible:
        app.show()
        other_window.show()
    dispatcher = app.bec_dispatcher
    quit_threads = []
    monkeypatch.setattr(app.app, "quit", lambda: quit_threads.append(QThread.currentThread()))

    restart_slot = next(
        slot for slot in dispatcher._registered_slots if slot.cb == app._on_client_restart
    )
    assert MessageEndpoints.client_restart().endpoint in restart_slot.topics
    message = messages.ClientRestartMessage(reason=reason)
    # Deliver like the Redis worker, through the registered Qt dispatcher callback.
    worker = threading.Thread(target=restart_slot, args=(message.content, message.metadata))
    worker.start()
    worker.join(timeout=1)
    assert not worker.is_alive()

    qtbot.waitUntil(lambda: len(quit_threads) == 1)
    assert quit_threads == [app.app.thread()]
    assert app._destroyed
    assert other_window.closed
    assert not other_window.isVisible()
    assert not any(slot.cb == app._on_client_restart for slot in dispatcher._registered_slots)


def test_closed_main_app_ignores_pending_restart(qtbot, mocked_client, monkeypatch, tmp_path):
    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))
    app = create_widget(qtbot, BECMainApp, client=mocked_client)
    app.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
    quit_calls = []
    monkeypatch.setattr(app.app, "quit", lambda: quit_calls.append(True))
    restart_slot = next(
        slot for slot in app.bec_dispatcher._registered_slots if slot.cb == app._on_client_restart
    )

    app.close()
    restart_slot({"reason": "server maintenance"}, {})

    assert quit_calls == []
    assert not restart_slot._active


def test_server_restart_continues_after_rejected_close(qtbot, mocked_client, monkeypatch, tmp_path):
    class RejectingWindow(QWidget):
        reject_close = True

        def closeEvent(self, event):
            if self.reject_close:
                event.ignore()
            else:
                super().closeEvent(event)

    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))
    app = create_widget(qtbot, BECMainApp, client=mocked_client)
    app.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
    app.show()
    rejecting_window = create_widget(qtbot, RejectingWindow)
    rejecting_window.show()
    quit_calls = []
    monkeypatch.setattr(app.app, "quit", lambda: quit_calls.append(True))
    # Qt visits windows in an unspecified order; put the rejecting window first.
    with monkeypatch.context() as patch:
        patch.setattr(app.app, "topLevelWidgets", lambda: [rejecting_window, app])
        try:
            app._on_client_restart({}, {})
            assert app._destroyed
            assert quit_calls == [True]
        finally:
            rejecting_window.reject_close = False


@pytest.fixture
def viewbase(qtbot):
    v = ViewBase(content=QWidget())
    qtbot.addWidget(v)
    qtbot.waitExposed(v)
    yield v


# Spy views for testing enter/exit hooks and veto logic
class SpyView(ViewBase):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.enter_calls = 0
        self.exit_calls = 0

    def on_enter(self) -> None:
        self.enter_calls += 1

    def on_exit(self) -> bool:
        self.exit_calls += 1
        return True


class SpyVetoView(SpyView):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.allow_exit = False

    def on_exit(self) -> bool:
        self.exit_calls += 1
        return bool(self.allow_exit)


@pytest.fixture
def app_with_spies(qtbot, mocked_client):
    app = BECMainApp(client=mocked_client, anim_duration=ANIM_TEST_DURATION, show_examples=False)
    qtbot.addWidget(app)
    # App must be shown properly to ensure visibility checks work
    # Call .show() and then waitExposed
    app.show()
    qtbot.waitExposed(app)

    app.add_section("Tests", id="tests")

    v1 = SpyView(view_id="v1", title="V1")
    v2 = SpyView(view_id="v2", title="V2")
    vv = SpyVetoView(view_id="vv", title="VV")

    app.add_view(icon="widgets", title="View 1", view_id="v1", widget=v1, mini_text="v1")
    app.add_view(icon="widgets", title="View 2", view_id="v2", widget=v2, mini_text="v2")
    app.add_view(icon="widgets", title="Veto View", view_id="vv", widget=vv, mini_text="vv")

    # Start from dock_area (default) to avoid extra enter/exit counts on spies
    assert app.stack.currentIndex() == app._view_index[app.dock_area.view_id]
    return app, v1, v2, vv


def test_dock_area_nav_item_is_active_on_startup(app_with_spies):
    app, _, _, _ = app_with_spies
    dock_id = app.dock_area.view_id
    assert app.sidebar.components[dock_id].is_active()
    assert app._current_view_id == dock_id
    assert app.sidebar._active_id == dock_id


def test_show_dock_area_switches_back_and_checks_its_nav_item(app_with_spies, qtbot):
    app, v1, _, _ = app_with_spies
    v1.activate()
    qtbot.wait(10)
    assert app.stack.currentIndex() == app._view_index["v1"]
    app.show_dock_area()
    qtbot.wait(10)
    dock_id = app.dock_area.view_id
    assert app.stack.currentIndex() == app._view_index[dock_id]
    assert app.sidebar.components[dock_id].is_active()
    assert not app.sidebar.components["v1"].is_active()


def test_viewbase_initializes(viewbase):
    assert viewbase.on_enter() is None
    assert viewbase.on_exit() is True


def test_main_app_notifies_launcher_ready_after_show(qtbot, mocked_client, monkeypatch):
    calls = []
    monkeypatch.setattr(
        "bec_widgets.applications.main_app.notify_launcher_ready",
        lambda app_name, window: calls.append((app_name, window)) or True,
    )

    app = BECMainApp(client=mocked_client, anim_duration=ANIM_TEST_DURATION, show_examples=False)
    qtbot.addWidget(app)
    app.show()
    qtbot.waitExposed(app)
    qtbot.waitUntil(lambda: calls == [("bec-app", app)], timeout=1000)
    assert calls == [("bec-app", app)]


def test_on_enter_and_on_exit_are_called_on_switch(app_with_spies, qtbot):
    app, v1, v2, _ = app_with_spies

    app.set_current("v1")
    qtbot.wait(10)
    assert v1.enter_calls == 1

    app.set_current("v2")
    qtbot.wait(10)
    assert v1.exit_calls == 1
    assert v2.enter_calls == 1

    app.set_current("v1")
    qtbot.wait(10)
    assert v2.exit_calls == 1
    assert v1.enter_calls == 2


def test_on_exit_veto_prevents_switch_until_allowed(app_with_spies, qtbot):
    app, v1, v2, vv = app_with_spies

    # Move to veto view first
    app.set_current("vv")
    qtbot.wait(10)
    assert vv.enter_calls == 1

    # Attempt to leave veto view -> should veto
    app.set_current("v1")
    qtbot.wait(10)
    assert vv.exit_calls == 1
    # Still on veto view because veto returned False
    assert app.stack.currentIndex() == app._view_index["vv"]

    # Allow exit and try again
    vv.allow_exit = True
    app.set_current("v1")
    qtbot.wait(10)

    # Now the switch should have happened, and v1 received on_enter
    assert app.stack.currentIndex() == app._view_index["v1"]
    assert v1.enter_calls >= 1


def test_added_view_gets_short_object_name(app_with_spies):
    app, v1, _, _ = app_with_spies
    assert v1.object_name == "v1"
    assert app._view_index["v1"] >= 0


def test_view_switch_method_switches_to_target(app_with_spies, qtbot):
    app, v1, _, _ = app_with_spies
    app.set_current(app.dock_area.view_id)
    qtbot.wait(10)
    v1.activate()
    qtbot.wait(10)
    assert app.stack.currentIndex() == app._view_index["v1"]


def test_view_content_widget_is_hidden_from_namespace(app_with_spies):
    app, _, _, _ = app_with_spies
    assert app.dock_area.content is app.dock_area.dock_area


def test_developer_view_is_experimental_by_default(monkeypatch, tmp_path, qtbot, mocked_client):
    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))
    set_experimental_features_enabled(False)

    app = BECMainApp(client=mocked_client, anim_duration=ANIM_TEST_DURATION, show_examples=False)
    qtbot.addWidget(app)
    app.show()
    qtbot.waitExposed(app)

    assert is_experimental_features_enabled() is False
    assert (
        not hasattr(app, "developer_view") or app.sidebar.components.get("developer_view") is None
    )


# def test_developer_plotting_area_parent_id_uses_view_namespace(app_with_spies): #TODO temp disabled due to disabled IDE view
#     app, _, _, _ = app_with_spies
#     plotting_area = app.developer_view.developer_widget.plotting_ads
#
#     assert plotting_area.parent_id == app.developer_view.gui_id


def test_parent_id_ignores_plain_qwidget_between_connectors(qtbot, mocked_client):
    class RootConnector(BECWidget, QWidget):
        RPC = True

    class ChildConnector(BECWidget, QWidget):
        RPC = True

    root = RootConnector(client=mocked_client)
    qtbot.addWidget(root)
    spacer = QWidget(root)
    child = ChildConnector(parent=spacer, client=mocked_client)

    assert child.parent_id == root.gui_id


def test_guided_tour_is_initialized(app_with_spies):
    """Test that the guided tour is initialized in the main app."""
    app, _, _, _ = app_with_spies

    # Check that guided_tour exists
    assert hasattr(app, "guided_tour")
    assert app.guided_tour is not None

    # Check that start_guided_tour method exists
    assert hasattr(app, "start_guided_tour")
    assert callable(app.start_guided_tour)


def test_guided_tour_has_registered_widgets(app_with_spies):
    """Test that the guided tour has registered widgets."""
    app, _, _, _ = app_with_spies

    # Get registered widgets
    registered = app.guided_tour.get_registered_widgets()

    # Should have at least some registered widgets
    assert len(registered) > 0

    # Check that tour steps were created
    assert len(app.guided_tour._tour_steps) > 0


def test_views_can_extend_guided_tour(app_with_spies):
    """Test that views can register their own tour steps."""
    app, _, _, _ = app_with_spies

    # Check that device manager has register_tour_steps method
    assert hasattr(app.device_manager, "register_tour_steps")
    assert callable(app.device_manager.register_tour_steps)

    # Check that developer view has register_tour_steps method #TODO temp disabled due to disabled IDE view
    # assert hasattr(app.developer_view, "register_tour_steps")
    # assert callable(app.developer_view.register_tour_steps)

    # Verify that calling register_tour_steps returns ViewTourSteps or None
    dm_tour = app.device_manager.register_tour_steps(app.guided_tour, app)
    if dm_tour is not None:
        assert hasattr(dm_tour, "view_title")
        assert hasattr(dm_tour, "step_ids")
        assert isinstance(dm_tour.step_ids, list)

    # ide_tour = app.developer_view.register_tour_steps(app.guided_tour, app)  #TODO temp disabled due to disabled IDE view
    # if ide_tour is not None:
    #     assert hasattr(ide_tour, "view_title")
    #     assert hasattr(ide_tour, "step_ids")
    #     assert isinstance(ide_tour.step_ids, list)

    # Get all registered widgets
    widgets = app.guided_tour.get_registered_widgets()

    # pylint: disable=protected-access
    # Test that ide_tour has valid steps and targets #TODO temp disabled due to disabled IDE view
    # for step_id in ide_tour.step_ids:
    #     assert step_id in widgets
    #     tour_step = widgets.get(step_id)
    #     target, text = app.guided_tour._resolve_step_target(tour_step)
    #     assert isinstance(text, str)
    #     assert text != ""
    #     if target is not None:  # If step should be skipped
    #         highlighted_rect = app.guided_tour._get_highlight_rect(app, target, tour_step["title"])
    #         if (
    #             highlighted_rect is not None
    #         ):  # If widget is not visible, it will be skipped and return None
    #             assert isinstance(highlighted_rect, QRect)

    # Test that dm_tour has valid steps and targets, test it once
    # with _initialized = True and False. This leads to different tour paths.
    for init in [False, True]:
        app.device_manager.device_manager_widget._initialized = init
        for step_id in dm_tour.step_ids:
            assert step_id in widgets
            tour_step = widgets.get(step_id)
            target, text = app.guided_tour._resolve_step_target(tour_step)
            assert isinstance(text, str)
            assert text != ""
            if target is not None:  # If step should be skipped
                highlighted_rect = app.guided_tour._get_highlight_rect(
                    app, target, tour_step["title"]
                )
                if (
                    highlighted_rect is not None
                ):  # If widget is not visible, it will be skipped and return None
                    assert isinstance(highlighted_rect, QRect)


def test_guided_tour_can_start_and_stop(app_with_spies, qtbot):
    """Test that the guided tour can be started and stopped."""
    app, _, _, _ = app_with_spies

    app: BECMainApp

    # Start the tour
    with qtbot.waitSignal(app.guided_tour.tour_started, timeout=2000) as blocker:
        app.start_guided_tour()
    assert blocker.signal_triggered

    # Check that tour is active
    assert app.guided_tour._active
    assert app.guided_tour.overlay is not None
    assert app.guided_tour.overlay.isVisible()

    # Stop the tour
    with qtbot.waitSignal(app.guided_tour.tour_finished, timeout=2000) as blocker:
        app.guided_tour.stop_tour()

    assert blocker.signal_triggered

    # Check that tour is stopped
    assert not app.guided_tour._active


def test_status_pill_opens_its_widget_in_the_dock_area_view(
    qtbot, mocked_client, monkeypatch, tmp_path
):
    from bec_widgets.widgets.services.bec_queue.bec_queue import BECQueue

    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))
    app = create_widget(qtbot, BECMainApp, client=mocked_client)
    dock_area = app.dock_area.dock_area
    assert app.status_dock_area() is dock_area
    item = app._scan_status_item
    item._prepare_card()
    assert not item.card.hint.isHidden()
    switched = []
    monkeypatch.setattr(app, "set_current", lambda view_id: switched.append(view_id))
    before = [w for w in dock_area.widget_list() if isinstance(w, BECQueue)]
    qtbot.mouseDClick(item.pill, Qt.MouseButton.LeftButton)
    after = [w for w in dock_area.widget_list() if isinstance(w, BECQueue)]
    assert len(after) == len(before) + 1
    assert switched == [app.dock_area.view_id]
    qtbot.mouseDClick(item.pill, Qt.MouseButton.LeftButton)
    assert [w for w in dock_area.widget_list() if isinstance(w, BECQueue)] == after


################################################################################
# Tool panel
################################################################################


@pytest.fixture
def panel_app(qtbot, mocked_client, monkeypatch, tmp_path):
    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))
    app = create_widget(qtbot, BECMainApp, client=mocked_client)
    app.resize(1500, 900)
    app.show()
    qtbot.waitExposed(app)
    return app


def test_tool_panel_is_open_beside_every_view(panel_app):
    panel = panel_app.tool_panel
    assert panel.state.pinned == ["queue"]
    assert panel.state.tabs == ["status", "states", "notifications"]
    assert abs(panel.width() - panel.state.width) <= 1
    for index in panel_app._view_index.values():
        panel_app.stack.setCurrentIndex(index)
        assert panel.isVisible()


def test_tool_panel_is_toggled_from_the_view_menu_and_the_status_bar(panel_app, qtbot):
    panel, action = panel_app.tool_panel, panel_app._panel_action
    assert action in panel_app._find_menu("View").actions()
    assert action.isChecked()
    action.trigger()
    assert not panel.isVisible()
    qtbot.mouseClick(panel_app._panel_button, Qt.MouseButton.LeftButton)
    assert panel.isVisible() and action.isChecked()
    assert abs(panel.width() - panel.state.width) <= 1


@pytest.mark.parametrize(
    "tool, item",
    [
        ("status", "_server_status_item"),
        ("states", "_states_status_item"),
        ("notifications", "_notification_status_item"),
    ],
)
def test_pills_open_their_tool_in_the_panel(panel_app, qtbot, tool, item):
    qtbot.mouseClick(getattr(panel_app, item).pill, Qt.MouseButton.LeftButton)
    assert panel_app.tool_panel.state.on_screen(tool)
    assert panel_app.tool_panel.sections[tool].content.isVisible()


def test_no_popup_for_notifications_that_the_panel_shows(panel_app):
    centre = panel_app.notification_centre
    centre.add_notification(title="Error", body="Body", kind=SeverityKind.MAJOR, lifetime_ms=0)
    assert not centre.isHidden()
    left_of_panel = panel_app.tool_panel.mapTo(panel_app, panel_app.tool_panel.rect().topLeft())
    assert centre.geometry().right() < left_of_panel.x()
    panel_app.tool_panel.click_tool("notifications")
    assert centre.isHidden()
    centre.add_notification(title="Next", body="Body", kind=SeverityKind.INFO, lifetime_ms=0)
    assert centre.isHidden()
    assert panel_app._notification_status_item.pill_text() == ""


def test_status_lines_do_not_raise_the_status_bar(panel_app):
    heights = {holder.sizeHint().height() for _item, holder in panel_app._status_items}
    assert max(heights) <= panel_app.STATUS_LINE_HEIGHT + 1
