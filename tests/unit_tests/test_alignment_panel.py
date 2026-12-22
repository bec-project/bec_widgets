from unittest.mock import MagicMock

from bec_lib.endpoints import MessageEndpoints
from bec_lib.messages import DeviceMessage
from qtpy.QtCore import Qt

from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.widgets.control.device_control.positioner_grid.parts import PositionerCombo
from bec_widgets.widgets.plots.waveform.utils.alignment_panel import WaveformAlignmentPanel

from .conftest import create_widget


def test_alignment_panel_forwards_position(qtbot, mocked_client):
    panel = create_widget(qtbot, WaveformAlignmentPanel, client=mocked_client)

    position_callback = MagicMock()
    panel.position_readback_changed.connect(position_callback)
    panel.motor.position_update.emit(1.25)

    position_callback.assert_called_once_with(1.25)


def test_alignment_panel_emits_only_center_fit_actions(qtbot, mocked_client):
    panel = create_widget(qtbot, WaveformAlignmentPanel, client=mocked_client)

    fit_center_callback = MagicMock()
    panel.fit_center_requested.connect(fit_center_callback)

    panel.fit_dialog.move_action.emit(("sigma", 0.5))
    fit_center_callback.assert_not_called()

    panel.fit_dialog.move_action.emit(("center", 2.5))
    fit_center_callback.assert_called_once_with(2.5)


def test_alignment_panel_clear_closes_positioner_subscription(qtbot, mocked_client):
    panel = create_widget(qtbot, WaveformAlignmentPanel, client=mocked_client)
    panel.set_positioner_device("samx")
    subscription = panel.motor._subscription
    assert panel.positioner.target.isEnabled()
    panel.set_positioner_device(None)
    assert panel.motor.name == ""
    assert subscription.closed
    assert panel.motor._subscription is None
    assert panel.positioner.readback.text() == "–"
    assert not panel.positioner.target.isEnabled()


def test_alignment_panel_name_does_not_change_the_device(qtbot, mocked_client):
    panel = create_widget(qtbot, WaveformAlignmentPanel, client=mocked_client)
    panel.set_positioner_device("samx")
    panel.show()
    qtbot.waitExposed(panel)
    qtbot.mouseDClick(panel.positioner.name, Qt.MouseButton.LeftButton)
    assert panel.motor.name == "samx"
    assert not panel.findChildren(PositionerCombo)


def test_alignment_panel_reports_the_position_of_a_new_device(qtbot, mocked_client):
    panel = create_widget(qtbot, WaveformAlignmentPanel, client=mocked_client)
    positions = []
    panel.position_readback_changed.connect(positions.append)
    for name, value in (("samx", 1.5), ("samy", 2.5)):
        mocked_client.connector.set_and_publish(
            MessageEndpoints.device_readback(name), DeviceMessage(signals={name: {"value": value}})
        )
        panel.set_positioner_device(name)
        qtbot.waitUntil(lambda: value in positions)
    panel.force_positioner_readback()
    assert positions[-1] == 2.5
    panel.cleanup()
    assert panel.motor._subscription is None
