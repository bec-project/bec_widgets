# pylint: skip-file
import json

import pytest
from qtpy.QtCore import QEvent, QPoint, QPointF, QSettings, Qt
from qtpy.QtGui import QMouseEvent
from qtpy.QtTest import QTest
from qtpy.QtWidgets import QApplication, QLabel

from bec_widgets.applications.tool_panel.panel_state import MIN_WIDTH, PanelState
from bec_widgets.applications.tool_panel.tool_panel import SIDE_BY_SIDE_WIDTH, PanelTool, ToolPanel
from bec_widgets.tests.utils import create_widget
from bec_widgets.widgets.containers.main_window.addons.status_pill import (
    StatusPillItem,
    ToolIndicator,
    ToolSeverity,
)

TOOLS = ["queue", "status", "states"]


@pytest.fixture
def state():
    return PanelState.default(TOOLS, ["queue"])


################################################################################
# State
################################################################################


def test_default_state(state):
    assert (state.pinned, state.tabs, state.active) == (["queue"], ["status", "states"], "status")
    assert state.on_screen("queue")
    assert not state.on_screen("status")


def test_click_opens_switches_and_folds_the_drawer(state):
    state.click("states")
    assert state.on_screen("states")
    state.click("status")
    assert state.on_screen("status") and not state.on_screen("states")
    state.click("status")
    assert not state.drawer_open


def test_click_in_a_closed_panel_opens_the_tool_even_if_the_drawer_was_on_it(state):
    state.click("states")
    state.is_open = False
    state.click("states")
    assert state.is_open and state.on_screen("states")


def test_click_unfolds_a_pinned_tool_and_never_hides_it(state):
    state.toggle_fold("queue")
    assert not state.on_screen("queue")
    state.click("queue")
    state.click("queue")
    assert state.on_screen("queue") and state.pinned == ["queue"]


def test_pin_folds_the_drawer_and_unpin_shows_the_tool_there(state):
    state.click("states")
    state.pin("states")
    assert state.pinned == ["queue", "states"]
    assert not state.drawer_open and state.active == "status"
    state.unpin("queue")
    assert state.pinned == ["states"]
    assert state.on_screen("queue") and state.tabs == ["status", "queue"]


def test_removed_tool_comes_back_into_the_drawer(state):
    state.remove("queue")
    assert state.removed == ["queue"] and not state.pinned
    state.click("queue")
    assert not state.removed and state.on_screen("queue")


def test_move_stays_within_its_group(state):
    assert state.move("states", 0)
    assert state.tabs == ["states", "status"]
    assert not state.move("states", -3)
    assert state.move("states", 99)
    assert state.tabs == ["status", "states"]


def test_state_survives_saving(state):
    state.click("states")
    state.width = 600
    state.weights = {"queue": 1.5}
    assert PanelState.from_json(state.to_json(), TOOLS, ["queue"]) == state


@pytest.mark.parametrize("text", ["", "no json", "[]", '{"pinned": 3}', '{"width": null}'])
def test_unreadable_state_gives_the_default(state, text):
    assert PanelState.from_json(text, TOOLS, ["queue"]) == state


def test_saved_state_with_other_tools():
    text = json.dumps(
        {"pinned": ["gone", "queue"], "tabs": ["queue"], "active": "gone", "width": 10}
    )
    state = PanelState.from_json(text, TOOLS, ["queue"])
    assert state.pinned == ["queue"]  # only once
    assert state.tabs == ["status", "states"]  # new tools wait in the drawer
    assert state.active == "status"
    assert state.width == MIN_WIDTH


################################################################################
# Panel
################################################################################


class DockableItem(StatusPillItem):
    DOCK_WIDGET = "BECQueue"


@pytest.fixture
def settings(tmp_path):
    return lambda: QSettings(str(tmp_path / "panel.ini"), QSettings.Format.IniFormat)


@pytest.fixture
def make_panel(qtbot, mocked_client, settings):
    def make():
        tools = []
        for name in TOOLS:
            item = create_widget(
                qtbot,
                DockableItem if name == "queue" else StatusPillItem,
                client=mocked_client,
                settings=settings,
                settings_prefix=name,
            )
            tools.append(
                PanelTool(
                    name=name,
                    title=name.capitalize(),
                    short=name.capitalize(),
                    icon="list",
                    item=item,
                    create_content=lambda parent, n=name: QLabel(n, parent),
                )
            )
        panel = create_widget(
            qtbot, ToolPanel, tools=tools, pinned=["queue"], settings=settings, client=mocked_client
        )
        panel.resize(460, 800)
        panel.show()
        qtbot.waitExposed(panel)
        qtbot.waitUntil(lambda: panel.sections["queue"].content is not None)
        return panel

    return make


@pytest.fixture
def panel(make_panel):
    return make_panel()


def click(widget):
    QTest.mouseClick(widget, Qt.MouseButton.LeftButton)


def drag(widget, start: QPoint, target: QPoint):
    """Drag a widget from a point in it to a global position."""
    left, none = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton
    begin = widget.mapToGlobal(start)
    middle = begin + (target - begin) / 2
    for kind, pos, button, buttons in (
        (QEvent.Type.MouseButtonPress, begin, left, left),
        (QEvent.Type.MouseMove, middle, none, left),
        (QEvent.Type.MouseMove, target, none, left),
        (QEvent.Type.MouseButtonRelease, target, left, none),
    ):
        local = QPointF(widget.mapFromGlobal(pos))
        event = QMouseEvent(
            kind, local, QPointF(pos), button, buttons, Qt.KeyboardModifier.NoModifier
        )
        QApplication.sendEvent(widget, event)


