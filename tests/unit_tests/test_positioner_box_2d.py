from concurrent.futures import ThreadPoolExecutor
from unittest import mock

import pytest
from bec_lib.callback_handler import EventType
from bec_lib.endpoints import MessageEndpoints
from bec_lib.messages import DeviceMessage, VariableMessage
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QBoxLayout

from bec_widgets.tests.client_mocks import mocked_client  # pylint: disable=unused-import
from bec_widgets.tests.fake_devices import FakePositioner
from bec_widgets.widgets.control.device_control.positioner_box import PositionerBox2D
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_grid import MARGIN

from .conftest import create_widget

AXES = [("horizontal", "samx"), ("vertical", "samy")]


def _publish(client, name, value):
    client.connector.set_and_publish(
        MessageEndpoints.device_readback(name), DeviceMessage(signals={name: {"value": value}})
    )


@pytest.fixture
def box_2d(qtbot, mocked_client):
    for name in ("samx", "samy", "samz"):
        _publish(mocked_client, name, 3.0)
    widget = create_widget(
        qtbot, PositionerBox2D, device_hor="samx", device_ver="samy", client=mocked_client
    )
    widget.resize(400, 420)
    widget.show()
    qtbot.waitExposed(widget)
    qtbot.waitUntil(lambda: all(m.value is not None for m in widget._motors.values()))
    yield widget


def _buttons_enabled(widget, axis) -> set[bool]:
    return {button.isEnabled() for button in widget._buttons[axis].values()}


def test_shows_both_positioners(box_2d):
    assert (box_2d.device_hor, box_2d.device_ver) == ("samx", "samy")
    for axis, name in AXES:
        box = box_2d._boxes[axis]
        precision = box_2d.dev[name].precision
        assert box.name.text() == name
        assert box.readback.text() == f"{3.0:.{precision}f}"
        assert box.step.value() == pytest.approx(10**-precision * 10)


@pytest.mark.parametrize("axis, name", AXES)
@pytest.mark.parametrize(
    "button, distance",
    [
        ("step_increase", 0.5),
        ("step_decrease", -0.5),
        ("tweak_increase", 0.05),
        ("tweak_decrease", -0.05),
    ],
)
def test_pad_moves_one_axis(box_2d, qtbot, axis, name, button, distance):
    box_2d.step_size_hor = box_2d.step_size_ver = 0.5
    with mock.patch.object(box_2d.scans, "mv") as mv:
        qtbot.mouseClick(box_2d._buttons[axis][button], Qt.MouseButton.LeftButton)
    mv.assert_called_once_with(box_2d.dev[name], pytest.approx(distance), relative=True)


@pytest.mark.parametrize("axis, name", AXES)
def test_pad_buttons_stop_at_the_limits(box_2d, axis, name):
    motor = box_2d._motors[axis]
    buttons = box_2d._buttons[axis]
    with mock.patch.object(motor.device, "_limits", (0.0, 3.5)):
        motor._refresh_config()
        motor.step = 2.0
        enabled = {key for key, button in buttons.items() if button.isEnabled()}
        assert enabled == {"step_decrease", "tweak_decrease", "tweak_increase"}
        assert buttons["tweak_increase"].toolTip() == "+0.2"
        assert buttons["step_increase"].toolTip() == "Limit at 3.500"


@pytest.mark.parametrize("axis, name", AXES)
def test_typed_target_moves_the_axis(box_2d, qtbot, axis, name):
    target = box_2d._boxes[axis].target
    with mock.patch.object(box_2d.scans, "mv") as mv:
        qtbot.keyClicks(target, "5")
        qtbot.keyClick(target, Qt.Key.Key_Return)
    mv.assert_called_once_with(box_2d.dev[name], 5.0, relative=False)


def test_stop_stops_both_and_leaves_the_queue_alone(box_2d, qtbot):
    with mock.patch.object(box_2d.client.connector, "send") as send:
        qtbot.mouseClick(box_2d.stop_button, Qt.MouseButton.LeftButton)
    send.assert_called_once_with(
        MessageEndpoints.stop_devices(), VariableMessage(value=["samx", "samy"])
    )


