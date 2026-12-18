from __future__ import annotations

import json
import threading
import time
from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace
from unittest import mock
from unittest.mock import MagicMock

import numpy as np
import pyqtgraph as pg
import pytest
from bec_lib import messages
from bec_lib.data_api import SCAN_GROUP, CorrelationGroup
from bec_lib.data_api.models import SourceData, SubscriptionUpdate
from bec_lib.device import ReadoutPriority
from bec_lib.endpoints import MessageEndpoints
from bec_lib.scan_history import ScanHistory
from bec_lib.scan_items import ScanItem
from pyqtgraph.graphicsItems.DateAxisItem import DateAxisItem
from qtpy.QtCore import QTimer
from qtpy.QtWidgets import QApplication, QCheckBox, QDialog, QDialogButtonBox, QDoubleSpinBox

from bec_widgets.tests.client_mocks import (
    DummyData,
    create_dummy_scan_item,
    dap_plugin_message,
    inject_scan_history,
    mocked_client,
    mocked_client_with_dap,
)
from bec_widgets.tests.fake_devices import FakeDevice
from bec_widgets.tests.utils import fake_data_subscriptions
from bec_widgets.utils import error_popups
from bec_widgets.utils.colors import apply_theme, get_accent_colors
from bec_widgets.widgets.plots.plot_base import UIMode
from bec_widgets.widgets.plots.waveform.curve import DeviceSignal
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_tree import CurveTree
from bec_widgets.widgets.plots.waveform.waveform import (
    DISPLAY_POINT_LIMIT,
    Waveform,
    _decimate_envelope,
    _visible_slice,
)
from bec_widgets.widgets.services.hdf5_viewer.history_picker import HistoryPicker

from .conftest import create_widget

# pylint: disable=unexpected-keyword-arg

##################################################
# Waveform widget base functionality tests
##################################################


def make_alignment_fit_summary(center: float | None = None) -> dict:
    params = []
    if center is not None:
        params.append(["center", center, True, None, -np.inf, np.inf, None, 0.1, {}, 0.0, None])
    params.append(["sigma", 0.5, True, None, 0.0, np.inf, None, 0.1, {}, 1.0, None])
    return {
        "model": "Model(test)",
        "method": "leastsq",
        "chisqr": 1.0,
        "redchi": 1.0,
        "rsquared": 0.99,
        "message": "Fit succeeded.",
        "params": params,
    }


##################################################
# DataAPI test helpers
##################################################


def _fake_bridge_factory(monkeypatch, gated_bytes: int | None = None):
    """
    Patch QtDataSubscription in the waveform module with a lightweight
    stand-in. Returns the list of created bridges (newest last).

    Args:
        gated_bytes(int | None): When given, every bridge created with a
            ``size_limit_bytes`` smaller than this value reports itself as
            size-gated with ``estimated_bytes = gated_bytes`` (mirrors the
            backend gate without any file I/O).
    """
    created = []

    class _FakeBridge:
        def __init__(
            self,
            client,
            sources,
            scan="live",
            owner=None,
            update_rate=10.0,
            size_limit_bytes=None,
            view_limit_bytes=None,
        ):
            self.client = client
            self.view_limit_bytes = view_limit_bytes
            self.view_requests = []
            self.sources = list(sources)
            self.scan = scan
            self.scan_id = None if scan == "live" else scan
            self.healthy = True
            # What the widgets read of a real bridge about its binding.
            self.groups = {}
            self.routes = {}
            self.unbound_sources = []
            self.closed = False
            self.updated = MagicMock()
            self.progress = MagicMock()
            self.size_limit_bytes = size_limit_bytes
            self.update_rate = update_rate
            self.estimated_bytes = gated_bytes
            self.size_gated = (
                gated_bytes is not None
                and size_limit_bytes is not None
                and gated_bytes > size_limit_bytes
            )
            self.confirmed = False

        def confirm_size(self):
            self.confirmed = True
            self.size_gated = False

        def request_view(self, source, start, stop, max_points=4000):
            self.view_requests.append((tuple(source), start, stop, max_points))
            return True

        def close(self):
            self.closed = True

    def factory(
        client,
        sources,
        scan="live",
        owner=None,
        update_rate=10.0,
        size_limit_bytes=None,
        view_limit_bytes=None,
    ):
        bridge = _FakeBridge(
            client, sources, scan, owner, update_rate, size_limit_bytes, view_limit_bytes
        )
        created.append(bridge)
        return bridge

    fake_data_subscriptions(monkeypatch, factory)
    return created


def _monitored_source(device, values, entry=None, timestamps=None, ordinals=None, as_numpy=False):
    entry = entry or device
    ordinals = tuple(range(len(values))) if ordinals is None else tuple(ordinals)
    if timestamps is None:
        timestamps = tuple(float(i) for i in ordinals)
    wrap = (lambda seq: np.asarray(seq)) if as_numpy else tuple
    return SourceData(
        device=device,
        entry=entry,
        kind="monitored",
        ordinals=wrap(ordinals),
        values=wrap(values),
        timestamps=wrap(timestamps),
        complete=True,
    )


def _async_source(
    device,
    values,
    entry=None,
    timestamps=None,
    update_type="add",
    max_shape=(None,),
    kind="async",
    ordinals=None,
    as_numpy=False,
):
    entry = entry or device
    ordinals = tuple(range(len(values))) if ordinals is None else tuple(ordinals)
    if timestamps is None:
        timestamps = tuple(float(i) for i in ordinals)
    wrap = (lambda seq: np.asarray(seq)) if as_numpy else tuple
    return SourceData(
        device=device,
        entry=entry,
        kind=kind,
        ordinals=wrap(ordinals),
        values=wrap(values),
        timestamps=wrap(timestamps),
        complete=True,
        metadata={"async_update_type": update_type, "max_shape": list(max_shape)},
    )


def _make_update(sources, scan_id="dummy", reason="live", group=SCAN_GROUP):
    source_map = {source.key: source for source in sources}
    ordinal_sets = [set(source.ordinals) for source in source_map.values()]
    aligned = tuple(sorted(set.intersection(*ordinal_sets))) if ordinal_sets else ()
    return SubscriptionUpdate(
        scan_id=scan_id,
        reason=reason,
        sources=source_map,
        aligned_ordinals=aligned,
        complete=True,
        metadata={"group": group},
    )


def _deliver_sync(wf, scan_id, with_x=True):
    """What the live binding delivers for the monitored signals of a dummy scan item."""
    sources = [_monitored_source("bpm4i", values=(5, 6, 7), timestamps=(101, 201, 301))]
    if with_x:
        sources.append(_monitored_source("samx", values=(10, 20, 30)))
        sources.append(_monitored_source("samy", values=(5, 10, 15)))
    wf._on_data_update(_make_update(sources, scan_id=str(scan_id)))


def _deliver_async(wf, scan_id, values=(1, 2, 3)):
    """What the live binding delivers for the async signal: one message with one timestamp."""
    source = _async_source("async_device", values=(list(values),), timestamps=(11,))
    wf._on_data_update(_make_update([source], scan_id=str(scan_id)))


def test_waveform_initialization(qtbot, mocked_client):
    """
    Test that a new Waveform widget initializes with the correct defaults.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    assert wf.objectName() == "Waveform"
    # Inherited from PlotBase
    assert wf.title == ""
    assert wf.x_label == ""
    assert wf.y_label == ""
    # No crosshair or FPS monitor by default
    assert wf.crosshair is None
    assert wf.fps_monitor is None
    # No curves initially
    assert len(wf.plot_item.curves) == 0


def test_waveform_with_side_menu(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client, popups=False)

    assert wf.ui_mode == UIMode.SIDE


def test_plot_custom_curve(qtbot, mocked_client):
    """
    Test that calling plot with explicit x and y data creates a custom curve.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    curve = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="custom_curve")
    assert curve is not None
    assert curve.config.source == "custom"
    assert curve.config.label == "custom_curve"
    x_data, y_data = curve.get_data()
    np.testing.assert_array_equal(x_data, np.array([1, 2, 3]))
    np.testing.assert_array_equal(y_data, np.array([4, 5, 6]))


def test_plot_single_arg_input_1d(qtbot, mocked_client):
    """
    Test that when a single 1D numpy array is passed, the curve is created with
    x-data as a generated index.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    data = np.array([10, 20, 30])
    curve = wf.plot(data, label="curve_1d")
    x_data, y_data = curve.get_data()
    np.testing.assert_array_equal(x_data, np.arange(len(data)))
    np.testing.assert_array_equal(y_data, data)


def test_plot_single_arg_input_2d(qtbot, mocked_client):
    """
    Test that when a single 2D numpy array (N x 2) is passed,
    x and y data are extracted from the first and second columns.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    data = np.array([[1, 4], [2, 5], [3, 6]])
    curve = wf.plot(data, label="curve_2d")
    x_data, y_data = curve.get_data()
    np.testing.assert_array_equal(x_data, data[:, 0])
    np.testing.assert_array_equal(y_data, data[:, 1])


def test_update_rate_reaches_bridge(qtbot, mocked_client, monkeypatch):
    """The widget's update_rate reaches the subscription."""
    created = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    assert wf.update_rate == 15.0  # Waveform default (benchmarked)
    wf.plot(arg1="bpm4i")
    assert created, "no data bridge was created"
    assert created[-1].update_rate == 15.0


def test_plot_single_arg_input_sync(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    c1 = wf.plot(arg1="bpm4i")
    c2 = wf.plot(arg1="bpm3a")

    assert c1.config.source == "device"
    assert c2.config.source == "device"
    assert c1.config.signal == DeviceSignal(device="bpm4i", signal="bpm4i", dap=None)
    assert c2.config.signal == DeviceSignal(device="bpm3a", signal="bpm3a", dap=None)

    # Check that the curve is added to the plot
    assert len(wf.plot_item.curves) == 2


def test_plot_single_arg_input_async(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    c1 = wf.plot(arg1="eiger")
    c2 = wf.plot(arg1="async_device")

    assert c1.config.source == "device"
    assert c2.config.source == "device"
    assert c1.config.signal == DeviceSignal(device="eiger", signal="eiger", dap=None)
    assert c2.config.signal == DeviceSignal(device="async_device", signal="async_device", dap=None)

    # Check that the curve is added to the plot
    assert len(wf.plot_item.curves) == 2


def test_curve_access_pattern(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    c1 = wf.plot(arg1="bpm4i")
    c2 = wf.plot(arg1="bpm3a")

    # Check that the curve is added to the plot
    assert len(wf.plot_item.curves) == 2

    # Check that the curve is accessible by label
    assert wf.get_curve("bpm4i-bpm4i") == c1
    assert wf.get_curve("bpm3a-bpm3a") == c2

    # Check that the curve is accessible by index
    assert wf.get_curve(0) == c1
    assert wf.get_curve(1) == c2

    assert wf.curves[0] == c1
    assert wf.curves[1] == c2


def test_find_curve_by_label(qtbot, mocked_client):
    """
    Test the _find_curve_by_label method returns the correct curve or None if not found.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c1 = wf.plot(arg1="bpm4i", label="c1_label")
    c2 = wf.plot(arg1="bpm3a", label="c2_label")

    found = wf._find_curve_by_label("c1_label")
    assert found == c1, "Should return the first curve"
    missing = wf._find_curve_by_label("bogus_label")
    assert missing is None, "Should return None if not found"


def test_set_x_mode(qtbot, mocked_client):
    """
    Test that setting x_mode updates the internal x-axis mode state and switches
    the bottom axis of the plot.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "timestamp"
    assert wf.x_axis_mode["name"] == "timestamp"
    # When x_mode is 'timestamp', the bottom axis should be a DateAxisItem.
    assert isinstance(wf.plot_item.axes["bottom"]["item"], DateAxisItem)

    wf.x_mode = "index"
    # For other modes, the bottom axis becomes the default AxisItem.
    assert isinstance(wf.plot_item.axes["bottom"]["item"], pg.AxisItem)

    wf.x_mode = "samx"
    assert wf.x_axis_mode["name"] == "samx"
    assert isinstance(wf.plot_item.axes["bottom"]["item"], pg.AxisItem)


def test_color_palette_update(qtbot, mocked_client):
    """
    Test that updating the color_palette property changes the color of existing curves.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    curve = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="test_curve")
    original_color = curve.config.color
    # Change to a different valid palette
    wf.color_palette = "magma"
    assert wf.config.color_palette == "magma"
    # After updating the palette, the curve's color should be re-generated.
    assert curve.config.color != original_color


def test_curve_json_property(qtbot, mocked_client):
    """
    Test that the curve_json property returns a JSON string representing
    non-custom curves. Since custom curves are not serialized, if only a custom
    curve is added, an empty list should be returned.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="custom_curve")
    json_str = wf.curve_json
    data = json.loads(json_str)
    assert isinstance(data, list)
    # Only custom curves exist so none should be serialized.
    assert len(data) == 0


def test_remove_curve_waveform(qtbot, mocked_client):
    """
    Test that curves can be removed from the waveform using either their label or index.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="curve1")
    wf.plot(x=[4, 5, 6], y=[7, 8, 9], label="curve2")
    num_before = len(wf.plot_item.curves)
    wf.remove_curve("curve1")
    num_after = len(wf.plot_item.curves)
    assert num_after == num_before - 1

    wf.remove_curve(0)
    assert len(wf.plot_item.curves) == num_after - 1


def test_get_all_data_empty(qtbot, mocked_client):
    """
    Test that get_all_data returns an empty dictionary when no curves have been added.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    all_data = wf.get_all_data()
    assert all_data == {}


def test_get_all_data_dict(qtbot, mocked_client):
    """
    Test that get_all_data returns a dictionary with the expected x and y data for each curve.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="curve1")
    wf.plot(x=[7, 8, 9], y=[10, 11, 12], label="curve2")

    all_data = wf.get_all_data()

    expected = {
        "curve1": {"x": [1, 2, 3], "y": [4, 5, 6]},
        "curve2": {"x": [7, 8, 9], "y": [10, 11, 12]},
    }
    assert all_data == expected


def test_get_all_data_skips_curves_without_data(qtbot, mocked_client):
    """
    Test that get_all_data leaves out curves that hold no data yet instead of failing on them.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="curve1")
    empty = wf.plot(x=[7, 8, 9], y=[10, 11, 12], label="curve2")
    empty.clear_data()

    assert wf.get_all_data() == {"curve1": {"x": [1, 2, 3], "y": [4, 5, 6]}}


def test_curve_json_getter_setter(qtbot, mocked_client):
    """
    Test that the curve_json getter returns a JSON string representing device curves
    and that setting curve_json re-creates the curves.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    # These curves should be in JSON
    wf.plot(arg1="bpm4i")
    wf.plot(arg1="bpm3a")
    # Custom curves should be ignored
    wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="custom_curve")
    wf.plot([1, 2, 3, 4])

    # Get JSON from the getter.
    json_str = wf.curve_json
    curve_configs = json.loads(json_str)
    # Only device curves are serialized; expect two configurations.
    assert isinstance(curve_configs, list)
    assert len(curve_configs) == 2
    labels = [cfg["label"] for cfg in curve_configs]
    assert "bpm4i-bpm4i" in labels
    assert "bpm3a-bpm3a" in labels

    # Clear all curves.
    wf.clear_all()
    assert len(wf.plot_item.curves) == 0

    # Use the JSON setter to re-create the curves.
    wf.curve_json = json_str
    # After setting, the waveform should have two curves.
    assert len(wf.plot_item.curves) == 2
    new_labels = [curve.name() for curve in wf.plot_item.curves]
    for lab in labels:
        assert lab in new_labels


def test_curve_json_setter_ignores_custom(qtbot, mocked_client):
    """
    Test that when curve_json setter is given a JSON string containing a
    curve with source "custom", that curve is not added.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    device_curve_config = {
        "widget_class": "Curve",
        "parent_id": wf.gui_id,
        "label": "device_curve",
        "color": "#ff0000",
        "source": "device",
        "signal": {"device": "bpm4i", "signal": "bpm4i", "dap": None},
    }
    custom_curve_config = {
        "widget_class": "Curve",
        "parent_id": wf.gui_id,
        "label": "custom_curve",
        "color": "#00ff00",
        "source": "custom",
        # No signal for custom curves.
    }
    json_str = json.dumps([device_curve_config, custom_curve_config], indent=2)
    wf.curve_json = json_str
    # Only the device curve should be added.
    curves = wf.plot_item.curves
    assert len(curves) == 1
    assert curves[0].name() == "device_curve"


def test_curve_json_round_trip_keeps_custom_curves(qtbot, mocked_client_with_dap):
    """
    Regression for #1302: custom curves cannot be serialized, so setting curve_json keeps the
    existing ones (same curve, configuration and data) while it replaces the serialized curves,
    including the DAP curves fitted to custom curves.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i")
    custom = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="custom", color="#ff0000", pen_width=2)
    wf.add_dap_curve(device_label="custom", dap_name="GaussianModel", dap_oversample=2)
    custom_config = custom.config.model_dump()
    json_str = wf.curve_json
    assert [cfg["label"] for cfg in json.loads(json_str)] == ["bpm4i-bpm4i", "custom-GaussianModel"]

    wf.curve_json = json_str

    assert custom in wf.curves
    assert custom.config.model_dump() == custom_config
    x_data, y_data = custom.get_data()
    assert list(x_data) == [1, 2, 3]
    assert list(y_data) == [4, 5, 6]
    assert sorted(c.name() for c in wf.curves) == ["bpm4i-bpm4i", "custom", "custom-GaussianModel"]
    assert wf.get_curve("custom-GaussianModel").dap_oversample == 2

    # A JSON without the device curve replaces it, the custom curve stays.
    wf.curve_json = "[]"
    assert wf.curves == [custom]
    assert wf._dap_curves == []


def test_curve_json_rejects_label_of_kept_custom_curve(qtbot, mocked_client):
    """
    A serialized curve that would reuse the label of a kept custom curve is rejected before
    any curve is removed, so the plot is not left half-loaded.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    device_curve = wf.plot(arg1="bpm3a")
    custom = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="bpm4i-bpm4i")
    clashing = {
        "widget_class": "Curve",
        "label": "bpm4i-bpm4i",
        "source": "device",
        "signal": {"device": "bpm4i", "signal": "bpm4i"},
    }

    wf.curve_json = json.dumps([clashing])  # SafeProperty logs the error

    assert wf.curves == [device_curve, custom]


@pytest.mark.parametrize("label", ["history_alias", None], ids=["aliased", "omitted"])
def test_curve_json_history_curve_steps_around_the_name_of_a_kept_custom_curve(
    qtbot, mocked_client, scan_history_factory, label
):
    """
    History curves are relabelled '<device>-<signal>-scan-<N>' when they are added. When a
    kept custom curve already has that name, the history curve gets the start time of its scan
    added instead of clashing with it, whatever label the JSON carried.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.plot(arg1="bpm3a")
    custom = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="bpm4i-bpm4i-scan-1")
    history = {
        "widget_class": "Curve",
        "label": label,
        "source": "history",
        "scan_id": "hist1",
        "signal": {"device": "bpm4i", "signal": "bpm4i"},
    }

    wf.curve_json = json.dumps([history])

    assert wf.curves[0] is custom
    [restored] = wf.curves[1:]
    assert restored.config.scan_id == "hist1"
    assert restored.name().startswith("bpm4i-bpm4i-scan-1-")


def test_curve_json_rejects_payload_before_removing_curves(
    qtbot, mocked_client, scan_history_factory
):
    """
    Entries that cannot be added (a history scan that is not in the history, or two entries
    with the same label) are rejected before any existing curve is removed.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    device_curve = wf.plot(arg1="bpm3a")
    missing_scan = {
        "widget_class": "Curve",
        "source": "history",
        "scan_id": "not-in-history",
        "signal": {"device": "bpm4i", "signal": "bpm4i"},
    }
    device = {
        "widget_class": "Curve",
        "label": "bpm4i-bpm4i",
        "source": "device",
        "signal": {"device": "bpm4i", "signal": "bpm4i"},
    }

    wf.curve_json = json.dumps([device, missing_scan])
    assert wf.curves == [device_curve]

    wf.curve_json = json.dumps([device, device])
    assert wf.curves == [device_curve]


