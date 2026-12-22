from concurrent.futures import ThreadPoolExecutor
from unittest import mock

import pytest
import shiboken6
from bec_lib.callback_handler import EventType
from bec_lib.endpoints import MessageEndpoints
from bec_lib.messages import DeviceMessage, VariableMessage
from qtpy.QtCore import QCoreApplication, QEvent, QPoint, QPointF, Qt
from qtpy.QtGui import QContextMenuEvent, QPalette, QWheelEvent
from qtpy.QtWidgets import QApplication, QMenu, QWidget

from bec_widgets.tests.client_mocks import mocked_client  # pylint: disable=unused-import
from bec_widgets.tests.fake_devices import FakePositioner
from bec_widgets.utils.colors import apply_theme
from bec_widgets.widgets.control.device_control.positioner_grid import PositionerGrid
from bec_widgets.widgets.control.device_control.positioner_grid.parts import (
    ArrowButton,
    DimLabel,
    MenuButton,
    NameLabel,
    PositionerCombo,
    PositionValidator,
    StatusDot,
)
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_grid import MARGIN
from bec_widgets.widgets.control.device_control.positioner_grid.views import (
    AdaptiveBox,
    ChipPopup,
    LineView,
)

from .conftest import create_widget


def _publish(client, name, value, setpoint=None, moving=None):
    signals = {name: {"value": value}}
    if setpoint is not None:
        signals[f"{name}_setpoint"] = {"value": setpoint}
    if moving is not None:
        signals[f"{name}_motor_is_moving"] = {"value": moving}
    client.connector.set_and_publish(
        MessageEndpoints.device_readback(name), DeviceMessage(signals=signals)
    )


@pytest.fixture
def grid(qtbot, mocked_client, monkeypatch):
    for name in ("samx", "samy", "samz"):
        # the fake positioners have no moving-flag component; a SimPositioner has one
        signals = mocked_client.device_manager.devices[name]._info["signals"]
        monkeypatch.setitem(
            signals,
            "motor_is_moving",
            {
                "kind_str": "normal",
                "component_name": "motor_is_moving",
                "obj_name": f"{name}_motor_is_moving",
            },
        )
        _publish(mocked_client, name, 1.0, setpoint=1.0, moving=0)
    widget = create_widget(
        qtbot, PositionerGrid, positioners=["samx", "samy"], client=mocked_client
    )
    widget.resize(760, 520)
    widget.show()
    qtbot.waitExposed(widget)
    qtbot.waitUntil(lambda: all(b.motor.value is not None for b in widget.body.boxes))
    yield widget


def _box(grid, name) -> AdaptiveBox:
    return next(b for b in grid.body.boxes if b.motor.name == name)


def _delete_closed_widgets():
    """Deliver the pending ``deleteLater`` calls, as the event loop of the application does."""
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def test_readback_reaches_the_box_through_the_data_api(grid, qtbot):
    _publish(grid.client, "samx", 2.5, setpoint=4.0, moving=1)
    model = _box(grid, "samx").motor
    # the readback, setpoint and moving flag may reach the model in separate updates
    qtbot.waitUntil(lambda: model.value == 2.5 and model.moving and model.target == 4.0)
    assert _box(grid, "samx").card.readback.text() == model.fmt(2.5)


def test_set_add_and_remove_positioners(grid, qtbot):
    changes = []
    grid.positioners_changed.connect(changes.append)
    grid.add_positioner("samz")
    assert grid.positioners() == ["samx", "samy", "samz"]
    grid.remove_positioner("samx")
    assert grid.positioners() == ["samy", "samz"]
    kept = _box(grid, "samz")
    grid.set_positioners("samz samx")
    assert grid.positioners() == ["samz", "samx"]
    assert _box(grid, "samz") is kept  # boxes of devices that stay are not rebuilt
    assert changes[-1] == ["samz", "samx"]


def test_invalid_positioner_is_refused(grid):
    with mock.patch("bec_widgets.utils.error_popups.ErrorPopupUtility") as popup:
        grid.set_positioners(["samx", "no_such_device"])
    assert grid.positioners() == ["samx", "samy"]


def test_removed_box_closes_its_subscription(grid):
    model = _box(grid, "samy").motor
    subscription = model._subscription
    with mock.patch.object(subscription, "close", wraps=subscription.close) as close:
        grid.remove_positioner("samy")
    close.assert_called_once()
    assert model._subscription is None


def test_combo_offers_only_positioners_not_shown(grid, qtbot):
    combo = grid.header.add
    assert isinstance(combo, PositionerCombo)
    names = [combo.itemText(i) for i in range(combo.count())]
    assert "samz" in names
    assert "samx" not in names and "samy" not in names
    assert "bpm4i" not in names  # a signal, not a positioner
    combo.setFocus()
    qtbot.keyClicks(combo.lineEdit(), "samz")
    qtbot.keyClick(combo.lineEdit(), Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: grid.positioners() == ["samx", "samy", "samz"])
    qtbot.waitUntil(lambda: combo.currentText() == "")
    assert "samz" not in [combo.itemText(i) for i in range(combo.count())]


def test_combo_picks_with_the_arrow_keys(grid, qtbot):
    combo = grid.header.add
    combo.setFocus()
    qtbot.keyClick(combo.lineEdit(), Qt.Key.Key_Down)  # opens the list
    qtbot.waitUntil(combo.view().isVisible)
    qtbot.keyClick(combo.view(), Qt.Key.Key_Down)
    picked = combo.view().currentIndex().data()
    qtbot.keyClick(combo.view(), Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: grid.positioners()[-1] == picked)


