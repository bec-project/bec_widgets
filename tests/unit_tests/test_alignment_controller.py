from unittest.mock import MagicMock, patch

import numpy as np
import pyqtgraph as pg

from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.widgets.plots.waveform.utils.alignment_controller import (
    AlignmentContext,
    WaveformAlignmentController,
)
from bec_widgets.widgets.plots.waveform.utils.alignment_panel import WaveformAlignmentPanel

from .conftest import create_widget
from .test_waveform import make_alignment_fit_summary


def create_alignment_controller(qtbot, mocked_client):
    plot_widget = pg.PlotWidget()
    qtbot.addWidget(plot_widget)
    panel = create_widget(qtbot, WaveformAlignmentPanel, client=mocked_client)
    controller = WaveformAlignmentController(plot_widget.plotItem, panel, parent=plot_widget)
    return plot_widget, panel, controller


def test_alignment_controller_shows_marker_only_when_visible(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)

    controller.update_context(AlignmentContext(visible=False, positioner_name="samx", precision=3))
    panel.position_readback_changed.emit(1.0)
    controller.update_position(4.2)
    assert controller.marker_line is None

    controller.update_context(AlignmentContext(visible=True, positioner_name="samx", precision=3))
    panel.position_readback_changed.emit(4.2)

    assert controller.marker_line is not None
    assert np.isclose(controller.marker_line.value(), 4.2)

    controller.update_context(AlignmentContext(visible=False, positioner_name="samx"))
    assert controller.marker_line is None


def test_alignment_controller_emits_move_request_for_fit_center(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)

    move_callback = MagicMock()
    controller.move_absolute_requested.connect(move_callback)

    controller.update_context(AlignmentContext(visible=True, positioner_name="samx", precision=3))
    panel.position_readback_changed.emit(1.0)
    controller.update_dap_summary(make_alignment_fit_summary(center=2.5), {"curve_id": "fit"})

    assert panel.fit_dialog.action_buttons["center"].isEnabled() is True
    panel.fit_dialog.action_buttons["center"].click()

    move_callback.assert_called_once_with(2.5)


def test_alignment_controller_requests_autoscale_for_marker(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)

    autoscale_callback = MagicMock()
    controller.autoscale_requested.connect(autoscale_callback)

    controller.update_context(AlignmentContext(visible=True, positioner_name="samx", precision=3))
    panel.position_readback_changed.emit(1.0)

    assert autoscale_callback.call_count >= 1


def test_alignment_controller_removes_deleted_dap_curve(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)

    controller.update_context(AlignmentContext(visible=True, positioner_name="samx", precision=3))
    panel.position_readback_changed.emit(1.0)
    controller.update_dap_summary(make_alignment_fit_summary(center=1.5), {"curve_id": "fit"})

    assert "fit" in panel.fit_dialog.summary_data

    controller.remove_dap_curve("fit")

    assert "fit" not in panel.fit_dialog.summary_data
    assert panel.fit_dialog.fit_curve_id is None
    assert panel.fit_dialog.enable_actions is False


def test_alignment_marker_waits_for_readback_after_device_change(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)
    controller.update_context(AlignmentContext(visible=True, positioner_name="samx"))
    panel.position_readback_changed.emit(2.0)
    assert controller.marker_line.value() == 2.0

    controller.update_context(AlignmentContext(visible=True, positioner_name="samy"))
    assert controller.marker_line is None
    panel.position_readback_changed.emit(4.0)
    assert controller.marker_line.value() == 4.0


def test_target_line_starts_at_the_readback_and_follows_the_device(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)
    controller.update_context(AlignmentContext(visible=True, positioner_name="samx"))
    assert controller.target_line is None

    panel.position_readback_changed.emit(2.0)
    assert controller.target_line.value() == 2.0
    panel.position_readback_changed.emit(3.0)
    assert controller.target_line.value() == 2.0

    controller.update_context(AlignmentContext(visible=True, positioner_name="samy"))
    assert controller.target_line is None
    panel.position_readback_changed.emit(4.0)
    assert controller.target_line.value() == 4.0

    controller.update_context(AlignmentContext(visible=False, positioner_name="samy"))
    assert controller.target_line is None


def test_target_line_follows_new_limits(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)
    controller.update_context(AlignmentContext(visible=True, positioner_name="samx", precision=3))
    panel.position_readback_changed.emit(2.0)
    for limits, value in (((-500, 500), 400.0), ((-3, 3), 3.0), (None, 400.0)):
        with patch.object(panel.motor.device, "_limits", limits):
            panel.motor._refresh_config()
        controller.target_line.setValue(400.0)
        assert controller.target_line.value() == value


def test_dragging_the_target_line_fills_the_target_field(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)
    controller.update_context(AlignmentContext(visible=True, positioner_name="samx"))
    panel.position_readback_changed.emit(1.0)

    controller.target_line.setValue(1.5)
    assert panel.positioner.target.text() == ""
    controller.target_line.sigDragged.emit(controller.target_line)

    assert panel.positioner.target.text() == panel.motor.fmt(1.5)


def test_typing_a_target_moves_the_target_line(qtbot, mocked_client):
    _, panel, controller = create_alignment_controller(qtbot, mocked_client)
    controller.update_context(AlignmentContext(visible=True, positioner_name="samx"))
    panel.position_readback_changed.emit(1.0)

    qtbot.keyClicks(panel.positioner.target, "2.5")

    assert controller.target_line.value() == 2.5