##################################################
# Waveform widget scan logic tests
##################################################


def test_on_data_update_sync_timestamp_mode(monkeypatch, qtbot, mocked_client):
    """
    A monitored curve in timestamp mode is rendered from the aligned columns
    against the source timestamps.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="bpm4i")
    wf.x_mode = "timestamp"
    wf.scan_id = "dummy"

    update = _make_update(
        [_monitored_source("bpm4i", values=(5, 6, 7), timestamps=(101, 201, 301))]
    )
    wf._on_data_update(update)

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [101, 201, 301])
    np.testing.assert_array_equal(y_data, [5, 6, 7])


def test_x_mode_accepts_a_device_without_default_signal(qtbot, mocked_client, monkeypatch):
    """A device exposing only AsyncMultiSignal sub-signals has no default x signal: it can
    still be chosen as x device, the signal follows through signal_x."""
    gauss = FakeDevice("gauss", readout_priority=ReadoutPriority.ASYNC)
    gauss._info["signals"] = {
        f"data.{name}": {
            "component_name": "data",
            "signal_class": "AsyncMultiSignal",
            "obj_name": f"gauss_data_{name}",
            "storage_name": "gauss_data",
        }
        for name in ("x", "intensity")
    }
    monkeypatch.setitem(mocked_client.device_manager.devices, "gauss", gauss)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    resubscribed = []
    monkeypatch.setattr(
        wf, "_setup_data_api_subscription", lambda **kwargs: resubscribed.append(kwargs)
    )
    wf.x_mode = "gauss"  # SafeProperty would swallow (and log) a validation error
    assert resubscribed, "x_mode setter aborted before rebuilding the subscription"
    assert wf.x_axis_mode == {**wf.x_axis_mode, "name": "gauss", "entry": None}
    wf.signal_x = "gauss_data_x"
    assert wf.x_axis_mode["entry"] == "gauss_data_x"


def test_on_data_update_sync_index_mode(monkeypatch, qtbot, mocked_client):
    """
    A monitored curve in index mode is rendered against the aligned ordinals.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="bpm4i")
    wf.x_mode = "index"
    wf.scan_id = "dummy"

    wf._on_data_update(_make_update([_monitored_source("bpm4i", values=(5, 6, 7))]))

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [5, 6, 7])


def test_on_data_update_sync_custom_x_device(monkeypatch, qtbot, mocked_client):
    """
    A monitored curve in custom device mode uses the aligned values of the x
    device delivered in the same update; a missing x source falls back to
    the index.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="bpm4i")
    wf.x_mode = "samx"
    wf.scan_id = "dummy"

    update = _make_update(
        [
            _monitored_source("bpm4i", values=(5, 6, 7)),
            _monitored_source("samx", values=(50, 60, 70)),
        ]
    )
    wf._on_data_update(update)

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [50, 60, 70])
    np.testing.assert_array_equal(y_data, [5, 6, 7])
    assert wf._current_x_device == ("samx", "samx")

    # X source missing from the update -> index fallback
    wf._on_data_update(_make_update([_monitored_source("bpm4i", values=(5, 6, 7))]))
    x_data, _ = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])


def test_on_data_update_sync_auto_mode(monkeypatch, qtbot, mocked_client):
    """
    Auto mode resolves the x device from the scan report devices when no
    async curves are present, and falls back to the index otherwise.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="bpm4i")
    wf.scan_id = "dummy"
    wf.scan_item = create_dummy_scan_item()  # scan_report_devices == ["samx"]

    update = _make_update(
        [
            _monitored_source("bpm4i", values=(5, 6, 7)),
            _monitored_source("samx", values=(10, 20, 30)),
        ]
    )
    wf._on_data_update(update)

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [10, 20, 30])
    np.testing.assert_array_equal(y_data, [5, 6, 7])
    assert wf._current_x_device == ("samx", "samx")

    # With an async curve present, auto mode falls back to index.
    wf._async_curves = [MagicMock()]
    wf._on_data_update(update)
    x_data, _ = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    assert wf._current_x_device is None


def test_categorise_device_curves(monkeypatch, qtbot, mocked_client):
    """
    Test that _categorise_device_curves correctly categorizes curves.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    dummy_scan = create_dummy_scan_item()
    wf.scan_item = dummy_scan

    c_sync = wf.plot(arg1="bpm4i", label="bpm4i-bpm4i")
    c_async = wf.plot(arg1="async_device", label="async_device-async_device")

    mode = wf._categorise_device_curves()

    assert mode == "mixed"
    assert c_sync in wf._sync_curves
    assert c_async in wf._async_curves


@pytest.mark.parametrize("mode", ["sync", "async", "mixed"])
def test_on_scan_status(qtbot, mocked_client, monkeypatch, mode):
    """
    Test that on_scan_status performs the per-scan bookkeeping (scan id,
    categorisation) and rebuilds the DataAPI subscription for the new scan.
    """
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    # Force creation of a couple of device curves
    if mode == "sync":
        wf.plot(arg1="bpm4i")
    elif mode == "async":
        wf.plot(arg1="async_device")
    else:
        wf.plot(arg1="bpm4i")
        wf.plot(arg1="async_device")

    # We mock out the scan_item, pretending we found a new scan.
    dummy_scan = create_dummy_scan_item(scan_id="1234", scan_number=12, scan_name="line_scan")
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: dummy_scan)

    n_bridges = len(bridges)
    wf.on_scan_status({"scan_id": "1234"}, {})

    assert wf.scan_id == "1234"
    assert wf.scan_item == dummy_scan
    assert wf._mode == mode
    assert [label.text for _, label in wf.info_label.items] == [
        "Scan: 12 (live)",
        "Scan Name: line_scan",
    ]

    # The DataAPI subscription is rebuilt for the new scan and follows it live.
    assert len(bridges) > n_bridges
    assert bridges[-1].scan == "live"
    expected_sources = []
    if mode in ("sync", "mixed"):
        expected_sources.append(("bpm4i", "bpm4i"))
    if mode in ("async", "mixed"):
        expected_sources.append(("async_device", "async_device"))
    for key in expected_sources:
        assert key in bridges[-1].sources
    if mode == "sync":
        # Auto mode resolves the x device from the scan report devices.
        assert ("samx", "samx") in bridges[-1].sources


def test_accumulate_scans_overlays_previous_device_data(
    qtbot, mocked_client, monkeypatch, scan_history_factory
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("saved", 10))
    wf.x_mode = "index"
    saved = wf.plot("bpm4i", scan_id="saved")
    live = wf.plot("bpm4i")
    static = wf.plot(x=[0, 1], y=[0, 1], label="reference")
    action = wf.toolbar.components.get_action("accumulate_scans").action
    scans = {str(i): create_dummy_scan_item(scan_id=str(i), scan_number=i) for i in range(1, 6)}
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)

    def start_scan(number):
        wf.on_scan_status({"scan_id": str(number)}, {})

    def overlays():
        return [
            curve
            for curve in wf.curves
            if curve.config.source == "history" and curve.name() != saved.name()
        ]

    assert not action.isChecked()
    start_scan(1)
    live.setData([0, 1], [1, 2])
    start_scan(2)
    assert overlays() == []

    action.trigger()
    assert action.isChecked()
    live.setData([0, 1], [2, 3])
    start_scan(3)
    start_scan(3)
    live.setData([0, 1], [3, 4])
    start_scan(4)
    live.setData([0, 1], [4, 5])

    first, second = overlays()
    assert [first.config.scan_id, second.config.scan_id] == ["2", "3"]
    assert [first.name(), second.name()] == [f"bpm4i-bpm4i-scan-{i}" for i in (2, 3)]
    np.testing.assert_array_equal(first.get_data()[1], [2, 3])
    np.testing.assert_array_equal(second.get_data()[1], [3, 4])

    # Applying the curve configuration before these scans are saved keeps their snapshots.
    tree = create_widget(qtbot, CurveTree, waveform=wf)
    tree.refresh_from_waveform()
    assert tree.tree.topLevelItemCount() == 2
    tree.send_curve_json()
    assert overlays() == [first, second]
    live = wf.get_curve("bpm4i-bpm4i")
    live.setData([0, 1], [4, 5])

    action.trigger()
    assert overlays() == []
    np.testing.assert_array_equal(live.get_data()[1], [4, 5])
    np.testing.assert_array_equal(static.get_data()[1], [0, 1])
    start_scan(5)
    assert overlays() == []
    assert wf.get_curve(saved.name()) is not None


def test_late_status_of_the_scan_before_does_not_move_the_waveform(
    qtbot, mocked_client, monkeypatch
):
    """The status of an older scan can come after the next scan started: the plot stays."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(arg1="bpm4i", x_name="samx")
    first = create_dummy_scan_item("scan-1", 1, "line_scan")
    second = create_dummy_scan_item("scan-2", 2, "line_scan")
    second.start_time = first.start_time + 1
    scans = {"scan-1": first, "scan-2": second}
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    wf.on_scan_status({"scan_id": "scan-1", "status": "open"}, {})
    wf.on_scan_status({"scan_id": "scan-2", "status": "open"}, {})
    moved = []
    wf.new_scan_id.connect(moved.append)
    wf.on_scan_status({"scan_id": "scan-1", "status": "closed"}, {})
    assert wf.scan_id == "scan-2" and moved == []


def test_late_status_does_not_move_the_waveform_before_its_scan_is_stored(
    qtbot, mocked_client, monkeypatch
):
    """
    The status of the new scan can come before its scan item: the plot still stays on it.
    The scans are ordered on the clock of the server, here an hour ahead of this client.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(arg1="bpm4i", x_name="samx")
    scans = {"scan-1": create_dummy_scan_item("scan-1", 1, "line_scan")}
    started = scans["scan-1"].start_time = time.time() + 3600
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    monkeypatch.setattr(wf.client.history, "get_message", lambda _scan_id: None)
    wf.on_scan_status({"scan_id": "scan-1", "status": "open", "timestamp": started}, {})
    # the item of scan-2 is not stored yet
    wf.on_scan_status({"scan_id": "scan-2", "status": "open", "timestamp": started + 60}, {})
    wf.on_scan_status({"scan_id": "scan-1", "status": "closed", "timestamp": started + 61}, {})
    assert wf.scan_id == "scan-2"


def test_late_status_does_not_move_the_waveform_while_no_scan_item_is_stored(
    qtbot, mocked_client, monkeypatch
):
    """
    Two scans open before either scan item is stored (two queues), and the first one closes.
    Each scan is ordered by the first status the plot saw of it: the plot stays on the second.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(arg1="bpm4i", x_name="samx")
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", lambda _scan_id: None)
    monkeypatch.setattr(wf.client.history, "get_message", lambda _scan_id: None)
    started = time.time() - 3600  # the clock of the server, an hour behind this client
    wf.on_scan_status({"scan_id": "scan-1", "status": "open", "timestamp": started}, {})
    wf.on_scan_status({"scan_id": "scan-2", "status": "open", "timestamp": started + 60}, {})
    wf.on_scan_status({"scan_id": "scan-1", "status": "closed", "timestamp": started + 61}, {})
    assert wf.scan_id == "scan-2"
    wf.on_scan_status({"scan_id": "scan-3", "status": "open", "timestamp": started + 120}, {})
    assert wf.scan_id == "scan-3"


def test_status_of_another_queue_does_not_move_the_waveform(qtbot, mocked_client, monkeypatch):
    """The plot follows the scans of the client's default queue: another queue's are ignored."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(arg1="bpm4i", x_name="samx")
    first = create_dummy_scan_item("scan-1", 1, "line_scan")
    other = create_dummy_scan_item("scan-2", 2, "line_scan")
    third = create_dummy_scan_item("scan-3", 3, "line_scan")
    other.start_time, third.start_time = first.start_time + 1, first.start_time + 2
    scans = {"scan-1": first, "scan-2": other, "scan-3": third}
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    monkeypatch.setattr(wf.client.queue, "get_default_scan_queue", lambda: "primary")

    def status(scan_id, queue):
        return {"scan_id": scan_id, "status": "open", "info": {"scan_queue": queue}}

    wf.on_scan_status(status("scan-1", "primary"), {})
    wf.on_scan_status(status("scan-2", "other"), {})
    assert wf.scan_id == "scan-1"
    wf.on_scan_status(status("scan-3", "primary"), {})
    assert wf.scan_id == "scan-3"


def test_accumulate_scans_evicts_oldest_overlays(
    qtbot, mocked_client, monkeypatch, scan_history_factory
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("saved", 100))
    wf.x_mode = "index"
    saved = wf.plot("bpm4i", scan_id="saved")
    live = wf.plot("bpm4i")
    monkeypatch.setattr(wf, "_load_overlay", mock.Mock())
    monkeypatch.setattr(
        wf.queue.scan_storage,
        "find_scan_by_ID",
        lambda scan_id: (  # the scan storage holds the live scans, not the saved one
            create_dummy_scan_item(scan_id=scan_id, scan_number=int(scan_id))
            if scan_id.isdigit()
            else None
        ),
    )
    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})

    def start_scan(number):
        live.setData([0, 1], [number - 1, number])
        wf.on_scan_status({"scan_id": str(number)}, {})

    def overlay_ids():
        return [
            curve.config.scan_id
            for curve in wf.curves
            if curve.config.source == "history" and curve is not saved
        ]

    for number in range(2, 52):
        start_scan(number)
    assert overlay_ids() == [str(number) for number in range(1, 51)]
    oldest = wf.get_curve("bpm4i-bpm4i-scan-1")

    start_scan(52)
    assert overlay_ids() == [str(number) for number in range(2, 52)]
    assert wf.get_curve("bpm4i-bpm4i-scan-51").config.color == oldest.config.color
    start_scan(53)
    assert overlay_ids() == [str(number) for number in range(3, 53)]
    assert wf.get_curve(saved.name()) is saved
    assert wf.get_curve(live.name()) is live


def test_accumulated_scan_keeps_the_live_symbol_limit(
    qtbot, mocked_client, monkeypatch, scan_history_factory
):
    """The overlay copies the live curve's symbol limit along with its symbol."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    live = wf.plot("bpm4i")
    live.config.symbol_point_limit = None
    monkeypatch.setattr(wf, "_load_overlay", mock.Mock())
    monkeypatch.setattr(
        wf.queue.scan_storage,
        "find_scan_by_ID",
        lambda scan_id: (  # the scan storage holds the live scans, not the saved one
            create_dummy_scan_item(scan_id=scan_id, scan_number=int(scan_id))
            if scan_id.isdigit()
            else None
        ),
    )
    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})
    live.setData(np.arange(1001.0), np.arange(1001.0))
    assert live.opts["symbol"] == "o"
    wf.on_scan_status({"scan_id": "2"}, {})

    overlay = wf.get_curve("bpm4i-bpm4i-scan-1")
    assert overlay.config.symbol_point_limit is None
    assert len(overlay.yData) == 1001
    assert overlay.opts["symbol"] == "o"


def test_accumulated_scan_uses_saved_points_and_hides_on_incompatible_auto_axis(
    qtbot, mocked_client, monkeypatch, scan_history_factory
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    live = wf.plot("bpm4i")
    scans = {str(i): create_dummy_scan_item(scan_id=str(i), scan_number=i) for i in (1, 2, 3)}
    for i, motor in ((1, "samx"), (2, "samy"), (3, "samx")):
        scans[str(i)].metadata["bec"]["scan_report_devices"] = [motor]
        scans[str(i)].status_message.info["scan_report_devices"] = [motor]
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)

    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})
    _deliver_sync(wf, 1)
    # The next scan starts before the previous scan's final point is rendered.
    live.setData([10, 20], [5, 6])
    wf.on_scan_status({"scan_id": "2"}, {})
    _deliver_sync(wf, 2)
    overlay = wf.get_curve("bpm4i-bpm4i-scan-1")
    assert not overlay.isVisible()
    assert len(overlay.get_data()[1]) == 2

    saved = scan_history_factory(scan_id="1", scan_number=1, num_points=3)
    wf._on_overlay_scan_saved(saved.content, {})
    qtbot.waitUntil(lambda: len(overlay.get_data()[1]) == 3)
    assert not overlay.isVisible()

    wf.on_scan_status({"scan_id": "3"}, {})
    _deliver_sync(wf, 3)
    assert overlay.isVisible()
    assert not wf.get_curve("bpm4i-bpm4i-scan-2").isVisible()


@pytest.mark.parametrize("x_mode", ["samx", "timestamp"])
def test_accumulated_async_curve_uses_actual_x_axis(
    qtbot, mocked_client, monkeypatch, scan_history_factory, x_mode
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = x_mode
    live = wf.plot("async_device")
    scans = {str(i): create_dummy_scan_item(scan_id=str(i), scan_number=i) for i in (1, 2)}
    values = [5, 6, 7, 8]
    scans["1"].live_data["async_device"]["async_device"] = DummyData(
        val=values, timestamps=[11, 21, 31, 41]
    )
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})

    _deliver_async(wf, 1, values)
    np.testing.assert_array_equal(live.get_data()[0], np.arange(len(values)))

    wf.on_scan_status({"scan_id": "2"}, {})
    overlay = wf.get_curve("async_device-async_device-scan-1")
    np.testing.assert_array_equal(overlay.get_data()[0], np.arange(len(values)))
    np.testing.assert_array_equal(overlay.get_data()[1], values)
    assert overlay.isVisible() == (x_mode == "timestamp")

    wf.x_mode = "index"
    assert overlay.isVisible()
    wf.x_mode = "timestamp"
    assert overlay.isVisible()

    saved = scan_history_factory(scan_id="1", scan_number=1, num_points=3)
    wf._on_overlay_scan_saved(saved.content, {})
    qtbot.waitUntil(lambda: len(overlay.get_data()[1]) == 30)
    np.testing.assert_array_equal(overlay.get_data()[0], np.arange(30))
    assert overlay.isVisible()