def test_arrows_after_typing_walk_the_matches(grid, qtbot):
    combo = grid.header.add
    qtbot.keyClicks(combo.lineEdit(), "z")
    popup = combo.completer().popup()
    popup.hide()
    qtbot.keyClick(combo.lineEdit(), Qt.Key.Key_Down)
    qtbot.waitUntil(popup.isVisible)
    matches = [popup.model().index(i, 0).data() for i in range(popup.model().rowCount())]
    assert matches and all("z" in name for name in matches)


def test_typed_text_that_is_no_positioner_adds_nothing(grid, qtbot):
    qtbot.keyClicks(grid.header.add.lineEdit(), "nothing")
    qtbot.keyClick(grid.header.add.lineEdit(), Qt.Key.Key_Return)
    assert grid.positioners() == ["samx", "samy"]


def test_change_device_keeps_the_slot(grid, qtbot):
    box = _box(grid, "samx")
    box.request_change_device()
    editor = box._editor
    assert isinstance(editor, PositionerCombo)
    qtbot.keyClicks(editor.lineEdit(), "samz")
    qtbot.keyClick(editor.lineEdit(), Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: grid.positioners() == ["samz", "samy"])


@pytest.mark.parametrize("layout", ["boxes", "list", "chips"])
def test_double_click_on_the_name_changes_the_device(grid, qtbot, layout):
    grid.layout_mode = layout
    box = _box(grid, "samx")
    view = {"boxes": box.card, "list": box.line, "chips": box.chip}[layout]
    qtbot.waitUntil(view.isVisible)
    name = next(label for label in view.findChildren(NameLabel) if label.isVisible())
    qtbot.mouseDClick(name, Qt.MouseButton.LeftButton)
    assert isinstance(box._editor, PositionerCombo)
    qtbot.keyClicks(box._editor.lineEdit(), "samz")
    qtbot.keyClick(box._editor.lineEdit(), Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: grid.positioners() == ["samz", "samy"])


def test_list_rows_line_up_without_extra_space(grid, qtbot):
    grid.set_positioners(["samx", "samy", "aptrx"])
    grid.layout_mode = "list"
    grid.resize(1000, 400)
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {"line"})
    lines = [box.line for box in grid.body.boxes]
    assert len({line.readback.geometry().right() for line in lines}) == 1
    widest_name = max(line.name.sizeHint().width() for line in lines)
    assert {line.name.width() for line in lines} == {widest_name}
    widest_value = max(line.readback.digits_width() for line in lines)
    assert {line.readback.width() for line in lines} == {widest_value}


def test_list_rows_fill_free_width_with_the_position_bar(grid, qtbot):
    line = _box(grid, "samy").line
    grid.layout_mode = "list"
    widths = {}
    for width in range(grid.minimumSizeHint().width(), 801):
        grid.resize(width, 300)
        QApplication.processEvents()
        assert line.layout().minimumSize().width() <= line.width()
        assert line.bar.isVisible() != line.spacer.isVisible()
        if line.bar.isVisible():
            assert line.bar.width() >= LineView.BAR_MIN_W
        else:  # no gap that the bar would fit in
            assert line.spacer.width() < LineView.BAR_MIN_W
        widths[width] = line.bar.isVisible(), line.left.isVisible()
    assert (True, False) in widths.values()  # also where the arrows have no room
    assert widths[max(widths)] == (True, True)


def test_chips_never_cut_the_readback(grid, qtbot):
    grid.add_positioner("samz")
    grid.layout_mode = "chips"
    chips = [box.chip for box in grid.body.boxes]
    for chip in chips:
        chip.motor.units = "mm"
        chip.motor.value = -chip.motor.high  # the widest readback of the device
        chip.motor.config_changed.emit()
        chip.motor.changed.emit()
    need = max(chip.natural_width() for chip in chips)
    units_shown = set()
    for width in range(grid.minimumSizeHint().width(), 1101, 20):
        grid.resize(width, 300)
        QApplication.processEvents()
        assert {box.mode for box in grid.body.boxes} == {"chip"}
        assert {chip.y() for chip in chips} == {0}
        assert chips[0].width() >= need  # wide enough for a whole name and readback
        for chip in chips:
            assert chip.readback.width() >= chip.readback.sizeHint().width()
            assert not chip.name._is_cut()
            last = chip.units if chip.units.isVisible() else chip.readback
            assert last.geometry().right() < chip.stop.x()
        units_shown.add(chips[0].units.isVisible())
    assert True in units_shown
    # the chips share a row and use its width, up to the width of a line
    assert len({box.y() for box in grid.body.boxes}) == 1
    assert chips[0].width() == grid.body.CHIP_MAX_W


def test_long_name_gives_way_to_the_readback_of_a_chip(grid):
    chip = _box(grid, "samy").chip
    chip.name.setText("a_positioner_with_a_very_long_name")
    chip.show()
    chip.resize(170, 56)
    chip.layout().activate()
    assert chip.name._is_cut()
    assert chip.readback.width() >= chip.readback.sizeHint().width()
    assert chip.readback.geometry().right() < chip.stop.x()


def test_add_field_shows_its_whole_text_in_the_narrowest_header(grid, qtbot):
    grid.resize(grid.minimumSizeHint())
    qtbot.waitUntil(lambda: grid.width() == grid.minimumSizeHint().width())
    line = grid.header.add.lineEdit()
    text_width = line.fontMetrics().horizontalAdvance(line.placeholderText())
    assert line.width() >= text_width + 4  # Qt keeps 2 px free on either side