@pytest.mark.parametrize("axis, name", AXES)
def test_disabled_controls_stay_disabled_for_another_device(box_2d, axis, name):
    prop = f"enable_controls_{axis[:3]}"
    assert getattr(box_2d, prop) is True
    assert _buttons_enabled(box_2d, axis) == {True}
    setattr(box_2d, prop, False)
    assert getattr(box_2d, prop) is False
    assert _buttons_enabled(box_2d, axis) == {False}
    getattr(box_2d, f"set_positioner_{axis[:3]}")("samz")
    assert _buttons_enabled(box_2d, axis) == {False}
    setattr(box_2d, prop, True)
    assert _buttons_enabled(box_2d, axis) == {True}


def test_axes_update_independently(box_2d, qtbot):
    hor, ver = [], []
    box_2d.position_update_hor.connect(hor.append)
    box_2d.position_update_ver.connect(ver.append)
    _publish(box_2d.client, "samx", 6.0)
    qtbot.waitUntil(lambda: 6.0 in hor)
    assert box_2d._boxes["horizontal"].readback.text() == "6.000"
    assert box_2d._boxes["vertical"].readback.text() == "3.000"
    assert 6.0 not in ver


def test_clearing_one_axis_keeps_the_other(box_2d):
    horizontal, vertical = (box_2d._motors[axis]._subscription for axis, _ in AXES)
    box_2d.device_hor = ""
    assert horizontal.closed and not vertical.closed
    assert _buttons_enabled(box_2d, "horizontal") == {False}
    assert _buttons_enabled(box_2d, "vertical") == {True}
    assert not box_2d._boxes["horizontal"].target.isEnabled()
    assert box_2d._boxes["horizontal"].combo.isVisible()
    assert box_2d.stop_button.isEnabled()
    box_2d.device_ver = ""
    assert not box_2d.stop_button.isEnabled()


def test_a_device_cannot_be_on_both_axes(box_2d):
    changes = mock.Mock()
    box_2d.device_changed_hor.connect(changes)
    box_2d.device_hor = "samy"
    box_2d.device_hor = "no_such_device"
    box_2d.device_hor = "bpm4i"  # a signal, not a positioner
    assert box_2d.device_hor == "samx"
    changes.assert_not_called()
    box_2d.set_positioner_hor(box_2d.dev["samz"])
    changes.assert_called_once_with("samx", "samz")


def test_device_is_changed_in_the_box(box_2d, qtbot):
    box = box_2d._boxes["horizontal"]
    qtbot.mouseClick(box.change, Qt.MouseButton.LeftButton)
    assert box.combo.isVisible() and not box.name.isVisible()
    offered = {box.combo.itemText(i) for i in range(box.combo.count())}
    assert "samz" in offered and not offered & {"samx", "samy", "bpm4i"}
    qtbot.keyClicks(box.combo.lineEdit(), "samz")
    qtbot.keyClick(box.combo.lineEdit(), Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: box_2d.device_hor == "samz")
    assert box.name.text() == "samz" and not box.combo.isVisible()


def test_double_click_on_the_name_opens_the_selection(box_2d, qtbot):
    box = box_2d._boxes["vertical"]
    qtbot.mouseDClick(box.name, Qt.MouseButton.LeftButton)
    assert box.combo.isVisible() and not box.name.isVisible()
    box_2d.hide_device_selection = True
    qtbot.mouseDClick(box.name, Qt.MouseButton.LeftButton)
    assert box.name.isVisible() and not box.combo.isVisible()


def test_boxes_keep_clear_of_the_edges(box_2d):
    inner = box_2d.rect().adjusted(MARGIN, MARGIN, -MARGIN, -MARGIN)
    for box in box_2d._boxes.values():
        assert inner.contains(box.rect().translated(box.mapTo(box_2d, box.rect().topLeft())))