def test_accumulated_async_curve_keeps_its_timestamps(
    qtbot, mocked_client, monkeypatch, scan_history_factory
):
    """An async signal with one timestamp per sample is drawn against time, and so is its overlay."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "timestamp"
    live = wf.plot("async_device")
    scans = {str(i): create_dummy_scan_item(scan_id=str(i), scan_number=i) for i in (1, 2)}
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})
    source = _async_source("async_device", values=([5], [6], [7]), timestamps=(11, 21, 31))
    wf._on_data_update(_make_update([source], scan_id="1"))
    np.testing.assert_array_equal(live.get_data()[0], [11, 21, 31])

    wf.on_scan_status({"scan_id": "2"}, {})
    overlay = wf.get_curve("async_device-async_device-scan-1")
    np.testing.assert_array_equal(overlay.get_data()[0], [11, 21, 31])
    np.testing.assert_array_equal(overlay.get_data()[1], [5, 6, 7])
    assert overlay.isVisible()

    saved = scan_history_factory(scan_id="1", scan_number=1, num_points=3)
    wf._on_overlay_scan_saved(saved.content, {})
    qtbot.waitUntil(lambda: len(overlay.get_data()[1]) == 30)
    assert overlay.isVisible()


@pytest.mark.parametrize("switch_to", [None, "samx", "auto"])
def test_accumulated_sync_indices_are_hidden_on_motor_axis(
    qtbot, mocked_client, monkeypatch, scan_history_factory, switch_to
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "auto" if switch_to is None else "index"
    live = wf.plot("bpm4i")
    scans = {str(i): create_dummy_scan_item(scan_id=str(i), scan_number=i) for i in (1, 2)}
    if switch_to is None:
        del scans["1"].live_data["samx"]
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})
    # Without a switch the motor of the first scan delivers nothing.
    _deliver_sync(wf, 1, with_x=switch_to is not None)
    np.testing.assert_array_equal(live.get_data()[0], [0, 1, 2])

    if switch_to is not None:
        # The next scan arrives before the rate-limited refresh for the new X mode.
        wf.x_mode = switch_to
    wf.on_scan_status({"scan_id": "2"}, {})
    _deliver_sync(wf, 2)
    overlay = wf.get_curve("bpm4i-bpm4i-scan-1")
    np.testing.assert_array_equal(overlay.get_data()[0], [0, 1, 2])
    assert not overlay.isVisible()

    saved = scan_history_factory(scan_id="1", scan_number=1, num_points=3)
    wf._on_overlay_scan_saved(saved.content, {})
    qtbot.waitUntil(overlay.isVisible)
    np.testing.assert_array_equal(overlay.get_data()[0], [-5, 0, 5])


def test_mixed_timestamp_overlays_hide_index_fallback(qtbot, mocked_client_with_dap, monkeypatch):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.x_mode = "timestamp"
    wf.plot("bpm4i")
    wf.plot("async_device")
    scans = {str(i): create_dummy_scan_item(scan_id=str(i), scan_number=i) for i in (1, 2)}
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    wf.toolbar.components.get_action("accumulate_scans").action.trigger()
    wf.on_scan_status({"scan_id": "1"}, {})
    _deliver_sync(wf, 1)
    _deliver_async(wf, 1)
    wf.on_scan_status({"scan_id": "2"}, {})
    _deliver_sync(wf, 2)

    sync_overlay = wf.get_curve("bpm4i-bpm4i-scan-1")
    async_overlay = wf.get_curve("async_device-async_device-scan-1")
    np.testing.assert_array_equal(sync_overlay.get_data()[0], [101, 201, 301])
    np.testing.assert_array_equal(async_overlay.get_data()[0], [0, 1, 2])
    assert sync_overlay.isVisible()
    assert not async_overlay.isVisible()
    fit = wf.add_dap_curve(async_overlay.name(), "GaussianModel")
    fit.setData([0, 1, 2], [1, 2, 3])
    assert not fit.isVisible()

    wf.remove_curve(sync_overlay.name())
    assert not async_overlay.isVisible()
    assert not fit.isVisible()
    wf.remove_curve("bpm4i-bpm4i")
    assert async_overlay.isVisible()
    assert fit.isVisible()


def test_on_scan_status_ignored_without_device_curves(qtbot, mocked_client_with_dap, monkeypatch):
    """
    A widget with only custom/dap curves (no live scan to follow) must not have its
    scan_id -- and therefore its DAP request/response subscription -- reassigned by
    unrelated scan_status messages. Otherwise an in-flight DAP request can have its
    response dropped because the widget resubscribed to a different scan_id before
    the response arrived.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    x = np.linspace(-1, 1, 50)
    y = np.sin(x)
    wf.plot(x=x, y=y, label="custom-curve", dap="GaussianModel")

    dummy_scan = create_dummy_scan_item()
    dummy_scan.metadata["bec"]["scan_id"] = "unrelated-scan-1"
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: dummy_scan)

    setup_dap_spy = MagicMock(wraps=wf.setup_dap_for_scan)
    monkeypatch.setattr(wf, "setup_dap_for_scan", setup_dap_spy)

    scan_id_before = wf.scan_id
    calls_before = setup_dap_spy.call_count

    wf.on_scan_status({"scan_id": "unrelated-scan-1"}, {})
    wf.on_scan_status({"scan_id": "unrelated-scan-2"}, {})

    assert wf.scan_id == scan_id_before
    assert setup_dap_spy.call_count == calls_before


def test_request_dap_skips_unchanged_static_parent(qtbot, mocked_client_with_dap, monkeypatch):
    """
    DAP curves whose parent is a static custom curve must not be resubmitted by
    scan-driven request_dap calls when the fit inputs are unchanged. Changing the
    custom data (or the oversample) triggers exactly one new request.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    curve = wf.plot(x=[0, 1, 2], y=[1, 2, 3], label="custom-static", dap="GaussianModel")
    dap_curve = wf.get_curve(f"{curve.name()}-GaussianModel")
    assert dap_curve is not None

    published = []
    monkeypatch.setattr(
        wf.client.connector,
        "set_and_publish",
        lambda topic, msg, *args, **kwargs: published.append(msg),
    )

    # The creation-time request already stored a fingerprint; identical inputs are skipped
    wf.request_dap()
    wf.request_dap()
    assert len(published) == 0

    # New custom data -> one new request, further identical calls skipped again
    curve.set_data([0, 1, 2], [3, 2, 1])
    wf.request_dap()
    wf.request_dap()
    assert len(published) == 1

    # Oversample change requests immediately via the setter and updates the fingerprint
    dap_curve.dap_oversample = 4
    assert len(published) == 2
    wf.request_dap()
    assert len(published) == 2


def test_request_dap_resubmits_on_roi_change_for_static_parent(
    qtbot, mocked_client_with_dap, monkeypatch
):
    """
    Changing the linear region selector changes the cropped fit inputs, so a DAP
    curve with a static custom parent must be resubmitted even though the parent
    data itself did not change.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    x = np.linspace(0, 10, 50)
    wf.plot(x=x, y=np.sin(x), label="custom-roi", dap="GaussianModel")

    published = []
    monkeypatch.setattr(
        wf.client.connector,
        "set_and_publish",
        lambda topic, msg, *args, **kwargs: published.append(msg),
    )

    wf.request_dap()
    assert len(published) == 0

    wf.roi_region = (2.0, 8.0)
    wf.request_dap()
    assert len(published) == 1
    assert len(published[0].content["config"]["kwargs"]["data_x"]) < len(x)

    # Same region again -> no resubmission
    wf.request_dap()
    assert len(published) == 1

    # Removing the region restores the full data set -> one resubmission
    wf.roi_region = None
    wf.request_dap()
    assert len(published) == 2


def test_roi_region_follows_theme_change(qtbot, mocked_client):
    """An existing ROI and one enabled after a theme switch use the new theme's accent colour."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.select_roi((1.0, 2.0))
    light_default = get_accent_colors().default.name()

    apply_theme("dark")
    dark_default = get_accent_colors().default.name()
    assert dark_default != light_default

    region = wf._roi_manager._roi_wrapper.linear_region_selector
    assert region.brush.color().name() == dark_default
    assert region.hoverBrush.color().name() == dark_default

    wf.toggle_roi(False)
    wf.toggle_roi(True)
    region = wf._roi_manager._roi_wrapper.linear_region_selector
    assert region.brush.color().name() == dark_default
    assert region.hoverBrush.color().name() == dark_default


def test_request_dap_releases_proxy_when_nothing_published(
    qtbot, mocked_client_with_dap, monkeypatch
):
    """
    When request_dap skips every DAP curve (static parents, unchanged inputs), no
    dap_response will arrive to unblock proxy_dap_request. The proxy must be
    released immediately, otherwise the next trigger (e.g. an ROI change) would be
    delayed by the proxy timeout.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(x=[0, 1, 2], y=[1, 2, 3], label="custom-blocked", dap="GaussianModel")

    monkeypatch.setattr(
        wf.client.connector, "set_and_publish", lambda topic, msg, *args, **kwargs: None
    )

    wf.request_dap_update.emit()
    assert wf.proxy_dap_request.blocked is True
    # The proxy timeout is 10 s; the no-publish call must release it much earlier
    qtbot.waitUntil(lambda: wf.proxy_dap_request.blocked is False, timeout=3000)


@pytest.fixture
def waveform_with_proxy_slot_spies(qtbot, mocked_client):
    """
    Waveform whose three proxy-driven slots are replaced by spies before construction, so
    the signal proxies connect to the spies. Yields the widget and a dict of the spies.
    """
    with (
        mock.patch.object(Waveform, "update_sync_curves") as sync_slot,
        mock.patch.object(Waveform, "update_async_curves") as async_slot,
        mock.patch.object(Waveform, "request_dap") as dap_slot,
    ):
        wf = create_widget(qtbot, Waveform, client=mocked_client)
        qtbot.wait(100)  # let anything queued during construction drain
        slots = {"sync": sync_slot, "async": async_slot, "dap": dap_slot}
        for slot in slots.values():
            slot.reset_mock()
        assert wf.proxy_dap_request.blocked is False
        yield wf, slots


def test_waveform_add_curve_autorange_skipped_after_close(qtbot, mocked_client):
    """
    Adding a curve schedules a delayed auto-range: it runs while the Waveform is open and is
    skipped once the Waveform has been closed (cleaned up) before the delay elapsed.
    """
    open_wf = create_widget(qtbot, Waveform, client=mocked_client)
    closed_wf = create_widget(qtbot, Waveform, client=mocked_client)
    with (
        mock.patch.object(open_wf, "auto_range") as open_auto_range,
        mock.patch.object(closed_wf, "auto_range") as closed_auto_range,
    ):
        open_wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="open_curve")
        closed_wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="closed_curve")
        calls_before_close = closed_auto_range.call_count
        closed_wf.close()  # closeEvent -> cleanup() before the auto-range is due

        qtbot.waitUntil(lambda: open_auto_range.call_count > 0, timeout=1000)
        qtbot.wait(250)
        assert closed_auto_range.call_count == calls_before_close


def test_request_dap_always_resubmits_device_parent(qtbot, mocked_client_with_dap, monkeypatch):
    """
    DAP curves attached to device curves keep the resubmit-on-every-update behavior,
    since their parent data changes as the scan progresses.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", label="bpm4i-bpm4i", dap="GaussianModel")

    published = []
    monkeypatch.setattr(
        wf.client.connector,
        "set_and_publish",
        lambda topic, msg, *args, **kwargs: published.append(msg),
    )

    wf.request_dap()
    wf.request_dap()
    assert len(published) == 2


def test_add_dap_curve(qtbot, mocked_client_with_dap, monkeypatch):
    """
    Test add_dap_curve creates a new DAP curve from an existing device curve
    and verifies that the DAP call doesn't fail due to mock-based plugin_info.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", label="bpm4i-bpm4i")

    dap_curve = wf.add_dap_curve(device_label="bpm4i-bpm4i", dap_name="GaussianModel")
    assert dap_curve is not None
    assert dap_curve.config.source == "dap"
    assert dap_curve.config.signal.device == "bpm4i"
    assert dap_curve.config.signal.dap == "GaussianModel"


def test_add_dap_curve_custom_source(qtbot, mocked_client_with_dap):
    """
    Ensure that custom curves can also serve as parents for DAP fits.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    x = np.linspace(-1, 1, 50)
    y = np.sin(x)
    custom_curve = wf.plot(x=x, y=y, label="custom-curve")

    dap_curve = wf.add_dap_curve(device_label=custom_curve.name(), dap_name="GaussianModel")
    assert dap_curve.config.source == "dap"
    assert dap_curve.config.parent_label == custom_curve.name()
    assert dap_curve.config.signal.device == custom_curve.name()
    assert dap_curve.config.signal.signal == "custom"
    assert dap_curve.config.signal.dap == "GaussianModel"


def test_alignment_mode_toggle_shows_bottom_panel(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    action = wf.toolbar.components.get_action("alignment_mode").action
    action.trigger()

    assert wf._alignment_panel_visible is True
    assert wf._alignment_side_panel.panel_visible is True
    assert action.isChecked() is True

    action.trigger()

    assert wf._alignment_panel_visible is False
    assert wf._alignment_side_panel.panel_visible is False
    assert action.isChecked() is False


def test_resolve_alignment_positioner(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    wf.x_mode = "samx"
    assert wf._resolve_alignment_positioner() == "samx"

    wf.x_mode = "auto"
    wf._current_x_device = ("samx", "samx")
    assert wf._resolve_alignment_positioner() == "samx"

    wf._current_x_device = ("bpm4i", "bpm4i")
    assert wf._resolve_alignment_positioner() is None

    wf.x_mode = "index"
    assert wf._resolve_alignment_positioner() is None

    wf.x_mode = "timestamp"
    assert wf._resolve_alignment_positioner() is None


def test_alignment_panel_updates_when_auto_x_motor_changes(
    qtbot, mocked_client_with_dap, monkeypatch
):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", dap="GaussianModel")
    wf.x_mode = "auto"
    wf.toolbar.components.get_action("alignment_mode").action.trigger()

    wf._current_x_device = ("samx", "samx")
    wf._alignment_panel.set_positioner_device("samx")
    wf.scan_item = create_dummy_scan_item()
    # A real scan carries the report devices on its (in-memory) status
    # message; the data file is only the last-resort source.
    wf.scan_item.status_message.info["scan_report_devices"] = ["samy"]
    wf.scan_item.metadata["bec"]["scan_report_devices"] = ["samy"]

    # Rendering a DataAPI update re-resolves the auto x device from the scan
    # report devices and refreshes the alignment state.
    wf._resolve_x_axis()

    assert wf._current_x_device == ("samy", "samy")
    assert wf._alignment_positioner_name == "samy"
    assert wf._alignment_panel.positioner.device == "samy"


def test_alignment_panel_disables_without_positioner(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i")
    wf.x_mode = "index"

    wf.toolbar.components.get_action("alignment_mode").action.trigger()

    assert wf._alignment_panel.positioner.isEnabled() is False
    assert "positioner on the x axis" in wf._alignment_panel.status_label.text()


def _publish_alignment_readback(qtbot, wf, value):
    with mock.patch.object(wf.dev["samx"], "read", side_effect=AssertionError("direct read")):
        wf.client.connector.set_and_publish(
            MessageEndpoints.device_readback("samx"),
            messages.DeviceMessage(signals={"samx": {"value": value, "timestamp": 1.0}}),
        )
        qtbot.waitUntil(
            lambda: (
                wf._alignment_controller.marker_line is not None
                and np.isclose(wf._alignment_controller.marker_line.value(), value)
            )
        )


def test_alignment_marker_updates_from_positioner_readback(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", dap="GaussianModel")
    wf.x_mode = "samx"

    wf.toolbar.components.get_action("alignment_mode").action.trigger()
    _publish_alignment_readback(qtbot, wf, 4.2)

    assert wf._alignment_controller is not None
    assert wf._alignment_controller.marker_line is not None
    assert np.isclose(wf._alignment_controller.marker_line.value(), 4.2)
    assert "samx" in wf._alignment_controller.marker_line.label.toPlainText()
    assert "4.200" in wf._alignment_controller.marker_line.label.toPlainText()


def test_alignment_panel_uses_existing_dap_curves_and_moves_positioner(
    qtbot, mocked_client_with_dap
):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    source_curve = wf.plot(arg1="bpm4i")
    dap_curve = wf.add_dap_curve(device_label=source_curve.name(), dap_name="GaussianModel")
    wf.x_mode = "samx"

    wf.toolbar.components.get_action("alignment_mode").action.trigger()
    fit_summary = make_alignment_fit_summary(center=2.5)
    wf.dap_summary_update.emit(fit_summary, {"curve_id": dap_curve.name()})
    wf._alignment_panel.fit_dialog.select_curve(dap_curve.name())

    move_spy = MagicMock()
    wf.dev["samx"].move = move_spy

    assert wf._alignment_panel.fit_dialog.fit_curve_id == dap_curve.name()
    assert wf._alignment_panel.fit_dialog.action_buttons["center"].isEnabled() is True

    wf._alignment_panel.fit_dialog.action_buttons["center"].click()

    move_spy.assert_called_once_with(2.5, relative=False)


def test_alignment_target_line_toggle_updates_target_value_label(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", dap="GaussianModel")
    wf.x_mode = "samx"

    wf.toolbar.components.get_action("alignment_mode").action.trigger()
    _publish_alignment_readback(qtbot, wf, 1.0)
    wf._alignment_panel.target_toggle.setChecked(True)

    assert wf._alignment_controller is not None
    assert wf._alignment_controller.target_line is not None
    assert wf._alignment_panel.move_to_target_button.isEnabled() is True

    wf._alignment_controller.target_line.setValue(1.5)

    assert "1.500" in wf._alignment_panel.target_toggle.text()


def test_alignment_move_to_target_uses_draggable_line_value(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", dap="GaussianModel")
    wf.x_mode = "samx"

    wf.toolbar.components.get_action("alignment_mode").action.trigger()
    _publish_alignment_readback(qtbot, wf, 1.0)
    wf._alignment_panel.target_toggle.setChecked(True)
    wf._alignment_controller.target_line.setValue(1.25)

    move_spy = MagicMock()
    wf.dev["samx"].move = move_spy

    wf._alignment_panel.move_to_target_button.click()

    move_spy.assert_called_once_with(1.25, relative=False)


def test_alignment_mode_toggle_off_keeps_user_dap_curve(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    source_curve = wf.plot(arg1="bpm4i")
    dap_curve = wf.add_dap_curve(device_label=source_curve.name(), dap_name="GaussianModel")
    wf.x_mode = "samx"

    action = wf.toolbar.components.get_action("alignment_mode").action
    action.trigger()
    action.trigger()

    assert wf.get_curve(dap_curve.name()) is not None


def test_alignment_mode_toggle_off_clears_controller_overlays(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", dap="GaussianModel")
    wf.x_mode = "samx"

    action = wf.toolbar.components.get_action("alignment_mode").action
    action.trigger()
    wf._alignment_panel.target_toggle.setChecked(True)
    _publish_alignment_readback(qtbot, wf, 2.0)

    assert wf._alignment_controller.marker_line is not None
    assert wf._alignment_controller.target_line is not None

    action.trigger()

    assert wf._alignment_controller.marker_line is None
    assert wf._alignment_controller.target_line is None


def test_alignment_panel_removes_deleted_dap_curve_from_fit_list(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    source_curve = wf.plot(arg1="bpm4i")
    dap_curve = wf.add_dap_curve(device_label=source_curve.name(), dap_name="GaussianModel")

    wf.toolbar.components.get_action("alignment_mode").action.trigger()
    wf.dap_summary_update.emit(
        make_alignment_fit_summary(center=1.5), {"curve_id": dap_curve.name()}
    )

    assert dap_curve.name() in wf._alignment_panel.fit_dialog.summary_data

    wf.remove_curve(dap_curve.name())

    assert dap_curve.name() not in wf._alignment_panel.fit_dialog.summary_data


def test_alignment_controller_move_request_moves_positioner(qtbot, mocked_client_with_dap):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", dap="GaussianModel")
    wf.x_mode = "samx"

    move_spy = MagicMock()
    wf.dev["samx"].move = move_spy

    wf.toolbar.components.get_action("alignment_mode").action.trigger()
    wf._alignment_controller.move_absolute_requested.emit(3.5)

    move_spy.assert_called_once_with(3.5, relative=False)


def test_curve_set_data_emits_dap_update(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="test_curve")
    with qtbot.waitSignal(wf.request_dap_update):
        c.set_data([7, 8, 9], [10, 11, 12])


def test_plot_custom_curve_with_inline_dap(qtbot, mocked_client_with_dap):
    """
    Supplying the `dap` kwarg when plotting custom data should auto-create the fit curve.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    curve = wf.plot(x=[0, 1, 2], y=[1, 2, 3], label="custom-inline", dap="GaussianModel")

    dap_curve = wf.get_curve(f"{curve.name()}-GaussianModel")
    assert dap_curve is not None
    assert dap_curve.config.parent_label == curve.name()
    assert dap_curve.config.signal.dap == "GaussianModel"


def test_normalize_dap_parameters_number_dict():
    normalized = Waveform._normalize_dap_parameters({"amplitude": 1.0, "center": 2})
    assert normalized == {
        "amplitude": {"name": "amplitude", "value": 1.0, "vary": False},
        "center": {"name": "center", "value": 2.0, "vary": False},
    }


def test_normalize_dap_parameters_dict_spec_defaults_vary_false():
    normalized = Waveform._normalize_dap_parameters({"sigma": {"value": 0.8, "min": 0.0}})
    assert normalized["sigma"]["name"] == "sigma"
    assert normalized["sigma"]["value"] == 0.8
    assert normalized["sigma"]["min"] == 0.0
    assert normalized["sigma"]["vary"] is False


def test_normalize_dap_parameters_invalid_type_raises():
    with pytest.raises(TypeError):
        Waveform._normalize_dap_parameters(["amplitude", 1.0])  # type: ignore[arg-type]