def test_header_and_boxes_keep_clear_of_the_edges(grid, qtbot):
    grid.layout_mode = "boxes"
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {"card"})
    inner = grid.rect().adjusted(MARGIN, MARGIN, -MARGIN, -MARGIN)
    for part in [grid.header] + [box.card for box in grid.body.boxes]:
        assert inner.contains(part.rect().translated(part.mapTo(grid, part.rect().topLeft())))


def test_escape_closes_the_device_editor(grid, qtbot):
    box = _box(grid, "samx")
    box.request_change_device()
    editor = box._editor
    qtbot.keyClick(editor, Qt.Key.Key_Escape)
    assert box._editor is None
    assert grid.positioners() == ["samx", "samy"]


@pytest.mark.parametrize("key, form", [("boxes", "card"), ("list", "line"), ("chips", "chip")])
def test_layout_mode_holds_every_box_in_one_form(grid, qtbot, key, form):
    grid.set_positioners(["samx", "samy", "samz", "aptrx"])
    grid.resize(820, 560)
    grid.layout_mode = key
    assert grid.header.layout_choice.currentData() == key
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {form})
    grid.resize(320, 140)  # the form stays; the grid scrolls instead
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {form})
    grid.resize(820, 560)
    grid.layout_mode = "auto"
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {"card"})


def test_layout_combo_changes_the_mode(grid, qtbot):
    combo = grid.header.layout_choice
    combo.activated.emit(combo.findData("list"))
    assert grid.layout_mode == "list"
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {"line"})


def test_unknown_layout_mode_is_refused(grid):
    with mock.patch("bec_widgets.utils.error_popups.ErrorPopupUtility"):
        grid.layout_mode = "spiral"
    assert grid.layout_mode == "auto"


def test_single_box_with_a_layout_keeps_the_header(grid, qtbot):
    grid.set_positioners(["samx"])
    grid.layout_mode = "list"
    grid.resize(600, 48)
    qtbot.waitUntil(lambda: _box(grid, "samx").mode == "line")
    assert not grid.body.header_hidden


def test_stop_all_sends_one_message(grid):
    with mock.patch.object(grid.client.connector, "send") as send:
        grid.stop_all()
    send.assert_called_once_with(
        MessageEndpoints.stop_devices(), VariableMessage(value=["samx", "samy"])
    )


def test_move_shows_the_requested_target_at_once(grid):
    model = _box(grid, "samy").motor
    with mock.patch.object(grid.client.scans, "mv") as mv:
        model.move_to(3.0)
    mv.assert_called_once_with(model.device, 3.0, relative=False)
    assert model.target == 3.0
    assert "3.000" in _box(grid, "samy").card.target.placeholderText()
    with mock.patch.object(grid.client.connector, "send"):
        model.stop()
    assert model.target is None


def test_enter_in_the_target_field_moves(grid, qtbot):
    box = _box(grid, "samy")
    assert box.line.go is None
    with mock.patch.object(grid.client.scans, "mv") as mv:
        qtbot.keyClicks(box.line.target, "2.5")
        qtbot.keyClick(box.line.target, Qt.Key.Key_Return)
    mv.assert_called_once_with(box.motor.device, 2.5, relative=False)


@pytest.mark.parametrize("typed", ["250", "-60.5"])
def test_position_outside_the_limits_is_kept_and_refused(grid, qtbot, typed):
    box = _box(grid, "samy")
    target = box.card.target
    with (
        mock.patch.object(box.motor.device, "_limits", (-50, 50)),
        mock.patch.object(grid.client.scans, "mv") as mv,
    ):
        box.motor._refresh_config()
        qtbot.keyClicks(target, typed)
        assert target.text() == typed  # not cut to 25, which Enter would move to
        assert "-50.000 … 50.000" in target.toolTip()
        qtbot.keyClick(target, Qt.Key.Key_Return)
        mv.assert_not_called()
        assert target.text() == typed
        target.clear()
        assert not target.error()
        qtbot.keyClicks(target, "50")
        qtbot.keyClick(target, Qt.Key.Key_Return)
    mv.assert_called_once_with(box.motor.device, 50.0, relative=False)


def test_escape_empties_the_target_field(grid, qtbot):
    box = _box(grid, "samy")
    with mock.patch.object(grid.client.scans, "mv") as mv:
        qtbot.keyClicks(box.card.target, "2.5")
        qtbot.keyClick(box.card.target, Qt.Key.Key_Escape)
        assert box.card.target.text() == ""
        qtbot.keyClick(box.card.target, Qt.Key.Key_Return)
    mv.assert_not_called()


def test_ask_before_go_moves_only_on_the_go_button(grid, qtbot):
    model = _box(grid, "samy").motor
    line = LineView(model, grid, menu=False, ask_before_go=True)
    captions = [label.text() for label in line.findChildren(DimLabel) if type(label) is DimLabel]
    assert captions == ["Position", "Setpoint"]
    assert not [w for w in _box(grid, "samy").line.findChildren(DimLabel) if type(w) is DimLabel]
    assert not line.go.isEnabled()
    with mock.patch.object(grid.client.scans, "mv") as mv:
        qtbot.keyClicks(line.target, "2.5")
        qtbot.keyClick(line.target, Qt.Key.Key_Return)
        mv.assert_not_called()
        assert line.go.isEnabled()
        qtbot.mouseClick(line.go, Qt.MouseButton.LeftButton)
    mv.assert_called_once_with(model.device, 2.5, relative=False)
    assert line.target.text() == ""
    assert not line.go.isEnabled()