def test_tab_opens_and_folds_the_drawer(panel):
    assert panel.sections["states"].content is None  # built when it is first shown
    click(panel.tabs["states"])
    assert panel.sections["states"].content.isVisible()
    assert panel.tabs["states"].active
    click(panel.tabs["states"])
    assert not panel.sections["states"].isVisible()
    assert not panel.state.drawer_open


def test_pill_opens_its_tool_and_is_marked(panel):
    item = panel.tools["states"].item
    click(item.pill)
    assert panel.state.on_screen("states")
    assert item.pill.on_screen
    assert item.card is None or not item.card.isVisible()
    click(item.pill)
    assert not item.pill.on_screen


def test_pill_of_a_pinned_tool_shows_where_it_is(panel):
    click(panel.tools["queue"].item.pill)
    assert panel.sections["queue"].header.flashing
    assert panel.state.pinned == ["queue"]


def test_double_click_docks_and_leaves_the_panel_alone(panel, qtbot):
    item = panel.tools["queue"].item
    item.set_dock_handler(lambda: True)
    panel.toggle_fold("queue")
    before = panel.state.to_json()
    with qtbot.waitSignal(item.dock_requested):
        click(item.pill)
        QTest.mouseDClick(item.pill, Qt.MouseButton.LeftButton)
    assert panel.state.to_json() == before


def test_pin_unpin_remove_with_the_buttons(panel):
    click(panel.tabs["states"])
    click(panel.drawer.pin_button)
    assert panel.state.pinned == ["queue", "states"]
    assert panel.pins.indexOf(panel.sections["states"]) == 1
    click(panel.sections["states"].header.pin_button)
    assert panel.state.on_screen("states") and panel.sections["states"].in_drawer
    click(panel.sections["queue"].header.close_button)
    assert panel.state.removed == ["queue"]
    assert panel.sections["queue"].content is None


def test_folded_tool_shows_the_summary_of_its_pill(panel):
    header = panel.sections["queue"].header
    panel.tools["queue"].item.set_indicator(ToolIndicator(summary="#5 running", badge="2 waiting"))
    assert header.summary.full_text() == ""
    click(header.fold_button)
    assert not panel.sections["queue"].body.isVisible()
    assert header.summary.full_text() == "#5 running · 2 waiting"


def test_tab_dot_only_for_something_that_needs_a_look(panel):
    tab, item = panel.tabs["status"], panel.tools["status"].item
    item.set_indicator(ToolIndicator(ToolSeverity.OK, "All running"))
    assert tab.dot is None
    item.set_indicator(ToolIndicator(ToolSeverity.CRITICAL, "Scan server down"))
    assert tab.dot is not None
    assert "Scan server down" in tab.toolTip()


def test_drag_and_keys_reorder(panel, qtbot):
    panel.pin("states")
    qtbot.waitUntil(lambda: panel.sections["states"].height() > 100)
    first, second = panel.sections["queue"].header, panel.sections["states"].header
    drag(second, QPoint(60, 15), first.mapToGlobal(QPoint(60, 5)))
    assert panel.state.pinned == ["states", "queue"]
    QTest.keyClick(second, Qt.Key.Key_Down, Qt.KeyboardModifier.AltModifier)
    assert panel.state.pinned == ["queue", "states"]


def test_dragged_tab_is_not_clicked(panel):
    drag(panel.tabs["states"], QPoint(20, 15), panel.tabs["status"].mapToGlobal(QPoint(3, 15)))
    assert panel.state.tabs == ["states", "status"]
    assert not panel.state.drawer_open


def test_wide_panel_puts_the_open_drawer_next_to_the_pins(panel, qtbot):
    click(panel.tabs["states"])
    assert panel.splitter.orientation() == Qt.Orientation.Vertical
    panel.resize(SIDE_BY_SIDE_WIDTH + 80, 800)
    qtbot.waitUntil(lambda: panel.splitter.orientation() == Qt.Orientation.Horizontal)
    click(panel.tabs["states"])
    assert panel.splitter.orientation() == Qt.Orientation.Vertical


def test_layout_is_restored(panel, make_panel):
    panel.pin("states")
    click(panel.tabs["status"])
    panel.set_width(600)
    again = make_panel()
    assert again.state == panel.state
    assert again.sections["states"].content.isVisible()


def test_menu_takes_tools_out_and_brings_them_back(panel):
    panel._fill_menu()
    action = next(a for a in panel.menu.actions() if a.text() == "Queue")
    action.trigger()
    assert panel.state.removed == ["queue"]
    panel._fill_menu()
    next(a for a in panel.menu.actions() if a.text() == "Queue").trigger()
    assert panel.state.on_screen("queue")
    panel._fill_menu()
    panel.menu.actions()[-1].trigger()
    assert panel.state == PanelState.default(TOOLS, ["queue"])


def test_only_tools_with_a_dock_widget_offer_the_dock_area(panel, qtbot):
    assert not panel.sections["queue"].header.dock_button.isHidden()
    assert panel.sections["states"].header.dock_button.isHidden()
    with qtbot.waitSignal(panel.dock_requested) as signal:
        click(panel.sections["queue"].header.dock_button)
    assert signal.args == ["BECQueue"]


def test_closed_panel_gives_the_pills_their_card_back(panel):
    item = panel.tools["states"].item
    panel.close()
    assert item.hover.click_handler is None