def test_normalize_dap_parameters_composite_list():
    normalized = Waveform._normalize_dap_parameters(
        [{"center": 1.0}, {"sigma": {"value": 0.5, "min": 0.0}}],
        dap_name=["GaussianModel", "GaussianModel"],
    )
    assert normalized == [
        {"center": {"name": "center", "value": 1.0, "vary": False}},
        {"sigma": {"name": "sigma", "value": 0.5, "min": 0.0, "vary": False}},
    ]


def test_normalize_dap_parameters_composite_dict():
    normalized = Waveform._normalize_dap_parameters(
        {
            "GaussianModel": {"center": {"value": 1.0, "vary": True}},
            "LorentzModel": {"amplitude": 2.0},
        },
        dap_name=["GaussianModel", "LorentzModel"],
    )
    assert normalized["GaussianModel"]["center"]["value"] == 1.0
    assert normalized["GaussianModel"]["center"]["vary"] is True
    assert normalized["LorentzModel"]["amplitude"]["value"] == 2.0
    assert normalized["LorentzModel"]["amplitude"]["vary"] is False


def test_request_dap_includes_normalized_parameters(qtbot, mocked_client_with_dap, monkeypatch):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)

    captured = {}

    def capture(topic, msg, *args, **kwargs):  # noqa: ARG001
        captured["topic"] = topic
        captured["msg"] = msg

    monkeypatch.setattr(wf.client.connector, "set_and_publish", capture)

    curve = wf.plot(
        x=[0, 1, 2],
        y=[1, 2, 3],
        label="custom-inline-params",
        dap="GaussianModel",
        dap_parameters={"amplitude": 1.0},
    )
    dap_curve = wf.get_curve(f"{curve.name()}-GaussianModel")
    assert dap_curve is not None
    # The oversample setter issues a fresh DAP request with the new value
    dap_curve.dap_oversample = 3

    msg = captured["msg"]
    dap_kwargs = msg.content["config"]["kwargs"]
    assert dap_kwargs["oversample"] == 3
    assert dap_kwargs["parameters"] == {
        "amplitude": {"name": "amplitude", "value": 1.0, "vary": False}
    }


def test_request_dap_includes_composite_parameters_list(qtbot, mocked_client_with_dap, monkeypatch):
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)

    captured = {}

    def capture(topic, msg, *args, **kwargs):  # noqa: ARG001
        captured["topic"] = topic
        captured["msg"] = msg

    monkeypatch.setattr(wf.client.connector, "set_and_publish", capture)

    curve = wf.plot(
        x=[0, 1, 2],
        y=[1, 2, 3],
        label="custom-composite",
        dap=["GaussianModel", "GaussianModel"],
        dap_parameters=[{"center": 0.0}, {"center": 1.0}],
    )
    dap_curve = wf.get_curve(f"{curve.name()}-GaussianModel+GaussianModel")
    assert dap_curve is not None

    msg = captured["msg"]
    dap_kwargs = msg.content["config"]["kwargs"]
    assert dap_kwargs["parameters"] == [
        {"center": {"name": "center", "value": 0.0, "vary": False}},
        {"center": {"name": "center", "value": 1.0, "vary": False}},
    ]
    assert msg.content["config"]["class_kwargs"]["model"] == ["GaussianModel", "GaussianModel"]


# NOTE: the legacy pull path (_fetch_scan_data_and_access, update_sync_curves,
# update_async_curves, _setup_async_curve, on_async_readback, _get_x_data) was
# replaced by the DataAPI subscription; its behaviour is asserted through the
# _on_data_update tests below.


def test_async_curve_sources_in_subscription(qtbot, mocked_client, monkeypatch):
    """
    Async curves are served by the DataAPI subscription (the backend resolves
    the async endpoints); their (device, entry) pairs are part of the bridge
    sources and are not duplicated.
    """
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    wf.plot(arg1="async_device", label="async_device-async_device")
    first_bridge = bridges[-1]
    assert ("async_device", "async_device") in first_bridge.sources

    # A second curve on the same signal replaces the subscription without
    # duplicating the source.
    wf.plot(arg1="async_device", label="second-curve")
    assert first_bridge.closed is True
    assert bridges[-1].sources.count(("async_device", "async_device")) == 1


def test_on_data_update_async_add(qtbot, mocked_client, monkeypatch):
    """
    An async 'add' source concatenates its fragments (1-D max_shape); a
    'replace' source displays only the current full state.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"

    # 'add': fragments accumulate into one displayed series
    source = _async_source(
        "async_device", values=([10, 11, 12], [100, 200]), update_type="add", max_shape=(None,)
    )
    wf._on_data_update(_make_update([source]))

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2, 3, 4])
    np.testing.assert_array_equal(y_data, [10, 11, 12, 100, 200])

    # 'replace': only the last full state is shown
    source = _async_source("async_device", values=([999],), update_type="replace")
    wf._on_data_update(_make_update([source]))
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0])
    np.testing.assert_array_equal(y_data, [999])


def test_on_data_update_async_add_2d(qtbot, mocked_client, monkeypatch):
    """
    An async 'add' source with a 2-D max_shape displays the latest waveform.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"

    source = _async_source(
        "async_device", values=([1, 2, 3], [4, 5, 6]), update_type="add", max_shape=(None, 3)
    )
    wf._on_data_update(_make_update([source]))

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [4, 5, 6])


def test_on_data_update_async_add_slice(qtbot, mocked_client, monkeypatch):
    """
    An async 'add_slice' source displays the last accumulated row. Small rows
    keep the symbol, large rows activate the downsampling settings.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"

    # Small accumulated row: symbol stays, no downsampling
    source = _async_source(
        "async_device",
        values=([100] * 10,),
        ordinals=(0,),
        update_type="add_slice",
        max_shape=(None, 10),
    )
    wf._on_data_update(_make_update([source]))
    x_data, y_data = c.get_data()
    assert len(y_data) == 10
    assert len(x_data) == 10
    assert c.opts["symbol"] == "o"

    # Large accumulated row: symbol removed, downsampling active
    waveform_shape = 100000
    source = _async_source(
        "async_device",
        values=(np.arange(waveform_shape),),
        ordinals=(0,),
        update_type="add_slice",
        max_shape=(None, waveform_shape),
    )
    wf._on_data_update(_make_update([source]))
    x_data, y_data = c.get_data()
    assert len(y_data) == waveform_shape
    assert len(x_data) == waveform_shape
    assert c.opts["symbol"] is None
    displayed_x, displayed_y = c.getData()
    assert len(displayed_y) == len(displayed_x)


def test_on_data_update_async_timestamp_mode(qtbot, mocked_client, monkeypatch):
    """
    Async curves in timestamp mode use the source timestamps when they match
    the displayed length and fall back to index otherwise.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "timestamp"

    # One timestamp per single-sample fragment: lengths match -> timestamps
    source = _async_source(
        "async_device", values=([1], [2], [3]), timestamps=(11, 21, 31), update_type="add"
    )
    wf._on_data_update(_make_update([source]))
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [11, 21, 31])
    np.testing.assert_array_equal(y_data, [1, 2, 3])

    # One timestamp for a multi-sample fragment: length mismatch -> index
    source = _async_source("async_device", values=([1, 2, 3],), timestamps=(11,), update_type="add")
    wf._on_data_update(_make_update([source]))
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [1, 2, 3])


def test_on_data_update_async_history_rows(qtbot, mocked_client, monkeypatch):
    """
    History emissions carry no async-update metadata: scalar rows form the
    full series, array rows display the last row (mirrors the legacy 2-D
    behaviour).
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"

    # Scalar rows (1-D dataset)
    source = _async_source("async_device", values=(1, 2, 3), update_type=None, max_shape=())
    wf._on_data_update(_make_update([source], reason="history"))
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [1, 2, 3])

    # Array rows (2-D dataset): last row is displayed
    source = _async_source(
        "async_device", values=([1, 2, 3], [4, 5, 6]), update_type=None, max_shape=()
    )
    wf._on_data_update(_make_update([source], reason="history"))
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [4, 5, 6])


def _fragment_source(entry, *fragments, update_type="add", max_shape=(None,), ordinals=None):
    """An async source as the DataAPI delivers it: one array per acquisition, as objects."""
    column = np.empty(len(fragments), dtype=object)
    for index, fragment in enumerate(fragments):
        column[index] = np.asarray(fragment, dtype=float)
    ordinals = np.arange(len(fragments)) if ordinals is None else np.asarray(ordinals)
    return SourceData(
        device="async_device",
        entry=entry,
        kind="async",
        ordinals=ordinals,
        values=column,
        timestamps=ordinals.astype(float),
        complete=True,
        metadata={"async_update_type": update_type, "max_shape": list(max_shape)},
    )


def _async_curve_against(qtbot, mocked_client, monkeypatch, y_source, x_source):
    """Draw ``y_source`` against ``x_source`` and return the curve with its x and y data."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    curve = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "async_device"
    update = _make_update([y_source, x_source])
    assert wf._render_async_curve(curve, update, y_source, x_source.key)
    return wf, curve, curve.get_data()


def test_async_curve_is_paired_with_its_x_inside_each_acquisition(
    qtbot, mocked_client, monkeypatch
):
    """
    The sub-signals of one AsyncMultiSignal are drawn against each other fragment by
    fragment, and only the acquisitions both have: one that x misses is left out.
    """
    y = _fragment_source("ysig", [10, 11], [20, 21, 22], [30], ordinals=(0, 1, 2))
    x = _fragment_source("xsig", [100, 101], [300], ordinals=(0, 2))
    wf, curve, (x_data, y_data) = _async_curve_against(qtbot, mocked_client, monkeypatch, y, x)
    np.testing.assert_array_equal(x_data, [100, 101, 300])
    np.testing.assert_array_equal(y_data, [10, 11, 30])
    assert wf._curve_data_axes[curve] == ("async_device", "xsig")


def test_async_curve_is_not_paired_across_acquisitions(qtbot, mocked_client, monkeypatch):
    """
    Two fragments each, three values in total on both sides, but of different lengths in
    each acquisition: equal totals must not pair x of one acquisition with y of another.
    The curve is drawn against the index instead.
    """
    y = _fragment_source("ysig", [10, 11], [20])
    x = _fragment_source("xsig", [100], [110, 111])
    wf, curve, (x_data, y_data) = _async_curve_against(qtbot, mocked_client, monkeypatch, y, x)
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [10, 11, 20])
    assert wf._curve_data_axes[curve] == "index"


def test_x_label_says_index_when_no_curve_can_be_drawn_against_the_x_device(
    qtbot, mocked_client, monkeypatch
):
    """
    The x device is configured, but the only curve cannot be aligned with it and is drawn
    against the index: the axis label must say so. Once a curve is drawn against the
    device, the label names the device again.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_mode = "samx"
    y = _async_source("async_device", values=(1, 2, 3))
    standalone = CorrelationGroup.standalone("async_device", "async_device")

    wf._on_data_update(_make_update([y], group=standalone))
    assert wf._curve_data_axes[wf.curves[0]] == "index"
    assert wf.x_label_suffix == " (index)"

    x = _monitored_source("samx", values=(10, 20, 30))
    wf._on_data_update(_make_update([y, x]))
    assert wf._curve_data_axes[wf.curves[0]] == ("samx", "samx")
    assert wf.x_label_suffix == " (custom: samx-samx)"


def test_auto_x_uses_the_scan_motor_for_async_curves_of_the_scan_group(
    qtbot, mocked_client, monkeypatch
):
    """
    An async signal that declares the correlation group "monitored" delivers one value per
    scan point. In auto mode it is drawn against the scan motor like a monitored signal;
    an async curve of another group keeps the plot on the index.
    """
    created = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    curve = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    monkeypatch.setattr(wf, "_report_devices_no_file_io", lambda scan_item: ["samx"])
    wf.scan_item = mock.MagicMock()
    wf._async_curves = [curve]
    y = _async_source("async_device", values=(1, 2, 3))
    x = _monitored_source("samx", values=(10, 20, 30))
    key = ("async_device", "async_device")

    created[-1].groups = {CorrelationGroup.standalone(*key): [key]}
    wf._on_data_update(_make_update([y, x]))
    assert wf._curve_data_axes[curve] == "index"
    assert wf.x_label_suffix == " (auto: index)"

    created[-1].groups = {SCAN_GROUP: [("samx", "samx"), key]}
    wf._on_data_update(_make_update([y, x]))
    np.testing.assert_array_equal(curve.get_data()[0], [10, 20, 30])
    assert wf._curve_data_axes[curve] == ("samx", "samx")
    assert wf.x_label_suffix == " (auto: samx-samx)"


def test_auto_x_subscribes_the_scan_motor_before_the_first_binding(
    qtbot, mocked_client, monkeypatch
):
    """
    Whether an async curve follows the scan is known from the bound subscription. Before
    there is one, the DataAPI is asked: otherwise the first subscription leaves the scan
    motor out and the curve stays on the index until the next scan.
    """
    created = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    curve = wf.plot(arg1="async_device", label="async_device-async_device")
    key = ("async_device", "async_device")
    monkeypatch.setattr(wf, "_report_devices_no_file_io", lambda scan_item: ["samx"])
    monkeypatch.setattr(wf, "_alignment_labels", lambda sources, scan: {key: SCAN_GROUP})
    wf.scan_item = mock.MagicMock()
    wf._async_curves = [curve]

    wf._cleanup_data_api_subscription()
    wf._setup_data_api_subscription()
    assert created[-1].sources == [key, ("samx", "samx")]


def test_scan_status_before_the_scan_item_keeps_the_new_scan(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    The scan status can arrive before the scan item exists. The plot stays on the new scan
    instead of falling back on the latest stored one, takes the item with the first update
    of the scan, and subscribes the scan motor then: not at the next scan.
    """
    created = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("previous", 24))
    wf.plot(arg1="async_device", label="async_device-async_device")
    key = ("async_device", "async_device")
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: None)

    wf.on_scan_status({"scan_id": "scan-B", "status": "open"}, {})
    assert wf.scan_id == "scan-B" and wf.scan_item is None
    assert wf._data_subscription.sources == [key]  # the scan motor is not known yet

    item = create_dummy_scan_item(scan_id="scan-B", scan_number=25, scan_name="line_scan")
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: item)
    wf._data_subscription.groups = {SCAN_GROUP: [key]}
    y = _async_source("async_device", values=(1, 2, 3))
    wf._on_data_update(_make_update([y], scan_id="scan-B"))
    assert wf.scan_item is item
    assert wf._data_subscription.sources == [key, ("samx", "samx")]

    # The same update again does not set the sources a second time.
    count = len(created)
    wf._data_subscription.sources = [key]  # as if the motor could not be subscribed
    wf._on_data_update(_make_update([y], scan_id="scan-B"))
    assert len(created) == count and wf._data_subscription.sources == [key]


def test_late_update_of_the_scan_before_does_not_take_the_plot_back(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    The live subscription can deliver a last snapshot of the scan before, after the scan
    status moved the plot on. The plot must not adopt that scan again, whatever state its
    own scan is in: running, paused or ended. It would show an older scan as the live one.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("previous", 24))
    curve = wf.plot(arg1="bpm4i")
    item = create_dummy_scan_item(scan_id="scan-B", scan_number=25, scan_name="line_scan")
    monkeypatch.setattr(
        wf.queue.scan_storage,
        "find_scan_by_ID",
        lambda scan_id: item if scan_id == "scan-B" else None,
    )
    item.start_time = time.time() + 60  # it started after the stored scan before
    wf.on_scan_status({"scan_id": "scan-B", "status": "open"}, {})

    late = _make_update([_monitored_source("bpm4i", values=(9, 9, 9))], scan_id="previous")
    wf._on_data_update(late)
    assert wf.scan_id == "scan-B"
    assert curve.get_data()[1] is None  # nothing of the scan before is drawn

    _deliver_sync(wf, "scan-B")
    np.testing.assert_array_equal(curve.get_data()[1], [5, 6, 7])

    for status in ("paused", "open", "closed", "aborted", "halted", "user_completed"):
        item.status = status
        wf.on_scan_status({"scan_id": "scan-B", "status": status}, {})
        wf._on_data_update(late)
        assert wf.scan_id == "scan-B" and wf.scan_item is item
        np.testing.assert_array_equal(curve.get_data()[1], [5, 6, 7])


def test_async_row_is_paired_with_the_x_row_of_the_same_acquisition(
    qtbot, mocked_client, monkeypatch
):
    """An ``add_slice`` source shows its newest row: x has to be the row of that acquisition."""
    shape = {"update_type": "add_slice", "max_shape": (None, None)}
    y = _fragment_source("ysig", [1, 2, 3], [4, 5, 6], **shape)
    x = _fragment_source("xsig", [10, 20, 30], [40, 50, 60], **shape)
    _, _, (x_data, y_data) = _async_curve_against(qtbot, mocked_client, monkeypatch, y, x)
    np.testing.assert_array_equal(x_data, [40, 50, 60])
    np.testing.assert_array_equal(y_data, [4, 5, 6])

    # x has not received the newest row yet: nothing of an older row is used instead
    x_behind = _fragment_source("xsig", [10, 20, 30], **shape)
    wf, curve, (x_data, y_data) = _async_curve_against(
        qtbot, mocked_client, monkeypatch, y, x_behind
    )
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [4, 5, 6])
    assert wf._curve_data_axes[curve] == "index"

    # one scalar per acquisition is a series over all of them, not the x of the newest row:
    # three acquisitions of three samples must not pair by their equal lengths
    y_rows = _fragment_source("ysig", [1, 2, 3], [4, 5, 6], [7, 8, 9], **shape)
    x_scalars = _async_source("async_device", values=(10.0, 20.0, 30.0), entry="xsig")
    x_scalars.metadata.clear()
    wf, curve, (x_data, y_data) = _async_curve_against(
        qtbot, mocked_client, monkeypatch, y_rows, x_scalars
    )
    np.testing.assert_array_equal(x_data, [0, 1, 2])
    np.testing.assert_array_equal(y_data, [7, 8, 9])
    assert wf._curve_data_axes[curve] == "index"


def test_on_data_update_uses_backend_reconstruction_across_rebindings(
    qtbot, mocked_client, monkeypatch
):
    """
    Backend reconstruction yields the same displayed series across live appends,
    gaps, late hole fills, backfill, and scan changes.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = None  # the plot takes the scan of the first update
    scans = {
        "scan_1": _status_item("scan_1", 1, "closed"),
        "scan_2": _status_item("scan_2", 2, "closed"),
    }
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    wf.x_axis_mode["name"] = "index"

    steps = [
        # (scan_id, reason, values, ordinals)
        ("scan_1", "live", ([0.0, 1.0],), (0,)),
        ("scan_1", "live", ([0.0, 1.0], [2.0]), (0, 1)),
        ("scan_1", "live", ([0.0, 1.0], [2.0]), (0, 1)),
        ("scan_1", "live", ([0.0, 1.0], [2.0], [4.0, 5.0]), (0, 1, 3)),
        ("scan_1", "live", ([0.0, 1.0], [2.0], [3.0], [4.0, 5.0]), (0, 1, 2, 3)),
        ("scan_1", "live", ([0.0, 1.0], [2.0], [3.0], [4.0, 5.0], [6.0]), (0, 1, 2, 3, 4)),
        ("scan_1", "backfill", ([0.0, 1.0], [2.0], [3.0], [4.0, 5.0], [6.0]), tuple(range(5))),
        ("scan_2", "live", ([7.0],), (0,)),
        ("scan_2", "live", ([7.0], [8.0, 9.0]), (0, 1)),
    ]
    for scan_id, reason, values, ordinals in steps:
        source = _async_source("async_device", values=values, ordinals=ordinals, update_type="add")
        wf._on_data_update(_make_update([source], scan_id=scan_id, reason=reason))
        x_data, y_data = c.get_data()
        expected = np.concatenate([np.atleast_1d(value) for value in values])
        np.testing.assert_array_equal(y_data, expected)
        np.testing.assert_array_equal(x_data, np.arange(len(expected)))
        assert source.as_array() is source.as_array()


##################################################
# The following tests are for the Curve class
##################################################


def test_curve_set_appearance_methods(qtbot, mocked_client):
    """
    Test that the Curve appearance setter methods update the configuration properly.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="appearance_curve")
    c.set_color("#0000ff")
    c.set_symbol("x")
    c.set_symbol_color("#ff0000")
    c.set_symbol_size(10)
    c.set_pen_width(3)
    c.set_pen_style("dashdot")
    assert c.config.color == "#0000ff"
    assert c.config.symbol == "x"
    assert c.config.symbol_color == "#ff0000"
    assert c.config.symbol_size == 10
    assert c.config.pen_width == 3
    assert c.config.pen_style == "dashdot"