def test_quick_tweaks_add_up_without_reading_the_device(grid, qtbot):
    model = _box(grid, "samy").motor
    assert model.setpoint == 1.0
    with (
        mock.patch.object(grid.client.scans, "mv") as mv,
        mock.patch.object(model.device, "setpoint", create=True) as setpoint,
    ):
        model.tweak(+1, 0.5)
        model.tweak(+1, 0.5)
    assert [c.args[1] for c in mv.call_args_list] == [1.5, 2.0]
    setpoint.get.assert_not_called()


def test_quick_tweaks_add_up_while_the_motor_moves(grid, qtbot):
    model = _box(grid, "samy").motor
    with mock.patch.object(grid.client.scans, "mv") as mv:
        model.tweak(+1, 1.0)
        _publish(grid.client, "samy", 1.1, setpoint=2.0, moving=1)
        qtbot.waitUntil(lambda: model.moving and model.setpoint == 2.0)
        model.tweak(+1, 1.0)
        # the first step ends before the scan server has started the second one
        _publish(grid.client, "samy", 2.0, setpoint=2.0, moving=0)
        qtbot.waitUntil(lambda: not model.moving and model.value == 2.0)
        model.tweak(+1, 1.0)
    assert [c.args[1] for c in mv.call_args_list] == [2.0, 3.0, 4.0]


@pytest.mark.parametrize("devices", [["samy"], ["samx", "samy"], None])
@pytest.mark.parametrize("reports_the_end", [True, False])
def test_tweak_after_a_stop_starts_at_the_position(grid, qtbot, devices, reports_the_end):
    model = _box(grid, "samy").motor
    with mock.patch.object(grid.client.scans, "mv") as mv:
        model.move_to(4.0)
        _publish(grid.client, "samy", 2.0, setpoint=4.0, moving=1)
        qtbot.waitUntil(lambda: model.moving and model.value == 2.0 and model.setpoint == 4.0)
        # sent by any client: a Stop button, the console or an aborted scan
        grid.client.connector.send(MessageEndpoints.stop_devices(), VariableMessage(value=devices))
        qtbot.waitUntil(lambda: model.target is None)
        if reports_the_end:
            _publish(grid.client, "samy", 2.1, setpoint=4.0, moving=0)
            qtbot.waitUntil(lambda: not model.moving and model.value == 2.1)
        mv.reset_mock()
        model.tweak(+1, 0.1)
        mv.assert_called_once_with(model.device, 0.1, relative=True)
        # once the motor has taken the step, its new setpoint counts again
        _publish(grid.client, "samy", 2.15, setpoint=2.2, moving=1)
        qtbot.waitUntil(lambda: model.setpoint == 2.2 and model.target == 2.2)
        model.tweak(+1, 0.1)
        assert mv.call_args.args[1] == pytest.approx(2.3)


def test_stop_of_another_device_keeps_the_target(grid, qtbot):
    model = _box(grid, "samy").motor
    with mock.patch.object(grid.client.scans, "mv"):
        model.move_to(4.0)
    grid.client.connector.send(MessageEndpoints.stop_devices(), VariableMessage(value=["samx"]))
    qtbot.wait(50)
    assert model.target == 4.0


def test_arrows_stop_at_the_limits(grid, qtbot):
    box = _box(grid, "samy")
    left, right = box.card.findChildren(ArrowButton)
    with (
        mock.patch.object(box.motor.device, "_limits", (-2.0, 2.0)),
        mock.patch.object(grid.client.scans, "mv") as mv,
    ):
        box.motor._refresh_config()
        box.card.step.setValue(0.5)
        assert (left.toolTip(), right.toolTip()) == ("-0.5", "+0.5")
        right.click()
        right.click()  # counted from the target of the first click, not from the readback
        assert [call.args[1] for call in mv.call_args_list] == [1.5, 2.0]
        assert not right.isEnabled() and left.isEnabled()
        assert right.toolTip() == "Limit at 2.000"
        box.card.step.setValue(3)
        left.click()
        assert not left.isEnabled() and right.isEnabled()


def test_step_that_still_ends_outside_the_limits_is_off(grid):
    box = _box(grid, "samy")
    left, right = box.card.findChildren(ArrowButton)
    with (
        mock.patch.object(box.motor.device, "_limits", (-2.0, 0.0)),  # the motor stands at 1
        mock.patch.object(grid.client.scans, "mv") as mv,
    ):
        box.motor._refresh_config()
        box.card.step.setValue(0.5)
        assert not left.isEnabled() and not right.isEnabled()
        assert left.toolTip() == right.toolTip() == "Limit at 0.000"
        box.card.step.setValue(1.5)
        left.click()
    assert mv.call_args.args[1] == -0.5


def test_step_up_to_a_limit_is_not_a_rounding_error_past_it(grid):
    model = _box(grid, "samy").motor
    with (
        mock.patch.object(model.device, "_limits", (-0.3, 0.3)),
        mock.patch.object(grid.client.scans, "mv") as mv,
    ):
        model._refresh_config()
        model.requested = 0.1 + 0.1
        model.tweak(1, 0.1 + 1e-9)
    assert mv.call_args.args[1] == 0.3