def test_readback_grows_with_the_box(box_2d, qtbot):
    readback = box_2d._boxes["horizontal"].readback
    box_2d.resize(300, 420)
    qtbot.wait(50)
    small = readback.font().pointSizeF()
    box_2d.resize(460, 700)
    qtbot.waitUntil(lambda: readback.font().pointSizeF() > small + 4)
    assert readback.fontMetrics().horizontalAdvance(readback.text()) < readback.width()


def test_escape_keeps_the_device(box_2d, qtbot):
    box = box_2d._boxes["vertical"]
    qtbot.mouseClick(box.change, Qt.MouseButton.LeftButton)
    qtbot.keyClick(box.combo, Qt.Key.Key_Escape)
    assert box_2d.device_ver == "samy"
    assert box.name.isVisible() and not box.combo.isVisible()


def test_device_selection_can_be_hidden(box_2d):
    box_2d.hide_device_selection = True
    box_2d.device_hor = ""
    for box in box_2d._boxes.values():
        assert not box.change.isVisible() and not box.combo.isVisible()
        assert box.name.isVisible()
    box_2d.show_device_selection(True)
    assert box_2d._boxes["horizontal"].combo.isVisible()
    assert box_2d._boxes["vertical"].change.isVisible()


def test_device_boxes_can_be_hidden(box_2d):
    box_2d.hide_device_boxes = True
    assert not any(box.isVisible() for box in box_2d._boxes.values())
    assert all(box.bar.isVisible() for box in box_2d._boxes.values())
    box_2d.hide_device_boxes = False
    assert all(box.isVisible() for box in box_2d._boxes.values())


def test_hidden_parts_stay_hidden_for_another_device(box_2d):
    """A plugin widget hides parts of an axis once, before the devices are set."""
    parts = box_2d._device_ui_components_hv("horizontal")
    for name in ("spinner", "position_indicator", "stop"):
        parts[name].hide()
    parts["step_size"].setValue(1)
    box_2d.set_positioner_hor("samz")
    after = box_2d._device_ui_components_hv("horizontal")
    assert after == parts
    assert not any(after[name].isVisible() for name in ("spinner", "position_indicator", "stop"))
    with pytest.raises(ValueError):
        box_2d._device_ui_components_hv("diagonal")


def test_boxes_move_next_to_the_pad_in_a_wide_slot(box_2d, qtbot):
    assert box_2d._outer.direction() == QBoxLayout.Direction.TopToBottom
    box_2d.resize(900, 420)
    qtbot.waitUntil(lambda: box_2d._outer.direction() == QBoxLayout.Direction.LeftToRight)
    assert box_2d._box_layout.direction() == QBoxLayout.Direction.TopToBottom


def test_cleanup_closes_the_subscriptions(box_2d):
    subscriptions = [motor._subscription for motor in box_2d._motors.values()]
    box_2d.close()
    assert all(subscription.closed for subscription in subscriptions)


def test_choices_follow_the_session(box_2d, qtbot, monkeypatch):
    combo = box_2d._boxes["horizontal"].combo
    offered = lambda: [combo.itemText(i) for i in range(combo.count())]
    assert "new_positioner" not in offered()
    monkeypatch.setitem(
        box_2d.client.device_manager.devices, "new_positioner", FakePositioner("new_positioner")
    )
    with ThreadPoolExecutor(max_workers=1) as executor:  # the client calls from its own thread
        run = box_2d.client.callbacks.run
        executor.submit(run, EventType.DEVICE_UPDATE, "reload", {}).result(timeout=5)
    qtbot.waitUntil(lambda: "new_positioner" in offered())


def test_cleanup_stops_following_the_session(qtbot, mocked_client):
    widget = create_widget(qtbot, PositionerBox2D, client=mocked_client)
    callback_id = widget._watcher._callback_id
    assert callback_id in mocked_client.callbacks.callbacks
    widget.cleanup()
    assert callback_id not in mocked_client.callbacks.callbacks