def test_curve_set_custom_data(qtbot, mocked_client):
    """
    Test that custom curves allow setting new data via set_data.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="custom_data_curve")
    # Change data
    c.set_data([7, 8, 9], [10, 11, 12])
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, np.array([7, 8, 9]))
    np.testing.assert_array_equal(y_data, np.array([10, 11, 12]))


def test_curve_set_data_error_non_custom(qtbot, mocked_client):
    """
    Test that calling set_data on a non-custom (device) curve raises a ValueError.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    # Create a device curve by providing device_y (which makes source 'device')
    # Assume that entry_validator returns a valid entry.
    c = wf.plot(arg1="bpm4i", label="device_curve")
    with pytest.raises(ValueError):
        c.set_data([1, 2, 3], [4, 5, 6])


def test_curve_remove(qtbot, mocked_client):
    """
    Test that calling remove() on a Curve calls its parent's remove_curve method.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c1 = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="curve_1")
    c2 = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="curve_2")

    assert len(wf.plot_item.curves) == 2
    c1.remove()
    assert len(wf.plot_item.curves) == 1
    assert c1 not in wf.plot_item.curves
    assert c2 in wf.plot_item.curves


def test_curve_dap_params_and_summary(qtbot, mocked_client):
    """
    Test that dap_params and dap_summary properties work as expected.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="dap_curve")
    c.dap_params = {"param": 1}
    c.dap_summary = {"summary": "test"}
    assert c.dap_params == {"param": 1}
    assert c.dap_summary == {"summary": "test"}


def test_curve_set_method(qtbot, mocked_client):
    """
    Test the convenience set(...) method of the Curve for updating appearance properties.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(x=[1, 2, 3], y=[4, 5, 6], label="set_method_curve")
    c.set(
        color="#123456",
        symbol="d",
        symbol_color="#654321",
        symbol_size=12,
        pen_width=5,
        pen_style="dot",
    )
    assert c.config.color == "#123456"
    assert c.config.symbol == "d"
    assert c.config.symbol_color == "#654321"
    assert c.config.symbol_size == 12
    assert c.config.pen_width == 5
    assert c.config.pen_style == "dot"


##################################################
# Settings and popups
##################################################


def test_show_curve_settings_popup(qtbot, mocked_client):
    """
    Test that show_curve_settings_popup displays the settings dialog and toggles the toolbar icon.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    curve_action = wf.toolbar.components.get_action("curve").action
    assert not curve_action.isChecked(), "Should start unchecked"

    wf.show_curve_settings_popup()

    assert wf.curve_settings_dialog is not None
    assert wf.curve_settings_dialog.isVisible()
    assert curve_action.isChecked()

    # add a new row to the curve tree
    add_action = wf.curve_settings_dialog.widget.curve_manager.toolbar.components.get_action("add")
    add_action.action.trigger()
    add_action.action.trigger()
    qtbot.wait(100)
    # Check that the new row is added
    assert wf.curve_settings_dialog.widget.curve_manager.tree.model().rowCount() == 2

    wf.curve_settings_dialog.close()
    assert wf.curve_settings_dialog is None
    assert not curve_action.isChecked(), "Should be unchecked after closing dialog"


def test_show_dap_summary_popup(qtbot, mocked_client):
    """
    Test that show_dap_summary_popup displays the DAP summary dialog and toggles the 'fit_params' toolbar icon.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client, popups=True)

    assert wf.toolbar.components.exists("fit_params")

    fit_action = wf.toolbar.components.get_action("fit_params").action
    assert fit_action.isChecked() is False

    wf.show_dap_summary_popup()

    assert wf.dap_summary_dialog is not None
    assert wf.dap_summary_dialog.isVisible()
    assert fit_action.isChecked() is True

    wf.dap_summary_dialog.close()
    assert wf.dap_summary_dialog is None
    assert fit_action.isChecked() is False


def test_show_scan_history_popup(qtbot, mocked_client):
    """
    Test that show_scan_history_popup displays the scan history browser dialog
    and toggles the toolbar action correctly.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    scan_action = wf.toolbar.components.get_action("scan_history").action
    # Initially unchecked and no dialog
    assert not scan_action.isChecked()
    assert wf.scan_history_dialog is None

    # Show the popup
    wf.show_scan_history_popup()
    # Dialog should exist and be visible, action checked
    assert wf.scan_history_dialog is not None
    assert wf.scan_history_dialog.isVisible()
    assert scan_action.isChecked()
    # The embedded widget is the picker made of the HDF5 viewer's scan and signal lists
    assert isinstance(wf.scan_history_widget, HistoryPicker)
    assert wf.scan_history_dialog.windowTitle() == f"{wf.object_name} · add from history"

    # Close the dialog (triggers _scan_history_closed)
    wf.scan_history_dialog.close()
    # Dialog reference should be cleared and action unchecked
    assert wf.scan_history_dialog is None
    assert not scan_action.isChecked()


def test_history_picker_adds_and_removes_history_curves(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    inject_scan_history(wf, scan_history_factory, ("hist_pick", 3))
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist_pick")

    wf.show_scan_history_popup()
    picker = wf.scan_history_widget
    qtbot.waitUntil(lambda: picker.scan_list.model.rowCount() == 1)
    assert picker.scan_list.select("hist_pick")
    # The Y buttons show what the plot holds of the scan; there is no X button.
    assert picker.signal_list.y_signals() == [("bpm4i", "bpm4i")]
    assert picker.signal_list.picker

    picker.signal_list.toggle_y(("samx", "samx"))
    assert [c.name() for c in wf.curves] == ["bpm4i-bpm4i-scan-3", "samx-samx-scan-3"]
    assert ("samx", "samx") in picker.signal_list.y_signals()

    picker.signal_list.toggle_y(("bpm4i", "bpm4i"))
    assert [c.name() for c in wf.curves] == ["samx-samx-scan-3"]
    assert picker.signal_list.y_signals() == [("samx", "samx")]
    wf.scan_history_dialog.close()


#####################################################
# The following tests are for the dataset-size guard
#####################################################


def test_skip_large_dataset_warning_property(qtbot, mocked_client, monkeypatch):
    """
    Verify the getter and setter of skip_large_dataset_warning work correctly.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    # Default should be False
    assert wf.skip_large_dataset_warning is False

    # Set to True
    wf.skip_large_dataset_warning = True
    assert wf.skip_large_dataset_warning is True

    # Toggle back to False
    wf.skip_large_dataset_warning = False
    assert wf.skip_large_dataset_warning is False


def test_skip_large_dataset_check_property(qtbot, mocked_client, monkeypatch):
    """
    Verify the getter and setter of the per-plot skip_large_dataset_check flag.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    assert wf.skip_large_dataset_check is False
    wf.skip_large_dataset_check = True
    assert wf.skip_large_dataset_check is True


def test_max_dataset_size_mb_property(qtbot, mocked_client, monkeypatch):
    """
    Verify getter, setter, and validation of max_dataset_size_mb.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    # Default from WaveformConfig is 10 MB
    assert wf.max_dataset_size_mb == 10

    # Set to a valid new value
    wf.max_dataset_size_mb = 5.5
    assert wf.max_dataset_size_mb == 5.5
    # Ensure the config is updated too
    assert wf.config.max_dataset_size_mb == 5.5

    # The config survives a round-trip through the widget config dict
    assert wf._config_dict["max_dataset_size_mb"] == 5.5


def _oversized(monkeypatch, wf, size_mb=50.0, shape=(100, 1000)):
    """Make every source of the widget look oversized, with a known shape."""
    monkeypatch.setattr(
        Waveform, "_estimate_source_bytes", lambda self, scan, source: int(size_mb * 1024 * 1024)
    )
    monkeypatch.setattr(Waveform, "_stored_shape", lambda self, scan, device, entry: shape)
    return wf


def test_small_dataset_loads_without_prompt(qtbot, mocked_client, monkeypatch):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    monkeypatch.setattr(Waveform, "_estimate_source_bytes", lambda self, scan, source: 1024)
    with mock.patch.object(wf, "_confirm_large_dataset") as dialog:
        kept = wf._filter_oversized_sources([("bpm4i", "bpm4i")], "scan-1")
    dialog.assert_not_called()
    assert kept == [("bpm4i", "bpm4i")]


def test_live_and_skip_check_bypass_the_gate(qtbot, mocked_client, monkeypatch):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    _oversized(monkeypatch, wf)
    sources = [("waveform", "waveform_waveform")]
    with mock.patch.object(wf, "_confirm_large_dataset") as dialog:
        assert wf._filter_oversized_sources(sources, "live") == sources
        assert wf._filter_oversized_sources(sources, None) == sources
        wf.skip_large_dataset_check = True
        assert wf._filter_oversized_sources(sources, "scan-1") == sources
    dialog.assert_not_called()


def test_oversized_dataset_prompts_per_dataset_and_loads_on_accept(
    qtbot, mocked_client, monkeypatch
):
    """The user decides per dataset; an accepted dataset is loaded and is not
    re-prompted when the subscription is rebuilt."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    _oversized(monkeypatch, wf, size_mb=50.0, shape=(100, 1000))
    sources = [("waveform", "waveform_waveform"), ("bpm4i", "bpm4i")]

    with mock.patch.object(wf, "_confirm_large_dataset", return_value=True) as dialog:
        kept = wf._filter_oversized_sources(sources, "scan-1")
    assert kept == sources
    # One prompt per dataset, carrying the dataset identity and its shape.
    assert dialog.call_count == 2
    first = dialog.call_args_list[0]
    assert first.kwargs["source"] == ("waveform", "waveform_waveform")
    assert first.kwargs["shape"] == (100, 1000)
    assert first.args[0] == pytest.approx(50.0)

    with mock.patch.object(wf, "_confirm_large_dataset") as dialog2:
        assert wf._filter_oversized_sources(sources, "scan-1") == sources
    dialog2.assert_not_called()


def test_declined_dataset_is_not_loaded_but_others_are(qtbot, mocked_client, monkeypatch):
    """Declining drops only that dataset — the curve stays (empty), it is not
    hidden, and the remaining datasets still load."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    def estimate(self, scan, source):
        return 50 * 1024 * 1024 if source[0] == "waveform" else 1024

    monkeypatch.setattr(Waveform, "_estimate_source_bytes", estimate)
    monkeypatch.setattr(Waveform, "_stored_shape", lambda self, scan, device, entry: (100, 1000))
    sources = [("waveform", "waveform_waveform"), ("bpm4i", "bpm4i")]

    with mock.patch.object(wf, "_confirm_large_dataset", return_value=False) as dialog:
        kept = wf._filter_oversized_sources(sources, "scan-1")
    dialog.assert_called_once()
    assert kept == [("bpm4i", "bpm4i")]


def test_skip_large_dataset_warning_suppresses_dialog(qtbot, mocked_client, monkeypatch):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    _oversized(monkeypatch, wf)
    wf.skip_large_dataset_warning = True
    with mock.patch.object(wf, "_confirm_large_dataset") as dialog:
        kept = wf._filter_oversized_sources([("waveform", "waveform_waveform")], "scan-1")
    dialog.assert_not_called()
    assert kept == []


def _failed_source(device, error):
    """A source whose stored data could not be read, as the Data API hands it over."""
    return SourceData(
        device=device,
        entry=device,
        kind="monitored",
        ordinals=(),
        values=(),
        timestamps=(),
        complete=True,
        metadata={"error": error},
    )


def _history_waveform(qtbot, mocked_client, scan_history_factory, *scans):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, *scans)
    return wf


@pytest.mark.parametrize(
    "sources, reason",
    [
        # (1) its own source failed
        (
            [_failed_source("bpm4i", "file locking flag values don't match")],
            "file locking flag values don't match",
        ),
        # (2) the x source of its scan failed
        (
            [
                _monitored_source("bpm4i", values=(5, 6, 7)),
                _failed_source("samx", "Stored signal is missing."),
            ],
            "Stored signal is missing.",
        ),
        # (5) its source is not in the scan: the read ended without it
        ([_monitored_source("samx", values=(10, 20, 30))], "not available in this scan"),
    ],
    ids=["own-source", "x-source", "not-in-scan"],
)
def test_history_curve_that_can_get_no_data_stops_waiting_with_the_reason(
    qtbot, mocked_client, scan_history_factory, monkeypatch, sources, reason
):
    _fake_bridge_factory(monkeypatch)
    wf = _history_waveform(qtbot, mocked_client, scan_history_factory, ("hist1", 1))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    assert wf.history_curve_waiting(c.name())
    assert wf.history_curve_error(c.name()) is None

    with qtbot.waitSignal(wf.history_read_failed) as failed:
        wf._on_history_data_update(_make_update(sources, scan_id="hist1", reason="history"))
    assert failed.args == ["hist1"]
    assert wf.history_curve_error(c.name()) == reason
    assert not wf.history_curve_waiting(c.name())


def test_history_curve_keeps_waiting_while_the_read_of_its_scan_goes_on(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = _history_waveform(qtbot, mocked_client, scan_history_factory, ("hist1", 1))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    # More of the x source is to come, and a rebind carries no data at all: no verdict yet.
    loading = replace(_monitored_source("samx", values=(10, 20)), complete=False)
    wf._on_history_data_update(_make_update([loading], scan_id="hist1", reason="history"))
    wf._on_history_data_update(_make_update([], scan_id="hist1", reason="rebind"))
    assert wf.history_curve_waiting(c.name())
    assert wf.history_curve_error(c.name()) is None


def test_history_curve_of_a_declined_dataset_fails_without_a_read(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    # (3) the user said no to loading it
    bridges = _fake_bridge_factory(monkeypatch)
    wf = _history_waveform(qtbot, mocked_client, scan_history_factory, ("hist1", 1))
    _oversized(monkeypatch, wf)
    with mock.patch.object(wf, "_confirm_large_dataset", return_value=False):
        c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    assert "hist1" not in wf._history_subscriptions
    assert not [bridge for bridge in bridges if bridge.scan == "hist1"]
    assert wf.history_curve_error(c.name()) == "not loaded: it is larger than the size limit"
    assert not wf.history_curve_waiting(c.name())

    # Loading it anyway reads the scan again, without asking a second time.
    with mock.patch.object(wf, "_confirm_large_dataset", return_value=False) as ask:
        wf.load_history_sources("hist1", [("bpm4i", "bpm4i")])
    ask.assert_not_called()
    assert [bridge.scan for bridge in bridges] == ["hist1"]
    assert wf.history_curve_error(c.name()) is None
    assert wf.history_curve_waiting(c.name())


def test_history_curve_fails_when_the_read_of_its_scan_cannot_start(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    # (4) the subscription itself raised
    def refuse(*_args, **_kwargs):
        raise RuntimeError("no data path serves this scan")

    fake_data_subscriptions(monkeypatch, refuse)
    wf = _history_waveform(qtbot, mocked_client, scan_history_factory, ("hist1", 1))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    assert wf.history_curve_error(c.name()) == "no data path serves this scan"
    assert not wf.history_curve_waiting(c.name())


def test_read_history_again_reads_only_the_scan_that_failed(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = _history_waveform(qtbot, mocked_client, scan_history_factory, ("hist1", 1), ("hist2", 2))
    failed = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    drawn = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist2")
    wf._on_history_data_update(
        _make_update(
            [_monitored_source("bpm4i", values=(1, 2)), _monitored_source("samx", values=(3, 4))],
            scan_id="hist2",
            reason="history",
        )
    )
    wf._on_history_data_update(
        _make_update([_failed_source("bpm4i", "busy")], scan_id="hist1", reason="history")
    )
    old_bridge, other_bridge = (
        wf._history_subscriptions["hist1"],
        wf._history_subscriptions["hist2"],
    )
    assert wf.history_curve_error(failed.name()) == "busy"

    wf.read_history_again("hist1")

    assert old_bridge.closed
    assert wf._history_subscriptions["hist1"] is not old_bridge
    assert wf._history_subscriptions["hist2"] is other_bridge and not other_bridge.closed
    assert wf.history_curve_error(failed.name()) is None
    assert wf.history_curve_waiting(failed.name())
    np.testing.assert_array_equal(drawn.get_data()[1], [1, 2])
    # The new read delivers: the curve draws and has no error any more.
    wf._on_history_data_update(
        _make_update(
            [_monitored_source("bpm4i", values=(7, 8)), _monitored_source("samx", values=(1, 2))],
            scan_id="hist1",
            reason="history",
        )
    )
    np.testing.assert_array_equal(failed.get_data()[1], [7, 8])
    assert not wf.history_curve_waiting(failed.name())


def test_history_subscription_gates_before_reading(qtbot, mocked_client, monkeypatch):
    """No bridge (and therefore no file read) is created for a declined
    dataset."""
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.plot("bpm4i")  # a configured curve, so the widget has sources to bind
    _oversized(monkeypatch, wf)
    bridges.clear()

    with mock.patch.object(wf, "_confirm_large_dataset", return_value=False):
        wf._setup_data_api_subscription(scan="scan-1")
    assert not bridges
    assert wf._data_subscription is None

    with mock.patch.object(wf, "_confirm_large_dataset", return_value=True):
        wf._setup_data_api_subscription(scan="scan-1")
    assert bridges and bridges[-1].scan == "scan-1"
    # The gate is decided up front, so the bridge itself is never size-gated.
    assert getattr(bridges[-1], "size_limit_bytes", None) is None


def test_describe_dataset_reports_point_counts():
    assert "1,000 points" in Waveform._describe_dataset(("det", "sig"), (1000,))
    text = Waveform._describe_dataset(("det", "sig"), (100, 1000))
    assert "100 points x 1,000 samples" in text
    assert "'det-sig'" in text


def _open_dialog_and_click(handler):
    """
    Utility that schedules *handler* to run as soon as a modal
    dialog is shown.  Returns a function suitable for QTimer.singleShot.
    """

    def _cb():
        # Locate the active modal dialog
        dlg = QApplication.activeModalWidget()
        assert isinstance(dlg, QDialog), "No active modal dialog found"
        handler(dlg)

    return _cb


def test_dialog_accept_real_interaction(qtbot, mocked_client, monkeypatch):
    """
    End-to-end: user changes the limit spinner to 5 MiB, ticks
    'don't show again', then presses YES.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.max_dataset_size_mb = 1

    def handler(dlg):
        spin: QDoubleSpinBox = dlg.findChild(QDoubleSpinBox)
        chk: QCheckBox = dlg.findChild(QCheckBox)
        btns: QDialogButtonBox = dlg.findChild(QDialogButtonBox)

        spin.setValue(5)
        chk.setChecked(True)

        yes_btn = btns.button(QDialogButtonBox.Yes)
        yes_btn.click()

    QTimer.singleShot(0, _open_dialog_and_click(handler))

    accepted = wf._confirm_large_dataset(4.6)
    assert accepted is True
    assert wf.max_dataset_size_mb == 5
    assert wf.skip_large_dataset_warning is True


def test_dialog_reject_real_interaction(qtbot, mocked_client, monkeypatch):
    """
    End-to-end: user leaves spinner unchanged, ticks 'don't show again',
    and presses NO.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.max_dataset_size_mb = 1

    def handler(dlg):
        chk: QCheckBox = dlg.findChild(QCheckBox)
        btns: QDialogButtonBox = dlg.findChild(QDialogButtonBox)

        chk.setChecked(True)
        no_btn = btns.button(QDialogButtonBox.No)
        no_btn.click()

    QTimer.singleShot(0, _open_dialog_and_click(handler))

    accepted = wf._confirm_large_dataset(4.6)
    assert accepted is False
    assert wf.skip_large_dataset_warning is True
    # Limit remains unchanged
    assert wf.max_dataset_size_mb == 1


def test_update_with_scan_history_by_index(qtbot, mocked_client, scan_history_factory, monkeypatch):
    """
    Test that update_with_scan_history by index loads the correct historical scan.
    """
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    hist1, hist2 = inject_scan_history(wf, scan_history_factory, ("hist1", 1), ("hist2", 2))

    assert len(wf.client.history._scan_ids) == 2, "Expected two history scans"

    # Do history curve plotting
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    wf.plot(device_y="bpm4i", scan_number=2)

    assert len(wf.plot_item.curves) == 2, "Expected two curves for history scans"
    c1, c2 = wf.plot_item.curves
    # First curve should be for hist1, second for hist2
    assert c1.config.signal.device == "bpm4i"
    assert c1.config.signal.signal == "bpm4i"
    assert c1.config.scan_id == "hist1"
    assert c1.config.scan_number == 1
    assert c1.name() == "bpm4i-bpm4i-scan-1"

    assert c2.config.signal.device == "bpm4i"
    assert c2.config.signal.signal == "bpm4i"
    assert c2.config.scan_id == "hist2"
    assert c2.config.scan_number == 2
    assert c2.name() == "bpm4i-bpm4i-scan-2"

    # One scan-bound subscription per pinned history scan.
    history_scans = {bridge.scan for bridge in bridges if not bridge.closed}
    assert history_scans == {"hist1", "hist2"}

    wf.update_with_scan_history(scan_id="hist1")

    assert [label.text for _, label in wf.info_label.items] == [
        "Scan: 1 (history)",
        "Scan Name: line_scan",
    ]


def test_on_scan_status_clears_info_label_when_scan_item_is_missing(
    qtbot, mocked_client, monkeypatch
):
    """Regression: a scan whose ScanItem is not in scan storage kept the previous scan's rows."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.show_info_label = True
    scan_item = ScanItem(queue_id="queue-1", scan_number=1, scan_id="scan-1", status="open")
    scan_item.status_message = messages.ScanStatusMessage(
        scan_id="scan-1", scan_number=1, scan_name="line_scan", status="open", info={}
    )
    storage = {"scan-1": scan_item}
    monkeypatch.setattr(
        wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: storage.get(scan_id)
    )

    wf.on_scan_status({"scan_id": "scan-1", "status": "open"}, {})
    assert [label.text for _, label in wf.info_label.items] == [
        "Scan: 1 (live)",
        "Scan Name: line_scan",
    ]

    wf.on_scan_status({"scan_id": "scan-2", "status": "closed"}, {})

    assert wf.scan_id == "scan-2"
    assert wf.info_label.rows == []
    assert not wf.info_label.isVisible()


def test_update_with_scan_history_labels_running_scan_as_live(qtbot, mocked_client, monkeypatch):
    """Regression: a Waveform created during a running scan labelled the live scan '(history)'."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    scan_item = ScanItem(queue_id="queue-1", scan_number=9, scan_id="scan-9", status="open")
    scan_item.status_message = messages.ScanStatusMessage(
        scan_id="scan-9", scan_number=9, scan_name="line_scan", status="open", info={}
    )
    mocked_client.queue.scan_storage.current_scan = scan_item

    wf.update_with_scan_history(-1)

    assert wf.scan_item is scan_item
    assert [label.text for _, label in wf.info_label.items] == [
        "Scan: 9 (live)",
        "Scan Name: line_scan",
    ]


def test_history_curve_receives_data_from_scan_bound_subscription(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    History curve data flows through a DataAPI subscription bound to the
    pinned scan id; updates are routed by scan id and rendered against the
    auto-resolved x device.
    """
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))

    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    history_bridge = wf._history_subscriptions["hist1"]
    assert history_bridge in bridges
    assert history_bridge.scan == "hist1"
    assert ("bpm4i", "bpm4i") in history_bridge.sources
    # Auto mode pulls in the scan's first report device as x source.
    assert ("samx", "samx") in history_bridge.sources

    update = _make_update(
        [
            _monitored_source("bpm4i", values=(5, 6, 7)),
            _monitored_source("samx", values=(10, 20, 30)),
        ],
        scan_id="hist1",
        reason="history",
    )
    assert history_bridge.slot == wf._on_history_data_update
    wf._on_history_data_update(update)

    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(x_data, [10, 20, 30])
    np.testing.assert_array_equal(y_data, [5, 6, 7])

    # Updates for other scans do not touch the pinned curve.
    other = _make_update([_monitored_source("bpm4i", values=(1, 1, 1))], scan_id="other-scan")
    wf._on_history_data_update(other)
    _, y_data = c.get_data()
    np.testing.assert_array_equal(y_data, [5, 6, 7])