def test_step_size_is_kept_when_the_form_changes(grid):
    box = _box(grid, "samy")
    box.card.step.setValue(0.5)
    for layout, view, target in (("list", box.line, 1.5), ("boxes", box.card, 2.0)):
        grid.layout_mode = layout
        assert view.step.value() == 0.5
        with mock.patch.object(grid.client.scans, "mv") as mv:
            view.findChildren(ArrowButton)[-1].click()
        assert mv.call_args.args[1] == target
    box.line.step.setValue(0.25)
    assert box.compact.step.value() == box.card.step.value() == box.motor.step == 0.25


def test_step_size_of_a_new_device_is_not_cut_by_the_old_range(grid):
    model = _box(grid, "samx").motor
    views = [_box(grid, "samx").card, _box(grid, "samx").line]
    model.low, model.high, model.has_limits = 0.0, 0.1, True
    model.device_changed.emit()
    model.low, model.high, model._step = 0.0, 100.0, 50.0
    model.device_changed.emit()
    assert model.step == 50.0
    assert [view.step.value() for view in views] == [50.0, 50.0]


def _wheel(widget, delta) -> bool:
    """Turn the wheel over ``widget``; False if it leaves the event to the area it is in."""
    center = widget.rect().center()
    event = QWheelEvent(
        QPointF(center),
        QPointF(widget.mapToGlobal(center)),
        QPoint(0, 0),
        QPoint(0, delta),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    QApplication.sendEvent(widget, event)
    return event.isAccepted()


def test_wheel_over_a_step_field_scrolls_the_boxes(grid, qtbot):
    step = _box(grid, "samx").card.step
    grid.header.add.setFocus()
    assert not _wheel(step, 120)
    assert step.value() == 0.01
    step.setFocus()
    qtbot.waitUntil(step.hasFocus)
    assert _wheel(step, 120)  # a field in use takes the wheel
    assert step.value() > 0.01


@pytest.mark.parametrize("delta", [-120, 120])
def test_wheel_over_the_header_adds_and_switches_nothing(grid, delta):
    for combo in (grid.header.add, grid.header.layout_choice):
        combo.setFocus()
        assert not _wheel(combo, delta)
    assert grid.positioners() == ["samx", "samy"]
    assert grid.layout_mode == "auto"


@pytest.mark.parametrize("from_hardware", [True, False])
def test_new_limits_are_followed(grid, qtbot, from_hardware):
    box = _box(grid, "samx")
    box.card.step.setValue(0.5)
    box.card.target.setText("400")
    assert box.card.target.setpoint() is None
    with mock.patch.object(box.motor.device, "_limits", (-500, 500)):
        if from_hardware:
            limits = {"low": {"value": -500}, "high": {"value": 500}}
            grid.client.connector.set_and_publish(
                MessageEndpoints.device_limits("samx"), DeviceMessage(signals=limits)
            )
        else:
            grid.client.callbacks.run(
                EventType.DEVICE_UPDATE, "update", {"samx": {"deviceConfig": {"limits": []}}}
            )
        qtbot.waitUntil(lambda: box.motor.high == 500)
        assert box.card.target.text() == "400"
        assert box.card.target.setpoint() == 400
        assert "500.000" in box.card.bar.toolTip()
        assert box.card.step.maximum() == 1000
        assert box.card.step.value() == 0.5


@pytest.mark.parametrize(
    "attribute, key, word",
    [("enabled", "enabled", "Disabled"), ("read_only", "readOnly", "Read-only")],
)
def test_box_of_a_device_that_takes_no_moves(grid, qtbot, attribute, key, word):
    box = _box(grid, "samy")
    line = box.line
    controls = [line.target, line.step, line.left, line.right]
    value = attribute == "read_only"
    with mock.patch.object(type(box.motor.device), attribute, value, create=True):
        grid.client.callbacks.run(EventType.DEVICE_UPDATE, "update", {"samy": {key: value}})
        qtbot.waitUntil(lambda: line.target.placeholderText() == word)
        assert not any(control.isEnabled() for control in controls)
        assert line.stop.isEnabled()
        bar = box.card.bar
        marker = QPoint(round(4 + box.motor.fraction() * (bar.width() - 8)), 8)
        assert bar.grab().toImage().pixelColor(marker).saturation() < 40  # grey, not idle green
    grid.client.callbacks.run(EventType.DEVICE_UPDATE, "update", {"samy": {key: not value}})
    qtbot.waitUntil(lambda: all(control.isEnabled() for control in controls))
    assert line.target.placeholderText() == "Go to…"


def test_reason_in_a_field_that_is_off_follows_the_theme(grid):
    field = _box(grid, "samy").card.target
    group, role = QPalette.ColorGroup, QPalette.ColorRole.PlaceholderText
    colors = []
    for theme in ("light", "dark"):
        apply_theme(theme)
        colors.append(field.palette().color(group.Disabled, role).rgba())
        assert colors[-1] == field.palette().color(group.Active, role).rgba()
    assert colors[0] != colors[1]


def test_box_of_a_device_that_left_the_session(grid, qtbot):
    box = _box(grid, "samy")
    devices = grid.client.device_manager.devices
    device = devices.pop("samy")
    try:
        grid.client.callbacks.run(EventType.DEVICE_UPDATE, "remove", {"samy": {}})
        qtbot.waitUntil(lambda: box.card.target.placeholderText() == "Not loaded")
        assert not box.card.target.isEnabled()
        assert box.card.readback.text() == "1.000"
    finally:
        devices["samy"] = device
    grid.client.callbacks.run(EventType.DEVICE_UPDATE, "add", {"samy": {}})
    qtbot.waitUntil(box.card.target.isEnabled)


def test_disabled_device_is_not_offered(grid, qtbot):
    device = grid.dev["samz"]
    offered = lambda: grid.header.add.findText("samz") >= 0
    assert offered()
    for enabled in (False, True):
        with mock.patch.object(device, "_enabled", enabled):
            grid.client.callbacks.run(
                EventType.DEVICE_UPDATE, "update", {"samz": {"enabled": enabled}}
            )
            qtbot.waitUntil(lambda e=enabled: offered() is e)


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_controls_of_a_row_have_one_height(grid, qtbot, theme):
    apply_theme(theme)
    grid.layout_mode = "list"
    line = _box(grid, "samx").line
    controls = [line.target, line.left, line.step, line.right, line.stop]
    qtbot.waitUntil(lambda: len({(c.y(), c.height()) for c in controls}) == 1)
    assert line.rect().contains(line.target.geometry())


def test_requested_target_clears_when_the_move_ends(grid, qtbot):
    model = _box(grid, "samy").motor
    with mock.patch.object(grid.client.scans, "mv"):
        model.move_to(3.0)
    _publish(grid.client, "samy", 2.0, setpoint=3.0, moving=1)
    qtbot.waitUntil(lambda: model.moving)
    _publish(grid.client, "samy", 3.0, setpoint=3.0, moving=0)
    qtbot.waitUntil(lambda: not model.moving and model.target is None)


def test_many_positioners_reflow_and_collapse_to_lines(grid, qtbot):
    grid.set_positioners(["samx", "samy", "samz", "aptrx"])
    grid.resize(820, 560)
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {"card"})
    sizes = {b.size().toTuple() for b in grid.body.boxes}
    assert len(sizes) == 1  # the boxes size together
    grid.resize(700, 200)
    qtbot.waitUntil(lambda: {b.mode for b in grid.body.boxes} == {"line"})


