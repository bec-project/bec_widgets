# pylint: skip-file
import pytest
from bec_lib import messages
from bec_lib.endpoints import MessageEndpoints
from qtpy.QtCore import QSettings

from bec_widgets.tests.utils import create_widget
from bec_widgets.widgets.containers.main_window.addons.beamline_states_status_item import (
    BeamlineStatesStatusItem,
    states_indicator,
)
from bec_widgets.widgets.containers.main_window.addons.status_pill import ToolSeverity

WATCHED = {"shutter": ["valid"]}


@pytest.mark.parametrize(
    "states, armed, severity, summary, badge",
    [
        ({}, True, ToolSeverity.INFO, "No beamline states", None),
        ({"shutter": "unknown"}, False, ToolSeverity.INFO, "0 of 1 states valid", None),
        ({"shutter": "valid", "x": "valid"}, False, ToolSeverity.OK, "2 of 2 states valid", None),
        ({"shutter": "valid"}, True, ToolSeverity.OK, "Scan interlock armed, scans can run", None),
        ({"shutter": "invalid"}, False, ToolSeverity.CRITICAL, "Invalid: shutter", "1 invalid"),
        (
            {"shutter": "warning", "x": "valid"},
            True,
            ToolSeverity.CRITICAL,
            "Scans blocked by shutter",
            "1 warning",
        ),
        (
            {"shutter": "valid", "x": "warning", "y": "warning"},
            False,
            ToolSeverity.WARNING,
            "Warning: x, y",
            "2 warnings",
        ),
    ],
)
def test_states_indicator(states, armed, severity, summary, badge):
    indicator = states_indicator(states, WATCHED, armed)
    assert (indicator.severity, indicator.summary, indicator.badge) == (severity, summary, badge)


@pytest.fixture
def item(qtbot, mocked_client, tmp_path):
    return create_widget(
        qtbot,
        BeamlineStatesStatusItem,
        client=mocked_client,
        settings=lambda: QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat),
    )


def _available(*names):
    states = [
        messages.BeamlineStateConfig(name=name, state_type="ShutterState", parameters={})
        for name in names
    ]
    return messages.AvailableBeamlineStatesMessage(states=states)


def _topics(item):
    return {
        topic
        for slot in item.bec_dispatcher._registered_slots
        if slot.cb == item.on_state
        for topic in slot.topics
    }


def test_pill_follows_the_states(item):
    item.on_available_states(_available("shutter", "samx").content, {})
    item.on_state({"name": "shutter", "status": "valid"}, {})
    item.on_state({"name": "samx", "status": "invalid"}, {})
    item.on_state({"name": "unknown_one", "status": "invalid"}, {})
    assert item.indicator.badge == "1 invalid"
    assert item.pill_icon()[0] == "gpp_bad"


def test_subscriptions_follow_the_available_states(item):
    item.on_available_states(_available("shutter", "samx").content, {})
    item.on_available_states(_available("samx").content, {})
    assert _topics(item) == {MessageEndpoints.beamline_state("samx").endpoint}


def test_older_read_does_not_replace_a_newer_one(item):
    item._read_number = 5
    item._on_read(4, {"names": ["old"], "statuses": {}, "watched": None})
    assert item._names == []
    item._on_read(5, {"names": ["new"], "statuses": {"new": "valid"}, "watched": WATCHED})
    assert item.indicator.summary == "1 of 1 states valid"


def test_interlock_blocks_scans(item):
    item._read_number = 1
    item._on_read(1, {"names": ["shutter"], "statuses": {"shutter": "invalid"}, "watched": WATCHED})
    item._on_interlock_enabled(True)
    assert item.indicator.summary == "Scans blocked by shutter"
    item._on_interlock_enabled(False)
    assert item.indicator.summary == "Invalid: shutter"