def test_history_curve_grows_while_the_stored_scan_is_loading(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    A large stored scan arrives in several "history" updates; the curve shows what is
    loaded so far and ends with the whole scan.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")

    for rows in (2, 4, 5):
        update = _make_update(
            [
                _monitored_source("bpm4i", values=(5, 6, 7, 8, 9)[:rows]),
                _monitored_source("samx", values=(10, 20, 30, 40, 50)[:rows]),
            ],
            scan_id="hist1",
            reason="history",
        )
        wf._on_history_data_update(replace(update, complete=rows == 5))
        x_data, y_data = c.get_data()
        np.testing.assert_array_equal(x_data, (10, 20, 30, 40, 50)[:rows])
        np.testing.assert_array_equal(y_data, (5, 6, 7, 8, 9)[:rows])


def test_plot_range_follows_a_history_curve_that_loads_in_blocks(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    The range is set with the first block; it has to follow the later blocks, or the plot
    ends up showing only the start of the scan. A user who zoomed meanwhile keeps the zoom.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.x_mode = "index"
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")

    def deliver(rows, complete):
        source = replace(_monitored_source("bpm4i", values=tuple(range(rows))), complete=complete)
        wf._on_history_data_update(
            replace(_make_update([source], scan_id="hist1", reason="history"), complete=complete)
        )
        return wf.plot_item.vb.viewRange()[0]

    assert deliver(100, complete=False)[1] < 150
    assert 400 < deliver(500, complete=False)[1] < 600
    x_range = deliver(1000, complete=True)
    assert x_range[0] <= 0 and 999 <= x_range[1] < 1200

    # the same again, but the user zooms in after the first block
    wf2 = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf2, scan_history_factory, ("hist1", 1))
    wf2.x_mode = "index"
    wf2.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    source = replace(_monitored_source("bpm4i", values=tuple(range(100))), complete=False)
    wf2._on_history_data_update(
        replace(_make_update([source], scan_id="hist1", reason="history"), complete=False)
    )
    wf2.plot_item.vb.setXRange(10, 20, padding=0)
    source = replace(_monitored_source("bpm4i", values=tuple(range(1000))), complete=True)
    wf2._on_history_data_update(_make_update([source], scan_id="hist1", reason="history"))
    assert wf2.plot_item.vb.viewRange()[0] == [10, 20]


def _view_source(rows, total, window=None, loaded=None, overview_bin=1000):
    """A source the DataAPI holds as an overview plus a window: points at their row numbers."""
    rows = np.asarray(rows, dtype=np.int64)
    return SourceData(
        device="bpm4i",
        entry="bpm4i",
        kind="async",
        ordinals=rows,
        values=(rows % 97).astype(np.uint16),
        timestamps=np.full(len(rows), None, dtype=object),
        complete=False,
        metadata={
            "view": {
                "total_rows": total,
                "loaded_rows": total if loaded is None else loaded,
                "overview_bin": overview_bin,
                "window": window,
                "points": len(rows),
            }
        },
    )


def _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch, x_mode="index"):
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.resize(1000, 600)
    wf.x_mode = x_mode
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    monkeypatch.setattr(wf, "_loads_as_view", lambda scan, source, sources=None: True)
    curve = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    return wf, curve, wf._history_subscriptions["hist1"], bridges