def test_single_positioner_uses_the_box_rules(grid, qtbot):
    grid.set_positioners(["samx"])
    grid.resize(600, 48)
    qtbot.waitUntil(lambda: grid.body.header_hidden)
    assert not grid.header.isVisible()
    assert _box(grid, "samx").mode == "line"
    grid.resize(420, 380)
    qtbot.waitUntil(lambda: not grid.body.header_hidden)
    assert _box(grid, "samx").mode == "card"
    assert not grid.header.stop.isVisible()  # one box: its own Stop is enough


def test_cleanup_closes_all_subscriptions(qtbot, mocked_client):
    widget = create_widget(qtbot, PositionerGrid, positioners=["samx"], client=mocked_client)
    model = widget.body.boxes[0].motor
    widget.cleanup()
    assert model._subscription is None


def test_device_editor_closes_when_the_focus_leaves(grid, qtbot):
    grid.activateWindow()
    box = _box(grid, "samx")
    box.request_change_device()
    editor = box._editor
    qtbot.waitUntil(editor.hasFocus)
    qtbot.keyClicks(editor.lineEdit(), "sam")  # typing keeps it open
    assert box._editor is editor
    editor.completer().popup().hide()
    grid.header.layout_choice.setFocus()
    qtbot.waitUntil(lambda: box._editor is None)
    assert grid.positioners() == ["samx", "samy"]


def test_hidden_toolbar_moves_its_actions_to_the_boxes(grid, qtbot):
    assert grid.enable_toolbar
    box = _box(grid, "samx")
    assert not box.can_add() and not box.can_set_layout()
    grid.enable_toolbar = False
    assert not grid.enable_toolbar
    assert not grid.header.isVisible()
    assert box.can_add() and box.can_set_layout()
    for names in (["samx"], ["samx", "samy", "samz"]):  # it stays hidden, whatever the grid shows
        grid.set_positioners(names)
        grid.resize(420, 500)
        grid.resize(760, 520)
        assert not grid.header.isVisible()
    grid.enable_toolbar = True
    assert grid.header.isVisible()
    assert not _box(grid, "samx").can_add()


def test_last_box_stays_without_the_toolbar(grid):
    grid.enable_toolbar = False
    assert _box(grid, "samx").can_remove()
    grid.remove_positioner("samy")
    assert not _box(grid, "samx").can_remove()
    grid.enable_toolbar = True
    assert _box(grid, "samx").can_remove()


def test_saved_list_keeps_the_devices_of_the_session(grid):
    grid.devices_list = "samz no_such_device samx"
    assert grid.devices_list == "samz samx"


def test_model_follows_the_declared_signal_names(qtbot, mocked_client, monkeypatch):
    signals = {
        "readback": {"obj_name": "samx", "kind_str": "hinted"},
        "target_alias": {"component_name": "setpoint", "obj_name": "target", "kind_str": "normal"},
        "moving_alias": {
            "component_name": "motor_is_moving",
            "obj_name": "flag",
            "kind_str": "normal",
        },
    }
    monkeypatch.setitem(mocked_client.device_manager.devices["samx"]._info, "signals", signals)
    grid = create_widget(qtbot, PositionerGrid, positioners="samx", client=mocked_client)
    mocked_client.connector.set_and_publish(
        MessageEndpoints.device_readback("samx"),
        DeviceMessage(
            signals={"samx": {"value": 1.0}, "target": {"value": 7.0}, "flag": {"value": True}}
        ),
    )
    model = grid.body.boxes[0].motor
    # the values may reach the model in separate updates
    qtbot.waitUntil(lambda: model.moving and (model.value, model.target) == (1.0, 7.0))


@pytest.mark.parametrize(
    "typed, shown, target",
    [("1,5", "1.5", 1.5), ("0,25", "0.25", 0.25), ("-3,5", "-3.5", -3.5), ("1,500", "1.500", 1.5)],
)
def test_comma_in_the_target_field_is_the_decimal_point(grid, qtbot, typed, shown, target):
    box = _box(grid, "samy")
    with mock.patch.object(grid.client.scans, "mv") as mv:
        qtbot.keyClicks(box.line.target, typed)
        assert box.line.target.text() == shown  # what is shown is where the motor goes
        qtbot.keyClick(box.line.target, Qt.Key.Key_Return)
    mv.assert_called_once_with(box.motor.device, target, relative=False)


def test_target_field_keeps_one_validator(grid, qtbot):
    target = _box(grid, "samy").line.target
    for _ in range(3):
        target._bind()
    qtbot.waitUntil(lambda: len(target.findChildren(PositionValidator)) == 1)


def test_enter_on_part_of_a_name_adds_the_only_match(grid, qtbot):
    edit = grid.header.add.lineEdit()
    qtbot.keyClicks(edit, "sam")  # samz, but samx and samy match too while they are offered
    grid.remove_positioner("samx")
    qtbot.keyClick(edit, Qt.Key.Key_Return)
    assert grid.positioners() == ["samy"]
    edit.clear()
    qtbot.keyClicks(edit, "amz")
    qtbot.keyClick(edit, Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: grid.positioners() == ["samy", "samz"])
    qtbot.waitUntil(lambda: edit.text() == "")


def test_cards_of_the_automatic_layout_share_one_form(grid, qtbot, monkeypatch):
    name = "positioner_with_a_long_name"
    monkeypatch.setitem(grid.client.device_manager.devices, name, FakePositioner(name))
    grid.set_positioners(["samx", "samy", "samz", name])
    for width in range(400, 1300, 60):
        grid.resize(width, 520)
        forms = {box.mode for box in grid.body.boxes}
        assert len(forms) == 1, f"{width} px: {forms}"
    grid.layout_mode = "boxes"
    grid.resize(1000, 520)  # held as cards: each as wide as the longest name needs
    needed = max(box.card_min().width() for box in grid.body.boxes)
    assert {box.width() >= needed for box in grid.body.boxes} == {True}


def test_boxes_keep_clear_of_the_scroll_bar(grid, qtbot):
    grid.set_positioners(["samx", "samy", "samz"])
    grid.layout_mode = "boxes"
    grid.resize(520, 200)  # too short for a card: the boxes scroll
    bar = grid.area.verticalScrollBar()
    qtbot.waitUntil(bar.isVisible)
    viewport = grid.area.viewport()
    qtbot.waitUntil(lambda: viewport.width() < grid.area.width())
    qtbot.waitUntil(
        lambda: max(box.geometry().right() for box in grid.body.boxes) < viewport.width()
    )
    grid.resize(520, 900)  # the bar leaves: the boxes take its width back
    qtbot.waitUntil(lambda: not bar.isVisible())
    qtbot.waitUntil(
        lambda: max(box.geometry().right() for box in grid.body.boxes) == viewport.width() - 1
    )


@pytest.mark.parametrize("layout", ["list", "chips"])
def test_device_editor_takes_the_row_up_to_stop(grid, qtbot, layout):
    grid.layout_mode = layout
    box = _box(grid, "samx")
    row = {"list": box.line, "chips": box.chip}[layout]
    qtbot.waitUntil(row.isVisible)
    box.request_change_device()
    cover = box._editor_cover.geometry()
    replaced = [
        part
        for part in row.findChildren(QWidget)
        if part.isVisibleTo(row)
        and part.geometry().right() < row.stop.geometry().left()
        # of a chip only the row of the name; its position bar below stays
        and part.geometry().top() <= row.stop.geometry().bottom()
    ]
    assert any(isinstance(part, NameLabel) for part in replaced)
    assert all(cover.contains(part.geometry()) for part in replaced)
    assert cover.right() < row.stop.geometry().left()  # Stop stays in reach
    assert cover.contains(box._editor.geometry().translated(cover.topLeft()))
    qtbot.keyClick(box._editor, Qt.Key.Key_Escape)
    qtbot.waitUntil(lambda: not box.findChildren(PositionerCombo))
    assert box._editor_cover is None


def test_list_units_are_as_wide_as_the_longest(grid, qtbot, monkeypatch):
    units = {"samx": "counts", "samy": "mm", "samz": ""}
    monkeypatch.setattr(FakePositioner, "egu", lambda self: units[self.name], raising=False)
    grid.set_positioners([])
    grid.set_positioners(["samx", "samy", "samz"])
    grid.layout_mode = "list"
    grid.resize(1000, 400)
    lines = [box.line for box in grid.body.boxes]
    qtbot.waitUntil(lambda: all(line.isVisible() for line in lines))
    needed = lines[0].units.fontMetrics().horizontalAdvance("counts")
    assert {line.units.width() for line in lines} == {needed + 2}
    # a row without units keeps the column, so that the bars start in line
    assert {line.units.isVisible() for line in lines} == {True}
    assert len({line.bar.x() for line in lines}) == 1


def test_chip_popup_is_one_and_gone_when_closed(grid, qtbot):
    grid.layout_mode = "chips"
    chip = _box(grid, "samx").chip
    qtbot.waitUntil(chip.isVisible)
    for _ in range(3):
        qtbot.mouseDClick(chip, Qt.MouseButton.LeftButton)
        _delete_closed_widgets()
        assert len(chip.findChildren(ChipPopup)) == 1
    popup = chip._popup
    assert popup.isVisible()
    assert grid.screen().availableGeometry().contains(popup.geometry())
    popup.close()
    _delete_closed_widgets()
    assert not shiboken6.isValid(popup)