def test_view_curve_is_drawn_against_its_rows(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    A column the DataAPI holds as an overview is not loaded whole: no size question, and
    the points are drawn at their row numbers.
    """
    wf, curve, bridge, _ = _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch)
    assert bridge.view_limit_bytes == 100 * 1024 * 1024

    overview = np.arange(0, 2_000_000, 500)
    wf._on_history_data_update(
        _make_update(
            [_view_source(overview, 2_000_000, loaded=1_000_000)], scan_id="hist1", reason="history"
        )
    )
    x_data, y_data = curve.get_data()
    np.testing.assert_array_equal(x_data, overview)
    np.testing.assert_array_equal(y_data, overview % 97)
    assert curve._view["points"] == 4000 and curve._view["total_rows"] == 2_000_000
    assert curve._view["loaded_rows"] == 1_000_000 and curve._view_pending is None
    # while the overview streams and the plot follows it, nothing is asked for
    wf._request_views()
    assert bridge.view_requests == []
    # the user zooms in during the load: the rows in view are asked for at once
    wf.plot_item.vb.setXRange(1000, 5000, padding=0)
    wf._request_views()
    assert [request[:3] for request in bridge.view_requests] == [(("bpm4i", "bpm4i"), 0, 9002)]
    assert curve._view_pending == (0, 9002)


def test_source_paired_with_the_scan_motor_is_not_held_as_a_view(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    In auto mode x is the motor of the scan. A monitored signal is paired with it row by
    row: reduced each on its own, x and y would lose the rows they do not share. Such a
    source is held whole. A source in another group is drawn against the index, so it
    may be held as a view.
    """
    wf, _, bridge, _ = _view_waveform(
        qtbot, mocked_client, scan_history_factory, monkeypatch, x_mode="auto"
    )
    assert wf._history_x_keys["hist1"] is not None
    assert bridge.view_limit_bytes is None

    x_key = wf._history_x_keys["hist1"]
    other = CorrelationGroup.standalone("bpm4i", "bpm4i")
    monkeypatch.setattr(
        wf,
        "_alignment_labels",
        lambda sources, scan: {x_key: SCAN_GROUP, ("bpm4i", "bpm4i"): other},
    )
    assert wf._view_limit_bytes("hist1", [("bpm4i", "bpm4i")]) == 100 * 1024 * 1024


def test_monitored_source_held_as_a_view_is_drawn_and_asks_for_its_rows(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """A view is drawn as a view whatever the kind of its source, and takes part in zooming."""
    wf, curve, bridge, _ = _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch)
    total = 2_000_000
    source = replace(_view_source(np.arange(0, total, 500), total), kind="monitored")
    wf._on_history_data_update(_make_update([source], scan_id="hist1", reason="history"))
    assert curve._view is not None and curve._view["total_rows"] == total
    np.testing.assert_array_equal(curve.get_data()[0], np.arange(0, total, 500))
    wf.plot_item.vb.setXRange(500_000, 510_000, padding=0)
    wf._request_views()
    assert len(bridge.view_requests) == 1


def test_view_curve_reports_the_bounds_of_all_rows_read(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    Autorange asks the curve for its bounds. With clipToView and downsampling pyqtgraph
    answers from what is drawn, which changes with the view and moves the view again. A
    view curve answers with the rows read so far and their extremes, whatever is drawn.
    """
    wf, curve, _, _ = _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch)
    overview = np.arange(0, 1_000_000, 500)
    wf._on_history_data_update(
        _make_update(
            [_view_source(overview, 2_000_000, loaded=1_000_000)], scan_id="hist1", reason="history"
        )
    )
    assert curve.dataBounds(0) == (0.0, 999_999.0)
    assert curve.dataBounds(1) == (0.0, 96.0)
    # zoomed in, the curve draws a few points only; the bounds stay those of the series
    wf.plot_item.vb.setXRange(1000, 2000, padding=0)
    QApplication.processEvents()
    assert curve.dataBounds(0) == (0.0, 999_999.0) and curve.dataBounds(1) == (0.0, 96.0)
    # a curve without such bounds answers as pyqtgraph does
    curve._full_bounds = None
    assert curve.dataBounds(0) != (0.0, 999_999.0)


def test_view_box_that_ranges_by_itself_is_left_alone_while_a_history_curve_loads(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    With autorange on, the view box follows the data at the next paint. The waveform must
    not set a range of its own on top: two ranges per update with different padding make
    the plot jitter while a large scan loads.
    """
    wf, curve, bridge, _ = _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch)
    wf.show()
    qtbot.waitExposed(wf)
    wf.auto_range_x = True
    wf.auto_range_y = True
    calls = []
    monkeypatch.setattr(wf, "auto_range", lambda *args, **kwargs: calls.append(args))

    for loaded in (500_000, 1_000_000, 2_000_000):
        overview = np.arange(0, loaded, 500)
        wf._on_history_data_update(
            _make_update(
                [_view_source(overview, 2_000_000, loaded=loaded)],
                scan_id="hist1",
                reason="history",
            )
        )
        assert wf._history_view_untouched()
        qtbot.wait(50)  # a paint: the view box ranges by itself
    assert calls == []
    # still following: nothing is asked for while the overview streams
    assert bridge.view_requests == []
    x_range = wf.plot_item.vb.viewRange()[0]
    assert x_range[0] <= 0 and 1_999_999 <= x_range[1] < 2_200_000

    # a zoom ends the following
    wf.plot_item.vb.setXRange(1000, 5000, padding=0)
    assert not wf._history_view_untouched()


def test_view_curve_asks_for_the_visible_rows_with_a_margin(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    wf, curve, bridge, _ = _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch)
    total = 2_000_000
    overview = np.arange(0, total, 500)
    wf._on_history_data_update(
        _make_update([_view_source(overview, total)], scan_id="hist1", reason="history")
    )

    # the whole column in view: the overview is as fine as the plot can show
    wf.plot_item.vb.setXRange(0, total, padding=0)
    wf._request_views()
    assert bridge.view_requests == []

    # zoomed in to 10,000 rows: they are asked for with one view width on each side
    wf.plot_item.vb.setXRange(500_000, 510_000, padding=0)
    wf._request_views()
    ((key, first, last, max_points),) = bridge.view_requests
    assert key == ("bpm4i", "bpm4i")
    assert (first, last) == (500_000 - 10_001, 510_001 + 10_001)
    assert max_points == max(200, int(wf.plot_item.vb.width())) * 4 * 3
    assert curve._view_pending == (489_999, 520_002)
    # the same view again does not ask twice
    wf._request_views()
    assert len(bridge.view_requests) == 1

    # the rows arrive: nothing is pending any more, the curve knows its window
    window = {"start": first, "stop": last, "bin": 4}
    rows = np.unique(np.concatenate([overview, np.arange(first, last, 2)]))
    wf._on_history_data_update(
        _make_update([_view_source(rows, total, window=window)], scan_id="hist1", reason="history")
    )
    assert curve._view_pending is None
    assert curve._view["window"] == {"start": 489_999, "stop": 520_002, "bin": 4}

    # a pan inside the window needs nothing, a pan out of it asks again
    wf.plot_item.vb.setXRange(495_000, 505_000, padding=0)
    wf._request_views()
    assert len(bridge.view_requests) == 1
    wf.plot_item.vb.setXRange(515_000, 525_000, padding=0)
    wf._request_views()
    assert len(bridge.view_requests) == 2
    # zooming in far enough asks for a finer window, then every row
    wf._on_history_data_update(
        _make_update(
            [_view_source(rows, total, window={"start": 504_999, "stop": 535_002, "bin": 64})],
            scan_id="hist1",
            reason="history",
        )
    )
    wf.plot_item.vb.setXRange(519_000, 520_000, padding=0)
    wf._request_views()
    assert len(bridge.view_requests) == 3 and bridge.view_requests[-1][1:3] == (517_999, 521_002)


def test_cleared_view_curve_keeps_no_bounds_and_asks_for_no_rows(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    Clearing a curve also drops what it knows about its stored column: an autorange must
    not go back to the bounds of the cleared series, and a zoom must not ask for its rows.
    """
    wf, curve, bridge, _ = _view_waveform(qtbot, mocked_client, scan_history_factory, monkeypatch)
    total = 2_000_000
    wf._on_history_data_update(
        _make_update(
            [_view_source(np.arange(0, total, 500), total)], scan_id="hist1", reason="history"
        )
    )
    wf.plot_item.vb.setXRange(500_000, 510_000, padding=0)
    wf._request_views()
    assert curve._view_pending is not None and len(bridge.view_requests) == 1
    assert curve.dataBounds(0) == (0.0, 1_999_999.0)

    curve.clear_data()
    assert curve._full_bounds is None and curve._view is None and curve._view_pending is None
    assert curve.dataBounds(0) != (0.0, 1_999_999.0)
    wf.plot_item.vb.setXRange(600_000, 610_000, padding=0)
    wf._request_views()
    assert len(bridge.view_requests) == 1
    assert curve.get_data()[1] is None or len(curve.get_data()[1]) == 0


@pytest.mark.parametrize("mode", ["auto", "timestamp", "index", "samx"])
def test_history_curve_x_modes_pre_plot(
    qtbot, mocked_client, scan_history_factory, mode, monkeypatch
):
    """
    Test that history curves respect x_mode when set before plotting.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    hist1, hist2 = inject_scan_history(wf, scan_history_factory, ("hist1", 1), ("hist2", 2))
    wf.x_mode = mode
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    assert c.config.current_x_mode == mode


@pytest.mark.parametrize("mode", ["auto", "timestamp", "index", "samx"])
def test_history_curve_x_modes_post_plot(
    qtbot, mocked_client, scan_history_factory, mode, monkeypatch
):
    """
    Test that changing x_mode after plotting history curves updates the curve on refresh.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    hist1, hist2 = inject_scan_history(wf, scan_history_factory, ("hist1", 1), ("hist2", 2))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    # Change x_mode after plotting
    wf.x_mode = mode
    # Refresh history curves
    wf._refresh_history_curves()
    assert c.config.current_x_mode == mode


@pytest.mark.parametrize("removal", ["remove_curve", "clear_all"])
def test_removed_history_curve_leaves_history_tracking(
    qtbot, mocked_client, scan_history_factory, removal
):
    """
    Regression for #1314: a removed history curve must not stay in the list of curves
    refreshed from the scan history.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.x_mode = "index"
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    assert wf._history_curves == [c]

    if removal == "remove_curve":
        wf.remove_curve(c.name())
    else:
        wf.clear_all()

    assert wf._history_curves == []


def test_history_refresh_skips_curve_that_is_no_longer_history(
    qtbot, mocked_client, scan_history_factory
):
    """
    Regression for #1314: a curve whose source is no longer 'history' is dropped from the
    history refresh instead of raising "Source device do not allow custom data setting."
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.x_mode = "index"
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    c.config.source = "device"
    c.config.scan_id = None
    c.config.scan_number = None

    wf._refresh_history_curves()

    assert wf._history_curves == []


def test_removed_dap_curve_leaves_dap_tracking(qtbot, mocked_client_with_dap):
    """
    Removing a device curve also removes its DAP child; neither may stay tracked as a DAP curve.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.plot(arg1="bpm4i", label="bpm4i-bpm4i")
    dap_curve = wf.add_dap_curve(device_label="bpm4i-bpm4i", dap_name="GaussianModel")
    assert wf._dap_curves == [dap_curve]

    wf.remove_curve("bpm4i-bpm4i")

    assert wf.curves == []
    assert wf._dap_curves == []


def test_history_curve_incompatible_x_mode_hides_curve(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    Test that setting an x_mode not present in stored data hides the history curve.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "nonexistent_device"
    # Inject history scan for this test
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_bad", 1))
    # Plot history curve
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=history_msg.scan_id)
    # Curve should be hidden due to incompatible x_mode
    assert not c.isVisible()


def test_history_curve_no_stored_data_raises(
    qtbot, mocked_client, monkeypatch, suppress_message_box
):
    """
    Test that plotting a history curve when stored_data_info is missing
    raises ValueError (metadata-level validation kept from the legacy fetch).
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    # Create a dummy scan_item lacking stored_data_info
    dummy_scan = SimpleNamespace(
        _msg=SimpleNamespace(stored_data_info=None),
        devices={},
        metadata={"bec": {"scan_id": "dummy", "scan_number": 1, "scan_report_devices": []}},
    )
    # Force get_history_scan_item to return our dummy
    monkeypatch.setattr(wf, "get_history_scan_item", lambda scan_id, scan_index: dummy_scan)
    # Attempt to plot history curve should be suppressed by SafeSlot and return None
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="dummy", scan_number=1)
    assert c is None
    assert len(wf.curves) == 0


def test_history_curve_device_missing_returns_none(qtbot, mocked_client, scan_history_factory):
    """
    If the y-device is not in stored_data_info, plot should return None.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_dev_missing", 1))
    c = wf.plot(device_y="non-existing", signal_y="non-existing", scan_id=history_msg.scan_id)
    assert c is None


def test_history_curve_of_a_device_that_left_the_session_plots(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    A history curve is checked against what its scan stored, not against the devices of the
    current session, so scans of devices that have left the session can still be plotted.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_gone", 1))
    info = history_msg.stored_data_info["bpm4i"]["bpm4i"]
    history_msg.stored_data_info["old_diode"] = {"old_diode": info}
    assert "old_diode" not in wf.entry_validator.devices

    c = wf.plot(device_y="old_diode", scan_id=history_msg.scan_id)

    assert c is not None
    assert c.config.source == "history"
    assert c.config.signal.signal == "old_diode"
    assert c.name() == "old_diode-old_diode-scan-1"
    # Such a device can also be the x axis of the history curves that stored it.
    wf.x_mode = "old_diode"
    assert wf.x_axis_mode["entry"] == "old_diode"


def test_curve_tree_keeps_a_history_curve_of_a_device_that_left_the_session(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    # pylint: disable=import-outside-toplevel
    from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_tree import CurveTree

    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_tree", 1))
    # The scan picker of the curve rows lists the scans by number.
    wf.client.history._scan_numbers.append(1)  # pylint: disable=protected-access
    info = history_msg.stored_data_info["bpm4i"]["bpm4i"]
    history_msg.stored_data_info["old_diode"] = {"old_diode": info}
    wf.plot(device_y="old_diode", scan_id=history_msg.scan_id)

    tree = create_widget(qtbot, CurveTree, waveform=wf)
    [row] = tree.all_items
    assert row.device_edit.currentText() == "old_diode"
    assert row.entry_edit.currentText() == "old_diode"
    exported = row.export_data()
    assert (exported["signal"]["device"], exported["signal"]["signal"]) == (
        "old_diode",
        "old_diode",
    )
    assert exported["source"] == "history"

    # Applying the dialog keeps the curve.
    tree.send_curve_json()
    assert [curve.name() for curve in wf.curves] == ["old_diode-old_diode-scan-1"]


def _two_scans_numbered_11(wf, scan_history_factory):
    """Two scans that share the number 11 (e.g. after a counter reset), the older first."""
    older, newer = inject_scan_history(
        wf, scan_history_factory, ("first-11", 11), ("second-11", 11)
    )
    older.start_time = datetime(2026, 11, 14, 9, 12, 30).timestamp()
    newer.start_time = datetime(2026, 11, 16, 15, 40, 5).timestamp()
    return older, newer


def test_history_curves_of_two_scans_that_share_a_number_both_plot(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    older, newer = _two_scans_numbered_11(wf, scan_history_factory)

    first = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=older.scan_id)
    second = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=newer.scan_id)

    # The usual name while it is free; the start time tells the second one apart.
    assert first.name() == "bpm4i-bpm4i-scan-11"
    assert second.name() == "bpm4i-bpm4i-scan-11-20261116-1540"
    assert {c.config.scan_id for c in wf.curves} == {"first-11", "second-11"}
    # The same signal of the same scan is still refused.
    with pytest.raises(ValueError, match="already exists"):
        wf.plot(
            device_y="bpm4i",
            signal_y="bpm4i",
            scan_id=older.scan_id,
            _override_slot_params={"raise_error": True},
        )

    # Saved and restored, both come back under the same names.
    saved = wf.curve_json
    wf.clear_all()
    wf.curve_json = saved
    assert sorted(c.name() for c in wf.curves) == [
        "bpm4i-bpm4i-scan-11",
        "bpm4i-bpm4i-scan-11-20261116-1540",
    ]
    wf.remove_curve("bpm4i-bpm4i-scan-11-20261116-1540")
    assert [c.config.scan_id for c in wf.curves] == ["first-11"]


def test_curve_tree_keeps_two_history_curves_that_share_a_scan_number(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    # pylint: disable=import-outside-toplevel,protected-access
    from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_tree import CurveTree

    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    older, newer = _two_scans_numbered_11(wf, scan_history_factory)
    wf.client.history._scan_numbers.extend([11, 11])
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=older.scan_id)
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=newer.scan_id)

    tree = create_widget(qtbot, CurveTree, waveform=wf)
    combos = {row.config.scan_id: row.scan_index_combo for row in tree.all_items}
    # The scan selector tells the two scans 11 apart by their start time.
    assert combos["first-11"].currentText() == "11 (14 Nov 09:12:30)"
    assert combos["second-11"].currentText() == "11 (16 Nov 15:40:05)"

    tree.send_curve_json()
    assert sorted((c.name(), c.config.scan_id) for c in wf.curves) == [
        ("bpm4i-bpm4i-scan-11", "first-11"),
        ("bpm4i-bpm4i-scan-11-20261116-1540", "second-11"),
    ]


def test_history_curve_by_a_repeated_scan_number_takes_the_newest_scan(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    _older, newer = _two_scans_numbered_11(wf, scan_history_factory)

    curve = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_number=11)

    assert curve.config.scan_id == newer.scan_id


def test_live_curve_of_a_device_that_is_not_in_the_session_is_refused(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    with pytest.raises(ValueError, match="not found in current BEC session"):
        wf.plot(device_y="old_diode", _override_slot_params={"raise_error": True})
    assert wf.curves == []


def test_history_curve_custom_shape_mismatch_keeps_curve(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    For custom x-mode, an x/y row-count mismatch no longer hides the curve: the
    points both recorded are drawn.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "async_device"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_custom_shape", 1))
    # Force shape mismatch for x-data
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=history_msg.scan_id)
    assert c is not None
    assert c.isVisible()


def test_history_curve_index_mode_plots_curve(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    Test that setting x_mode to 'index' plots and shows the history curve correctly.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_index", 1))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=history_msg.scan_id)
    assert c is not None
    assert c.isVisible()
    assert c.config.current_x_mode == "index"


def test_history_curve_timestamp_mode_plots_curve(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    Test that setting x_mode to 'timestamp' plots and shows the history curve correctly.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "timestamp"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_time", 1))
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=history_msg.scan_id)
    assert c is not None
    assert c.isVisible()
    assert c.config.current_x_mode == "timestamp"


def test_history_curve_auto_valid_uses_first_report_device(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """
    Test that 'auto' x_mode uses the first available report device and shows the curve.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "auto"
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("hist_auto_valid", 1))
    # Plot history curve
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=history_msg.scan_id)
    assert c is not None
    assert c.isVisible()
    # Should have fallen back to the first scan_report_device
    assert c.config.current_x_mode == "auto"


def test_history_curve_file_not_found_returns_none(qtbot, mocked_client, scan_history_factory):
    """
    If the history file path does not exist, plot should return None.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    # Inject a valid history message then corrupt its file_path
    [history_msg] = inject_scan_history(wf, scan_history_factory, ("bad_file", 1))
    history_msg.file_path = "/nonexistent/path.h5"
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id=history_msg.scan_id)
    assert c is None


def test_history_curve_scan_not_found_returns_none(qtbot, mocked_client):
    """
    If the requested scan_id is not in history, plot should return None.
    """
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "index"
    # No history scans injected for this widget
    c = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="unknown_scan")
    assert c is None


def test_categorise_device_curves_monitored_device_with_async_signal(qtbot, mocked_client):
    """Device listed under 'monitored'
    readout priority may expose an asynchronous signal; the curve must be
    classified by the signal class, not the parent device's readout priority."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    dummy_scan = create_dummy_scan_item()
    wf.scan_item = dummy_scan

    # bpm4i is listed under 'monitored' in the dummy scan; give it an
    # additional async signal, as a mixed device would have.
    device = mocked_client.device_manager.devices["bpm4i"]
    device.signals["bpm4i_stream"] = {"value": 0.0}
    device._info["signals"]["bpm4i_stream"] = {
        "kind_str": "hinted",
        "component_name": "bpm4i_stream",
        "obj_name": "bpm4i_stream",
        "signal_class": "AsyncSignal",
    }

    c_sync = wf.plot(arg1="bpm4i", label="sync-curve")
    c_async = wf.plot(device_y="bpm4i", signal_y="bpm4i_stream", label="async-curve")

    mode = wf._categorise_device_curves()

    assert mode == "mixed"
    assert c_sync in wf._sync_curves
    assert c_async in wf._async_curves


def test_categorise_device_curves_falls_back_to_readout_priority(qtbot, mocked_client):
    """When no signal info is available (e.g. history data for a removed
    device), classification falls back to the scan's readout-priority lists."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    dummy_scan = create_dummy_scan_item()
    wf.scan_item = dummy_scan

    c_async = wf.plot(arg1="async_device", label="fallback-curve")
    # Simulate the device's signal info being unavailable.
    mocked_client.device_manager.devices["async_device"]._info = {}

    wf._categorise_device_curves()

    assert c_async in wf._async_curves


def test_x_source_resolution_does_not_open_the_data_file(qtbot, mocked_client, monkeypatch):
    """Auto x-mode must resolve the report device from in-memory metadata:
    ScanDataContainer.metadata lazily opens the HDF5 file, which would block
    the GUI thread (and would even precede the large-dataset gate)."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)

    class _ExplodingMetadata:
        def __getitem__(self, key):
            raise AssertionError("data file was opened on the GUI thread")

        def get(self, *args, **kwargs):
            raise AssertionError("data file was opened on the GUI thread")

    # History container: report device comes from the scan history message.
    history_item = SimpleNamespace(
        metadata=_ExplodingMetadata(),
        _msg=SimpleNamespace(request_inputs={"arg_bundle": ["samx", -5, 5, 10], "kwargs": {}}),
        status_message=None,
    )
    assert wf._report_devices_no_file_io(history_item) == ["samx"]
    assert wf._history_x_source_key(history_item) == ("samx", "samx")

    # Live scan item: report devices come from the status message.
    live_item = SimpleNamespace(
        metadata=_ExplodingMetadata(),
        status_message=SimpleNamespace(scan_report_devices=["samy"], info={}),
        _msg=None,
    )
    assert wf._report_devices_no_file_io(live_item) == ["samy"]


def test_x_source_falls_back_to_file_metadata_when_unavailable(qtbot, mocked_client):
    """When neither the status message nor the history message names the
    report devices, the file metadata is still consulted (last resort)."""
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    scan_item = SimpleNamespace(
        metadata={"bec": {"scan_report_devices": ["samx"]}}, status_message=None, _msg=None
    )
    assert wf._report_devices_no_file_io(scan_item) == []
    assert wf._history_x_source_key(scan_item) == ("samx", "samx")


def test_detector_shaped_history_curve_is_not_hidden(qtbot, mocked_client, monkeypatch):
    """A large detector dataset has more rows than the scan has points; it is
    plotted against the sample index, so the x/y row-count difference must not
    hide the curve (regression: large history datasets disappeared)."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "samx"  # custom device x-axis: the strictest visibility path

    stored = {
        "samx": {"samx": SimpleNamespace(shape=(100,))},
        # Flat async concatenation: 100 acquisitions x 1000 samples appended
        # along one axis — the shape a large "add" async signal really has.
        "waveform": {"waveform_waveform": SimpleNamespace(shape=(100_000,))},
        # 2-D detector data (one row per acquisition).
        "eiger": {"eiger_data": SimpleNamespace(shape=(100, 1000))},
        "bpm4i": {"bpm4i": SimpleNamespace(shape=(100,))},
    }
    scan_item = SimpleNamespace(
        _msg=SimpleNamespace(
            stored_data_info=stored,
            num_points=100,
            num_monitored_readouts=100,
            request_inputs={"arg_bundle": ["samx", -5, 5, 100], "kwargs": {}},
        ),
        status_message=None,
    )
    monkeypatch.setattr(Waveform, "get_history_scan_item", lambda self, **kwargs: scan_item)

    def curve_for(device, signal):
        return SimpleNamespace(
            config=SimpleNamespace(
                scan_id="scan-1",
                scan_number=None,
                signal=SimpleNamespace(device=device, signal=signal),
            ),
            name=lambda: f"{device}-{signal}",
        )

    # Flat async data (100 000 samples vs a 100-point motor): visible.
    assert wf._history_curve_compatible(curve_for("waveform", "waveform_waveform")) is True
    # 2-D detector data: visible.
    assert wf._history_curve_compatible(curve_for("eiger", "eiger_data")) is True
    # A monitored signal with the same length as x: visible.
    assert wf._history_curve_compatible(curve_for("bpm4i", "bpm4i")) is True
    # A monitored signal whose length disagrees with x (e.g. an aborted scan) stays
    # visible: x and y pair by scan point, so the points both recorded are drawn.
    stored["bpm4i"]["bpm4i"] = SimpleNamespace(shape=(37,))
    scan_item._msg.num_monitored_readouts = 37
    scan_item._msg.num_points = 37
    assert wf._history_curve_compatible(curve_for("bpm4i", "bpm4i")) is True


def test_history_source_with_numpy_columns_renders(qtbot, mocked_client, monkeypatch):
    """Regression: the file data path delivers numpy-array columns (bulk
    ingest keeps the file arrays intact). The render must accept them; a
    ``if not source.values`` truth-test raised ValueError on multi-element
    arrays and SafeSlot swallowed it, so the curve showed no data."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_axis_mode["name"] = "index"

    # monitored history column, numpy-valued (what bec_lib now emits)
    c = wf.plot(arg1="bpm4i", label="bpm4i-bpm4i")
    wf.scan_id = "dummy"
    src = _monitored_source("bpm4i", values=[5.0, 6.0, 7.0, 8.0], as_numpy=True)
    wf._on_data_update(_make_update([src], reason="history"))
    x_data, y_data = c.get_data()
    np.testing.assert_array_equal(y_data, [5.0, 6.0, 7.0, 8.0])

    # async history waveform, flat numpy value column, no async_update_type
    ca = wf.plot(arg1="async_device", label="async_device-async_device")
    src_a = _async_source(
        "async_device", values=[1.0, 2.0, 3.0, 4.0, 5.0], update_type=None, as_numpy=True
    )
    # history reads carry no async_update_type
    src_a.metadata.pop("async_update_type", None)
    wf._on_data_update(_make_update([src_a], reason="history"))
    x_data, y_data = ca.get_data()
    assert y_data is not None and len(y_data) == 5


def test_async_display_values_accepts_numpy(qtbot, mocked_client):
    """Both display helpers must handle numpy-valued sources (bulk history)."""
    src = _async_source("async_device", values=[1, 2, 3], update_type="add", as_numpy=True)
    assert list(src.latest()) == [1, 2, 3]
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    cached = src.latest()
    assert list(cached) == [1, 2, 3]


def test_decimate_envelope_preserves_extremes():
    """The envelope must contain the global min/max (spikes stay visible)."""
    rng = np.random.default_rng(1)
    y = rng.random(3_000_000)
    y[1_234_567] = 5.0  # single-sample spike
    y[2_222_222] = -5.0
    x_dec, y_dec = _decimate_envelope(y)
    assert len(y_dec) <= 2 * 250_000 + 2
    assert len(x_dec) == len(y_dec)
    assert y_dec.max() == 5.0
    assert y_dec.min() == -5.0
    assert x_dec[0] >= 0 and x_dec[-1] <= len(y) - 1
    # every point of the envelope is a sample of the series, at its own index
    index = x_dec.astype(int)
    np.testing.assert_array_equal(y_dec, y[index])
    assert np.all(np.diff(index) >= 0)
    assert 1_234_567 in index and 2_222_222 in index

    # custom x column: each extreme keeps the x it was measured at
    x = np.linspace(100.0, 200.0, len(y))
    x_dec2, y_dec2 = _decimate_envelope(y, x)
    assert 100.0 <= x_dec2[0] <= x_dec2[-1] <= 200.0
    np.testing.assert_array_equal(x_dec2, x[index])
    np.testing.assert_array_equal(y_dec2, y_dec)


@pytest.mark.parametrize(
    "x_data, expected",
    [
        (None, (3, 8)),  # the sample index
        (np.arange(10.0), (2, 8)),  # ascending, one sample of margin on each side
        (np.arange(10.0)[::-1], (2, 8)),  # descending: samples 9-7 .. 9-3
        (np.array([0, 5, 9, 5, 0, 5, 9, 5, 0, 1.0]), (0, 9)),  # back and forth
        (np.array([0, 1, 9, 9, 8, 9, 0, 1, 0, 1.0]), (0, 0)),  # nothing in range
    ],
)
def test_visible_slice_holds_every_sample_in_range_for_any_x_order(x_data, expected):
    first, last = _visible_slice(x_data, 10, 3.0, 7.0)
    assert (first, last) == expected
    if x_data is not None and last > first:
        inside = np.flatnonzero((x_data >= 3.0) & (x_data <= 7.0))
        assert first <= inside[0] and inside[-1] < last


def test_oversized_async_curve_is_decimated_and_zoomable(qtbot, mocked_client, monkeypatch):
    """An oversized history curve renders a bounded envelope; zooming into a
    small window re-renders the raw samples (no data loss on investigation)."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"

    n = DISPLAY_POINT_LIMIT + 500_000
    raw = np.random.default_rng(2).random(n)
    src = _async_source("async_device", values=raw, update_type=None, as_numpy=True)
    src.metadata.pop("async_update_type", None)
    wf._on_data_update(_make_update([src], reason="history"))

    x_data, y_data = c.getOriginalDataset()  # what is drawn
    assert len(y_data) <= 2 * 250_000 + 2  # bounded display
    assert c._lod_raw is not None  # raw kept for zooming
    # export and fits get the series itself, every sample at its own x
    x_all, y_all = c.get_data()
    np.testing.assert_array_equal(y_all, raw)
    np.testing.assert_array_equal(x_all, np.arange(n))

    # zoom into a 1000-sample window -> raw samples rendered exactly
    wf.plot_item.vb.setXRange(1000, 2000, padding=0)
    wf._apply_lod_windows()
    x_data, y_data = c.getOriginalDataset()
    assert len(y_data) <= 1200
    i0 = int(x_data[0])
    np.testing.assert_array_almost_equal(y_data[:10], raw[i0 : i0 + 10])
    assert len(c.get_data()[1]) == n


def test_cleared_curve_stays_empty_when_the_plot_is_zoomed(qtbot, mocked_client, monkeypatch):
    """
    A curve of more than a million points keeps its samples to redraw the visible part at
    full detail. Clear Data has to drop them too, or the next zoom draws the old samples
    again: after a clear, and at the start of the next scan.
    """
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"
    raw = np.random.default_rng(2).random(DISPLAY_POINT_LIMIT + 500_000)
    src = _async_source("async_device", values=raw, update_type=None, as_numpy=True)
    src.metadata.pop("async_update_type", None)
    wf._on_data_update(_make_update([src]))
    assert c._lod_raw is not None

    wf.clear_data()
    assert c._lod_raw is None and c._lod_window is None
    wf.plot_item.vb.setXRange(1000, 2000, padding=0)
    wf._apply_lod_windows()
    assert c.get_data()[1] is None or len(c.get_data()[1]) == 0


def test_oversized_curve_against_a_descending_x_zooms_to_the_visible_samples(
    qtbot, mocked_client, monkeypatch
):
    """The x of a curve need not ascend: the zoom window still finds the samples in view."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "async_device"
    n = DISPLAY_POINT_LIMIT + 200_000
    y = _async_source("async_device", values=np.arange(n, dtype=float), entry="ysig", as_numpy=True)
    x = _async_source(
        "async_device", values=np.arange(n, dtype=float)[::-1].copy(), entry="xsig", as_numpy=True
    )
    for source in (x, y):
        source.metadata.clear()
    update = _make_update([y, x])
    assert wf._render_async_curve(c, update, y, x.key)
    assert c._lod_raw is not None

    wf.plot_item.vb.setXRange(1000, 2000, padding=0)
    wf._apply_lod_windows()
    x_drawn, y_drawn = c.getOriginalDataset()
    assert 1000 < len(x_drawn) <= 1200
    assert x_drawn.min() <= 1000 and x_drawn.max() >= 2000
    np.testing.assert_array_equal(y_drawn, n - 1 - x_drawn)


def test_live_subscription_carries_the_size_limit_and_offers_a_withheld_file(
    qtbot, mocked_client, monkeypatch
):
    """
    A scan that is followed live has no size until its file is published. The live
    subscription carries the size limit, the DataAPI withholds a file above it, and the
    waveform asks once per scan whether to read it. The live data stays drawn meanwhile.
    """
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    curve = wf.plot(arg1="bpm4i")
    wf.scan_id = "dummy"
    bridge = bridges[-1]
    bridge.scan_id = "dummy"
    assert bridge.size_limit_bytes == int(wf.max_dataset_size_mb * 1024 * 1024)

    asked = []
    monkeypatch.setattr(
        wf, "_confirm_large_dataset", lambda size_mb, **_: asked.append(size_mb) or True
    )
    live = _make_update([_monitored_source("bpm4i", values=(1.0, 2.0, 3.0))])
    withheld = replace(
        live, metadata={**live.metadata, "size_gated": True, "estimated_bytes": 64 * 1024 * 1024}
    )
    wf._on_data_update(withheld)
    wf._on_data_update(withheld)  # the same scan is offered once
    qtbot.waitUntil(lambda: bridge.confirmed, timeout=2000)
    assert asked == [64.0]
    assert len(curve.get_data()[1]) == 3

    # with the dialog switched off for the session the file is not read
    wf.skip_large_dataset_warning = True
    wf._withheld_file_scan = None
    bridge.confirmed = False
    wf._on_data_update(withheld)
    qtbot.wait(50)
    assert not bridge.confirmed and asked == [64.0]

    # a new scan starts while the dialog is open: its answer is not for that scan
    wf.skip_large_dataset_warning = False
    wf._withheld_file_scan = None
    monkeypatch.setattr(
        wf,
        "_confirm_large_dataset",
        lambda size_mb, **_: setattr(bridge, "scan_id", "next") or True,
    )
    wf._on_data_update(withheld)
    qtbot.wait(50)
    assert not bridge.confirmed


def test_plot_opened_after_a_large_scan_asks_for_its_file(qtbot, mocked_client, monkeypatch):
    """
    An idle live subscription binds the last finished scan. If its file is above the
    limit, nothing is delivered: the waveform asks right away instead of staying blank.
    """
    limit = 10 * 1024 * 1024
    bridges = _fake_bridge_factory(monkeypatch, gated_bytes=2 * limit)
    asked = []
    monkeypatch.setattr(
        Waveform, "_confirm_large_dataset", lambda self, size_mb, **_: asked.append(size_mb) or True
    )
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.max_dataset_size_mb = 10
    wf.plot(arg1="bpm4i")
    bridge = bridges[-1]
    assert bridge.size_gated
    qtbot.waitUntil(lambda: bridge.confirmed, timeout=2000)
    assert asked == [20.0]


def test_live_subscription_has_no_size_limit_when_the_check_is_off(
    qtbot, mocked_client, monkeypatch
):
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.skip_large_dataset_check = True
    wf.plot(arg1="bpm4i")
    assert bridges[-1].size_limit_bytes is None


def test_data_load_progress_bar_shows_and_hides(qtbot, mocked_client, monkeypatch):
    """The load progress bar appears with fractions < 1 and hides at 1.0."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf._on_data_load_progress(0.3)
    assert not wf._load_progress_row.isHidden()
    assert wf._load_progress_bar.value() == 30
    wf._on_data_load_progress(1.0)
    assert wf._load_progress_row.isHidden()


def test_zoom_signal_schedules_lod_redecimation(qtbot, mocked_client, monkeypatch):
    """Regression: sigXRangeChanged passes (viewbox, range); the debounce slot
    must accept them — a TypeError here was swallowed by SafeSlot on every
    plot interaction and LOD re-decimation never ran."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    c = wf.plot(arg1="async_device", label="async_device-async_device")
    wf.scan_id = "dummy"
    wf.x_axis_mode["name"] = "index"
    raw = np.zeros(DISPLAY_POINT_LIMIT + 10)
    src = _async_source("async_device", values=raw, update_type=None, as_numpy=True)
    src.metadata.pop("async_update_type", None)
    wf._on_data_update(_make_update([src], reason="history"))

    wf._lod_timer.stop()
    wf.plot_item.vb.setXRange(10, 20, padding=0)  # emits sigXRangeChanged
    assert wf._lod_timer.isActive(), "zoom did not schedule LOD re-decimation"


def test_waveform_warns_when_x_cannot_be_aligned_with_a_curve(qtbot, mocked_client, monkeypatch):
    """A device curve in another correlation group than x is reported, not silently re-indexed."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    labels = {
        "value": {
            SCAN_GROUP: [("samx", "samx")],
            CorrelationGroup.standalone("bpm4i", "bpm4i"): [("bpm4i", "bpm4i")],
        }
    }
    monkeypatch.setattr(
        mocked_client.data_api,
        "correlation_groups",
        lambda sources, scan=None: labels["value"],
        raising=False,
    )
    wf.x_mode = "samx"
    wf.plot(device_y="bpm4i", signal_y="bpm4i")
    wf._setup_data_api_subscription()
    warnings = [label.text for _, label in wf.info_label.items if label.text.startswith("Warning:")]
    assert warnings and "bpm4i.bpm4i" in warnings[0]

    labels["value"] = {SCAN_GROUP: [("samx", "samx"), ("bpm4i", "bpm4i")]}
    wf._setup_data_api_subscription()
    assert not any(label.text.startswith("Warning:") for _, label in wf.info_label.items)


def test_waveform_x_warning_is_rechecked_against_the_bound_scan(qtbot, mocked_client, monkeypatch):
    """x = a baseline motor while idle; the scan promotes it to monitored, so the bound
    subscription's groups clear the idle warning on the first update."""
    bridges = _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    monkeypatch.setattr(
        mocked_client.data_api,
        "correlation_groups",
        lambda sources, scan=None: {
            CorrelationGroup.standalone("samx", "samx"): [("samx", "samx")],
            SCAN_GROUP: [("bpm4i", "bpm4i")],
        },
        raising=False,
    )
    wf.x_mode = "samx"
    wf.plot(device_y="bpm4i", signal_y="bpm4i")
    wf._setup_data_api_subscription()
    assert any(label.text.startswith("Warning:") for _, label in wf.info_label.items)

    bridges[-1].groups = {SCAN_GROUP: [("bpm4i", "bpm4i"), ("samx", "samx")]}
    bridges[-1].unbound_sources = []
    wf._on_data_update(
        _make_update(
            [_monitored_source("bpm4i", [1.0, 2.0]), _monitored_source("samx", [0.0, 1.0])]
        )
    )
    assert not any(label.text.startswith("Warning:") for _, label in wf.info_label.items)


def _status_item(scan_id, number, status):
    item = ScanItem(queue_id="queue-1", scan_number=number, scan_id=scan_id, status=status)
    item.status_message = messages.ScanStatusMessage(
        scan_id=scan_id, scan_number=number, scan_name="line_scan", status=status, info={}
    )
    return item


def _legend_text(wf, curve):
    return wf.plot_item.legend.getLabel(curve).text


def test_live_curve_legend_shows_live_and_the_scan_number(qtbot, mocked_client, monkeypatch):
    """Live curves read 'name LIVE <scan>' (green while the scan runs); the name is unchanged."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    item = _status_item("s809", 809, "open")
    monkeypatch.setattr(
        wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: {"s809": item}.get(scan_id)
    )
    curve = wf.plot(device_y="bpm4i", signal_y="bpm4i")

    wf.on_scan_status({"scan_id": "s809", "status": "open"}, {})
    text = _legend_text(wf, curve)
    assert text.startswith("bpm4i-bpm4i&nbsp;<b><span style='color:")
    assert text.endswith("</b>&nbsp;809")
    assert "LIVE" in text

    item.status = "closed"
    wf.on_scan_status({"scan_id": "s809", "status": "closed"}, {})
    assert _legend_text(wf, curve) == "bpm4i-bpm4i&nbsp;<b>LIVE</b>&nbsp;809"

    # The legend suffix is display only: RPC names and lookups use the curve name.
    assert curve.name() == "bpm4i-bpm4i"
    assert wf.get_curve("bpm4i-bpm4i") is curve
    assert wf.get_curve("bpm4i-bpm4i LIVE 809") is curve


def test_history_curve_legend_has_no_live_suffix(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    history_curve = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    live_curve = wf.plot(device_y="bpm3a", signal_y="bpm3a")

    assert _legend_text(wf, history_curve) == "bpm4i-bpm4i-scan-1"
    assert _legend_text(wf, live_curve).startswith("bpm3a-bpm3a&nbsp;<b>")


def test_idle_live_binding_adopts_the_most_recent_scan(qtbot, mocked_client, monkeypatch):
    """While idle the live subscription shows the most recent scan; the widget follows it
    instead of dropping the data (e.g. after the curve dialog rebuilt the subscription)."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    scans = {
        "s808": _status_item("s808", 808, "closed"),
        "s809": _status_item("s809", 809, "closed"),
    }
    monkeypatch.setattr(wf.queue.scan_storage, "find_scan_by_ID", scans.get)
    curve = wf.plot(device_y="bpm4i", signal_y="bpm4i")
    wf.x_mode = "index"
    wf._data_api_scan = "live"
    wf.scan_id = "s808"

    wf._on_data_update(_make_update([_monitored_source("bpm4i", (1.0, 2.0, 3.0))], "s809"))

    assert wf.scan_id == "s809" and wf.scan_item is scans["s809"]
    _, y_data = curve.get_data()
    np.testing.assert_array_equal(y_data, [1.0, 2.0, 3.0])
    assert _legend_text(wf, curve) == "bpm4i-bpm4i&nbsp;<b>LIVE</b>&nbsp;809"


def test_running_scan_update_is_left_to_the_scan_status_handler(qtbot, mocked_client, monkeypatch):
    """A live update of a newly opened scan must not pre-empt on_scan_status (reset etc.)."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    running = _status_item("s810", 810, "open")
    monkeypatch.setattr(
        wf.queue.scan_storage, "find_scan_by_ID", lambda scan_id: {"s810": running}.get(scan_id)
    )
    wf.plot(device_y="bpm4i", signal_y="bpm4i")
    wf._data_api_scan = "live"
    wf.scan_id = "s809"

    wf._on_data_update(_make_update([_monitored_source("bpm4i", (1.0,))], "s810"))

    assert wf.scan_id == "s809"


def test_history_update_never_redraws_live_curves(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """With no current scan, a history scan's update must not be drawn into the
    live (device) curves; it only feeds the history curves of its own scan."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    live = wf.plot(device_y="bpm4i", signal_y="bpm4i")
    history = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    wf.x_mode = "index"
    wf.scan_id = None

    update = _make_update([_monitored_source("bpm4i", values=(5, 6, 7))], scan_id="hist1")
    wf._on_history_data_update(update)

    _, live_y = live.get_data()
    _, history_y = history.get_data()
    assert live_y is None or len(live_y) == 0
    np.testing.assert_array_equal(history_y, [5, 6, 7])


def test_auto_mode_history_curves_use_their_own_scan_motor(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """In auto mode a history curve is drawn against its own scan's motor, even when
    the live scan moved a different one."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.x_mode = "auto"
    wf._current_x_device = ("samy", "samy")  # the live scan scanned samy
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    assert wf._history_x_keys["hist1"] == ("samx", "samx")
    assert ("samx", "samx") in wf._history_subscriptions["hist1"].sources


def test_history_curves_of_different_lengths_use_their_own_x(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """Two history scans of samx with different numbers of points, plotted against
    x = samx: each curve takes samx from its own scan, so both draw in full."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    long_scan = scan_history_factory(scan_id="hist_long", scan_number=1, num_points=10)
    short_scan = scan_history_factory(scan_id="hist_short", scan_number=2, num_points=6)
    wf.client.history = ScanHistory(wf.client, False)
    for msg in (long_scan, short_scan):
        wf.client.history._scan_data[msg.scan_id] = msg
        wf.client.history._scan_ids.append(msg.scan_id)
    wf.client.queue.scan_storage.current_scan = None
    wf.x_mode = "samx"
    long_curve = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist_long")
    short_curve = wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist_short")
    # bpm4i's catalog row count differs from samx in the short scan: still shown.
    assert long_curve.isVisible() and short_curve.isVisible()
    assert wf._history_x_keys == {"hist_long": ("samx", "samx"), "hist_short": ("samx", "samx")}

    for scan_id, n in (("hist_long", 10), ("hist_short", 6)):
        x = np.linspace(-5, 5, n)
        wf._on_history_data_update(
            _make_update(
                [_monitored_source("bpm4i", values=x * 2), _monitored_source("samx", values=x)],
                scan_id=scan_id,
                reason="history",
            )
        )
    for curve, n in ((long_curve, 10), (short_curve, 6)):
        x_data, y_data = curve.get_data()
        assert len(x_data) == len(y_data) == n
        np.testing.assert_allclose(y_data, np.asarray(x_data) * 2)


def test_history_only_plot_labels_the_x_axis(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.x_mode = "samx"
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    wf._on_history_data_update(
        _make_update(
            [_monitored_source("bpm4i", values=(1, 2)), _monitored_source("samx", values=(0, 1))],
            scan_id="hist1",
            reason="history",
        )
    )
    assert wf.x_axis_mode["label_suffix"] == " (custom: samx-samx)"


def test_history_curve_ranges_the_view_once_its_data_arrives(
    qtbot, mocked_client, scan_history_factory, monkeypatch
):
    """History data is read on a worker thread and arrives after the deferred autorange
    of plot(); the view still ranges to it once, and later updates keep the user's zoom."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    inject_scan_history(wf, scan_history_factory, ("hist1", 1))
    wf.x_mode = "samx"
    wf.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    qtbot.wait(250)  # the autorange scheduled by plot() runs before any data
    x = np.linspace(-5, 5, 10)
    update = _make_update(
        [_monitored_source("bpm4i", values=100 + x), _monitored_source("samx", values=x)],
        scan_id="hist1",
        reason="history",
    )
    wf._on_history_data_update(update)

    def ranged():
        (x_min, x_max), (y_min, y_max) = wf.plot_item.vb.viewRange()
        return x_min <= -5 and x_max >= 5 and y_min <= 95 and y_max >= 105

    qtbot.waitUntil(ranged, timeout=1000)

    wf.plot_item.vb.setRange(xRange=(0, 1), yRange=(0, 1), padding=0)
    wf._on_history_data_update(update)
    qtbot.wait(250)
    (x_min, x_max), _ = wf.plot_item.vb.viewRange()
    assert (x_min, x_max) == pytest.approx((0, 1))


def test_waveform_construction_reports_no_slot_errors(qtbot, mocked_client, monkeypatch):
    """PlotBase applies the theme during construction, which refreshes the live legend
    before Waveform.__init__ ran; that must not fail (SafeSlot would only log it)."""
    errors = []
    monkeypatch.setattr(error_popups.logger, "error", lambda msg, *a, **k: errors.append(msg))
    create_widget(qtbot, Waveform, client=mocked_client)
    assert not [msg for msg in errors if "SafeSlot error" in str(msg)]


def test_alignment_warning_cleared_when_the_last_device_curve_is_removed(
    qtbot, mocked_client, monkeypatch
):
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    monkeypatch.setattr(
        mocked_client.data_api,
        "correlation_groups",
        lambda sources, scan=None: {
            SCAN_GROUP: [("samx", "samx")],
            CorrelationGroup.standalone("bpm4i", "bpm4i"): [("bpm4i", "bpm4i")],
        },
        raising=False,
    )
    wf.x_mode = "samx"
    curve = wf.plot(device_y="bpm4i", signal_y="bpm4i")
    assert any(label.text.startswith("Warning:") for _, label in wf.info_label.items)
    wf.remove_curve(curve.name())
    assert not any(label.text.startswith("Warning:") for _, label in wf.info_label.items)


def test_cleanup_stops_the_view_and_lod_timers(qtbot, mocked_client, monkeypatch):
    """A zoom arms both debounce timers: neither may fire on a widget that was cleaned up."""
    _fake_bridge_factory(monkeypatch)
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf._ensure_lod_hooks()
    wf._ensure_view_hooks()
    wf.plot_item.vb.setXRange(1000, 3000, padding=0)  # the user zooms
    timers = (wf._lod_timer, wf._view_timer)
    assert all(timer.isActive() for timer in timers)
    wf.close()  # closing runs cleanup()
    assert not any(timer.isActive() for timer in timers)


def test_leaving_device_x_mode_forgets_the_x_entry(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    wf.x_mode = "samx"
    assert wf.x_axis_mode["entry"] == "samx"
    for mode in ("auto", "index", "timestamp"):
        wf.x_mode = mode
        assert wf.x_axis_mode["entry"] is None


def test_autorange_after_a_zoom_shows_all_the_data_of_a_clipped_curve(qtbot, mocked_client):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    x = np.arange(10_000, dtype=float)
    curve = wf.plot(x=x, y=np.sin(x / 500.0) * 10, label="long")
    curve.setClipToView(True)  # as history and async curves are drawn
    wf.plot_item.vb.setXRange(1000, 2000, padding=0)
    qtbot.wait(50)

    wf.auto_range()

    (x0, x1), (y0, y1) = wf.plot_item.vb.viewRange()
    assert x0 <= 0 and x1 >= 9999
    assert y0 <= -9.9 and y1 >= 9.9


@pytest.mark.parametrize("whole_series_known", [False, True])
@pytest.mark.parametrize("transform", ["fft", "derivative", "log"])
def test_autorange_shows_a_transformed_clipped_curve_as_it_is_drawn(
    qtbot, mocked_client, transform, whole_series_known
):
    wf = create_widget(qtbot, Waveform, client=mocked_client)
    x = np.linspace(0.0, 20.0, 4001)
    y = 3.0 + np.sin(x) * (1.0 + x / 20.0)
    curve = wf.plot(x=x, y=y, label="long")
    curve.setClipToView(True)  # as history and async curves are drawn
    if whole_series_known:
        # As for a curve drawn reduced: the bounds of its data, not those of what is drawn.
        curve._full_bounds = ((x.min(), x.max()), (y.min(), y.max()))
    # Turned on in the plot's menu, or as the y log scale of the plot.
    if transform == "fft":
        wf.plot_item.ctrl.fftCheck.setChecked(True)
        shown_x = np.fft.rfftfreq(y.size, x[1] - x[0])
        shown_y = np.abs(np.fft.rfft(y) / y.size)
    elif transform == "derivative":
        wf.plot_item.ctrl.derivativeCheck.setChecked(True)
        shown_x, shown_y = x[:-1], np.diff(y) / np.diff(x)
    else:
        wf.y_log = True
        shown_x, shown_y = x, np.log10(y)
    low, high = shown_x.min(), shown_x.max()
    wf.plot_item.vb.setXRange(low + 0.45 * (high - low), low + 0.5 * (high - low), padding=0)
    qtbot.wait(50)

    wf.auto_range()

    assert curve.dataBounds(0) == pytest.approx((low, high))
    assert curve.dataBounds(1) == pytest.approx((shown_y.min(), shown_y.max()))
    (x0, x1), (y0, y1) = wf.plot_item.vb.viewRange()
    assert x0 <= low and x1 >= high
    assert y0 <= shown_y.min() and y1 >= shown_y.max()