def test_change_device_from_the_chip_popup_opens_the_editor_on_the_chip(grid, qtbot):
    grid.layout_mode = "chips"
    box = _box(grid, "samx")
    qtbot.waitUntil(box.chip.isVisible)
    qtbot.mouseDClick(box.chip, Qt.MouseButton.LeftButton)
    popup = box.chip._popup
    menu = popup.findChild(MenuButton).build_menu()
    next(action for action in menu.actions() if action.text() == "Change device…").trigger()
    qtbot.waitUntil(lambda: box._editor is not None)
    assert not shiboken6.isValid(popup) or not popup.isVisible()  # it would lie over the editor
    qtbot.waitUntil(box._editor.hasFocus)
    qtbot.keyClicks(box._editor.lineEdit(), "samz")
    qtbot.keyClick(box._editor.lineEdit(), Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: grid.positioners() == ["samz", "samy"])


def test_add_list_follows_the_session(grid, qtbot, monkeypatch):
    offered = lambda: [grid.header.add.itemText(i) for i in range(grid.header.add.count())]
    assert "new_positioner" not in offered()
    monkeypatch.setitem(
        grid.client.device_manager.devices, "new_positioner", FakePositioner("new_positioner")
    )
    with ThreadPoolExecutor(max_workers=1) as executor:  # the client calls from its own thread
        run = grid.client.callbacks.run
        executor.submit(run, EventType.DEVICE_UPDATE, "reload", {}).result(timeout=5)
    qtbot.waitUntil(lambda: "new_positioner" in offered())


def test_cleanup_stops_following_the_session(qtbot, mocked_client):
    widget = create_widget(qtbot, PositionerGrid, positioners=["samx"], client=mocked_client)
    callback_id = widget._watcher._callback_id
    assert callback_id in mocked_client.callbacks.callbacks
    widget.cleanup()
    assert callback_id not in mocked_client.callbacks.callbacks
    mocked_client.callbacks.run(EventType.DEVICE_UPDATE, "reload", {})  # nothing left to call


@pytest.mark.parametrize("layout", ["boxes", "list", "chips"])
def test_right_click_opens_the_menu_of_the_box(grid, qtbot, layout):
    grid.layout_mode = layout
    box = _box(grid, "samy")
    position = box.rect().center()
    event = QContextMenuEvent(QContextMenuEvent.Reason.Mouse, position, box.mapToGlobal(position))
    QApplication.sendEvent(box, event)
    menu = next(menu for menu in box.findChildren(QMenu) if menu.isVisible())
    texts = [action.text() for action in menu.actions()]
    menu.close()
    assert "Change device…" in texts
    assert ("All controls…" in texts) == (layout == "chips")


def test_chip_menu_opens_the_full_box(grid, qtbot):
    grid.layout_mode = "chips"
    chip = _box(grid, "samy").chip
    menu = _box(grid, "samy").build_menu()
    next(action for action in menu.actions() if action.text() == "All controls…").trigger()
    menu.close()
    qtbot.waitUntil(lambda: chip.findChild(ChipPopup) is not None)
    chip.close_popup()
    _delete_closed_widgets()


def test_limits_are_not_read_again_with_every_position(grid, qtbot):
    motor = _box(grid, "samx").motor
    with mock.patch.object(FakePositioner, "limits", new_callable=mock.PropertyMock) as limits:
        _publish(grid.client, "samx", 1.5, setpoint=1.5, moving=0)
        qtbot.waitUntil(lambda: motor.value == 1.5)
    limits.assert_not_called()


def test_limits_of_an_offered_positioner_are_its_tooltip(grid):
    combo = grid.header.add
    with mock.patch.object(
        FakePositioner, "limits", new_callable=mock.PropertyMock, return_value=[-8, 8]
    ) as limits:
        combo.set_entries(grid.body.candidates())
        limits.assert_not_called()  # read for the entry pointed at, not for every one offered
        index = combo.findText("samz")
        assert combo.itemData(index, Qt.ItemDataRole.ToolTipRole).startswith("-8 … 8")
    limits.assert_called_once()


def test_box_menu_and_tooltip_do_not_read_the_devices(grid, qtbot):
    box = _box(grid, "samx")
    with mock.patch.object(grid.body, "describe") as describe:
        menu = box.findChild(MenuButton).build_menu()
        assert box.can_change_device() and box.can_remove()
        menu.close()
    describe.assert_not_called()


def test_removed_box_takes_its_model_along(grid, qtbot):
    model = _box(grid, "samy").motor
    grid.remove_positioner("samy")
    qtbot.waitUntil(lambda: not shiboken6.isValid(model))


def test_cleanup_stops_the_timers_of_a_moving_positioner(grid, qtbot):
    model = _box(grid, "samy").motor
    with mock.patch.object(grid.client.scans, "mv"):
        model.move_to(3.0)
    _publish(grid.client, "samy", 1.5, setpoint=3.0, moving=1)
    qtbot.waitUntil(lambda: model.moving)
    dots = [dot for dot in grid.findChildren(StatusDot) if dot.motor is model]
    assert dots and all(dot._timer.isActive() for dot in dots)
    assert model._request_timer.isActive()
    grid.cleanup()
    assert not model._request_timer.isActive()
    assert not any(dot._timer.isActive() for dot in grid.findChildren(StatusDot))
