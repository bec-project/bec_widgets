# pylint: skip-file
"""Running without Redis: kept subscriptions, the connection state, reconnect and its display."""

import copy
import threading
from unittest import mock

import pytest
import redis
from bec_lib import messages
from bec_lib.endpoints import MessageEndpoints
from bec_lib.tests.fixtures import fake_redis_server
from qtpy.QtCore import QSettings
from qtpy.QtWidgets import QWidget
from redis.backoff import NoBackoff

from bec_widgets.tests.utils import create_widget
from bec_widgets.utils.bec_connection import ConnectionState, redis_reachable
from bec_widgets.utils.bec_dispatcher import QtManagedRedisConnection, QtRedisConnector
from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.entry_validator import EntryValidator
from bec_widgets.utils.error_popups import ErrorPopupUtility
from bec_widgets.utils.offline_connector import BECNotConnectedError, OfflineConnector
from bec_widgets.widgets.containers.main_window.addons.server_status_item import server_indicator
from bec_widgets.widgets.containers.main_window.addons.status_pill import (
    ToolSeverity,
    indicator_icon,
)
from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import DeviceComboBox
from bec_widgets.widgets.control.scan_control.scan_control import ScanControl
from bec_widgets.widgets.plots.motor_map.motor_map import MotorMap
from bec_widgets.widgets.services.bec_status_box.bec_status_box import BECStatusBox
from bec_widgets.widgets.services.bec_status_box.status_model import ServiceStatusModel

SERVICES = ("device_manager", "queue", "history", "scans")


class Receiver:
    def on_message(self, content, metadata): ...

    def on_released(self, content, metadata): ...


class ShortcutWidget(BECWidget, QWidget):
    pass


def _slot_of(dispatcher, callback):
    return next(slot for slot in dispatcher._registered_slots.values() if slot.cb == callback)


@pytest.fixture
def offline(bec_dispatcher):
    """The dispatcher as after a start without Redis."""
    client = bec_dispatcher.client
    real_connector = client.connector
    services = {name: getattr(client, name) for name in SERVICES}
    bec_dispatcher.online_services = services
    client.started = False
    bec_dispatcher.connection._state = ConnectionState.OFFLINE
    bec_dispatcher.go_offline()
    yield bec_dispatcher
    client.connector = real_connector
    client.started = True
    for name, service in services.items():
        setattr(client, name, service)
    bec_dispatcher._offline_connector = None


@pytest.fixture
def reconnect(offline, monkeypatch):
    """Connects the offline dispatcher, as the Reconnect button does when Redis answers."""
    client = offline.client
    real_connector = client.connector.connector
    services = offline.online_services

    def start():
        client.started = True
        client.connector = real_connector
        for name, service in services.items():
            setattr(client, name, service)

    monkeypatch.setattr(offline, "start_cli_server", mock.MagicMock())
    monkeypatch.setattr(client, "start", start)

    def run():
        offline.start_client()
        offline.connection._on_client_started()

    return run


def test_offline_connector_reads_are_empty_and_writes_fail_at_once(offline):
    connector = offline.client.connector
    assert isinstance(connector, OfflineConnector)
    assert connector.get(MessageEndpoints.available_scans()) is None
    assert connector.get_last(MessageEndpoints.available_beamline_states(), key="data") is None
    assert connector.xread(MessageEndpoints.log(), count=10, id="0") == []
    assert connector.lrange(MessageEndpoints.pre_scan_macros(), 0, -1) == []
    with pytest.raises(BECNotConnectedError, match="Not connected to BEC"):
        connector.send(MessageEndpoints.stop_devices(), None)
    with pytest.raises(redis.exceptions.ConnectionError):
        connector.set_and_publish(MessageEndpoints.scan_status(), None)


def _topics_of(connector, qt_slot):
    return {
        topic
        for topic, subscribers in connector._managed_connection._topics_cb.items()
        if any(cb_ref() is qt_slot for cb_ref, _ in subscribers)
    }


def test_subscriptions_are_kept_while_offline_and_made_on_reconnect(offline, reconnect):
    receiver = Receiver()
    offline_connector = offline.client.connector
    offline.connect_slot(
        receiver.on_message, [MessageEndpoints.scan_status(), MessageEndpoints.alarm()]
    )
    offline.connect_slot(receiver.on_released, MessageEndpoints.scan_status())
    offline.disconnect_slot(receiver.on_released)
    offline.disconnect_slot(receiver.on_message, MessageEndpoints.alarm())
    qt_slot = _slot_of(offline, receiver.on_message)
    assert offline_connector.any_stream_is_registered(MessageEndpoints.scan_status(), qt_slot)
    assert _topics_of(offline_connector.connector, qt_slot) == set()

    reconnect()
    assert offline.client.connector is offline_connector.connector
    assert _topics_of(offline.client.connector, qt_slot) == {
        MessageEndpoints.scan_status().endpoint
    }
    assert offline._offline_connector is None


def test_offline_connector_passes_calls_on_after_the_reconnect(offline, reconnect):
    """A helper that was built offline keeps the offline connector and goes on using it."""
    kept = offline.client.connector
    reconnect()
    msg = messages.VariableMessage(value=1)
    kept.set(MessageEndpoints.global_vars("answer"), msg)
    assert offline.client.connector.get(MessageEndpoints.global_vars("answer")) == msg


def test_offline_connector_unregister_by_callback_and_patterns(offline):
    connector = offline.client.connector
    receiver = Receiver()
    first, second = receiver.on_message, receiver.on_released
    connector.register(topics=[MessageEndpoints.scan_status()], cb=first)
    connector.register(patterns="user/*", cb=first)
    connector.register(topics=MessageEndpoints.scan_status(), cb=second)
    connector.unregister(patterns="user/*", cb=first)
    assert [(reg.raw, reg.cb) for reg in connector._registrations] == [
        (MessageEndpoints.scan_status().endpoint, first),
        (MessageEndpoints.scan_status().endpoint, second),
    ]
    connector.unregister(cb=first)
    assert [reg.cb for reg in connector._registrations] == [second]


def test_failed_reconnect_puts_the_offline_connector_back(offline, qtbot):
    client = offline.client
    offline_connector = client.connector
    dead_connector = QtRedisConnector("localhost:1", redis_cls=fake_redis_server)
    client.started = False

    def start():
        client.connector = dead_connector  # a failed start leaves a new, dead connector

    with mock.patch.object(client, "start", side_effect=start):
        offline.connection.reconnect()
        qtbot.waitUntil(lambda: offline.connection.state == ConnectionState.OFFLINE)
    assert client.connector is offline_connector
    assert offline_connector.connector is dead_connector


def test_reconnect_starts_the_client(offline, reconnect, qtbot):
    with qtbot.waitSignal(offline.connection.reconnected, timeout=5000):
        offline.connection.reconnect()
    assert offline.connection.state == ConnectionState.CONNECTED
    assert offline.connected


def test_failed_reconnect_stays_offline_with_a_reason(offline, qtbot):
    client = offline.client
    client.started = False
    with mock.patch.object(client, "start"):
        with qtbot.waitSignal(offline.connection.state_changed, timeout=5000) as blocker:
            offline.connection.reconnect()
        qtbot.waitUntil(lambda: offline.connection.state == ConnectionState.OFFLINE)
    assert "Still no answer" in offline.connection.error
    client.started = True


@pytest.mark.parametrize(
    "state, reachable, expected",
    [
        (ConnectionState.CONNECTED, False, ConnectionState.LOST),
        (ConnectionState.LOST, True, ConnectionState.CONNECTED),
        (ConnectionState.OFFLINE, True, ConnectionState.AVAILABLE),
        (ConnectionState.AVAILABLE, False, ConnectionState.OFFLINE),
        (ConnectionState.CONNECTED, True, ConnectionState.CONNECTED),
        (ConnectionState.OFFLINE, False, ConnectionState.OFFLINE),
        (ConnectionState.CONNECTING, True, ConnectionState.CONNECTING),
    ],
)
def test_reachability_moves_the_state(bec_dispatcher, state, reachable, expected):
    connection = bec_dispatcher.connection
    connection._set_state(state)
    connection.set_reachable(reachable)
    assert connection.state == expected


def test_redis_reachable(bec_dispatcher):
    # the test client runs on fakeredis, which always answers
    assert redis_reachable(bec_dispatcher.client)
    assert not redis_reachable(mock.MagicMock(connector=None))


def test_start_gives_up_on_a_server_that_does_not_answer(offline):
    client = offline.client

    def start():
        client.started = True  # set by the client before it connects
        raise redis.exceptions.TimeoutError("Timeout connecting to server")

    with (
        mock.patch.object(client, "start", side_effect=start),
        mock.patch.object(client, "shutdown") as shutdown,
    ):
        offline.start_client()
    shutdown.assert_called_once()


def test_shortcuts_are_empty_offline_and_filled_on_reconnect(qtbot, offline, reconnect):
    widget = create_widget(qtbot, ShortcutWidget)
    widget.get_bec_shortcuts()
    widget.entry_validator = EntryValidator(widget.dev)
    assert len(widget.dev) == 0
    assert widget.scan_storage.current_scan is None
    assert len(offline.client.history) == 0

    reconnect()
    assert widget.dev is offline.client.device_manager.devices
    assert "samx" in widget.dev
    assert widget.entry_validator.validate_monitor("samx") == "samx"


def test_device_lists_are_filled_on_reconnect(qtbot, offline, reconnect):
    combobox = create_widget(qtbot, DeviceComboBox)
    assert combobox.count() == 0
    reconnect()
    assert combobox.findText("samx") >= 0


def test_data_subscription_is_opened_on_reconnect(offline, reconnect):
    receiver = Receiver()
    subscription = offline.connect_data_subscription(
        receiver.on_released, sources=[("samx", "samx")], scan=None
    )
    closed = offline.connect_data_subscription(receiver.on_released, devices=["samy"], scan=None)
    assert subscription.groups == {} and subscription.unbound_sources == []
    subscription.set_sources([("samy", "samy")])
    subscription.set_max_buffer_size(10)
    assert subscription.sources == [("samy", "samy")]
    offline.disconnect_data_subscription(closed)

    data_api = mock.MagicMock(closed=False)
    with mock.patch.object(type(offline.client), "data_api", data_api):
        reconnect()
    data_api.subscribe.assert_called_once()
    options = data_api.subscribe.call_args.kwargs
    assert options["sources"] == [("samy", "samy")]
    assert options["max_buffer_size"] == 10


def test_profile_values_survive_a_session_without_bec(qtbot, offline, reconnect, tmp_path):
    """Devices cannot be checked offline: they are saved as loaded and loaded again later."""
    settings = QSettings(str(tmp_path / "profile.ini"), QSettings.IniFormat)
    widget = create_widget(qtbot, MotorMap)
    group = widget.state_manager._get_full_widget_name(widget)
    settings.setValue(f"{group}/device_x", "samx")
    settings.setValue(f"{group}/device_y", "samy")
    settings.setValue(f"{group}/title", "before")

    with mock.patch.object(ErrorPopupUtility(), "error_occurred") as popup:
        widget.state_manager.load_state(settings=settings)
    popup.emit.assert_not_called()
    assert widget.device_y == ""  # there is no such device now
    widget.title = "changed offline"

    saved = QSettings(str(tmp_path / "saved.ini"), QSettings.IniFormat)
    widget.state_manager.save_state(settings=saved)
    assert saved.value(f"{group}/device_x") == "samx"
    assert saved.value(f"{group}/device_y") == "samy"
    assert saved.value(f"{group}/title") == "changed offline"

    reconnect()
    assert (widget.device_x, widget.device_y) == ("samx", "samy")
    assert widget.title == "changed offline"


def test_lost_connection_keeps_new_subscriptions_until_redis_answers(bec_dispatcher):
    receiver = Receiver()
    client, connection = bec_dispatcher.client, bec_dispatcher.connection
    real_connector = client.connector
    bec_dispatcher.connect_slot(receiver.on_released, MessageEndpoints.scan_status())
    earlier = _slot_of(bec_dispatcher, receiver.on_released)

    connection.set_reachable(False)
    assert connection.state == ConnectionState.LOST
    assert isinstance(client.connector, OfflineConnector)
    assert client.device_manager.devices  # the client still runs
    bec_dispatcher.connect_slot(receiver.on_message, MessageEndpoints.scan_status())
    new = _slot_of(bec_dispatcher, receiver.on_message)
    bec_dispatcher.disconnect_slot(receiver.on_released)
    assert _topics_of(real_connector, earlier) == _topics_of(real_connector, new) == set()

    connection.set_reachable(True)
    assert connection.state == ConnectionState.CONNECTED
    assert client.connector is real_connector
    assert _topics_of(real_connector, new) == {MessageEndpoints.scan_status().endpoint}


def test_gui_thread_does_not_wait_for_redis():
    connection = QtManagedRedisConnection("localhost:1", redis_cls=mock.MagicMock())
    connection.set_retry_enabled(True)
    retry = copy.deepcopy(connection._redis_conn.set_retry.call_args.args[0])
    retry._backoff = NoBackoff()
    operation = mock.MagicMock(side_effect=redis.exceptions.ConnectionError)

    def run():
        with pytest.raises(redis.exceptions.ConnectionError):
            retry.call_with_retry(operation, lambda _error: None)

    run()
    assert operation.call_count == 2  # a second try, for a connection that Redis had closed
    operation.reset_mock()
    thread = threading.Thread(target=run)
    thread.start()
    thread.join()
    assert operation.call_count == connection.RETRY_ON_TIMEOUT + 1


@pytest.mark.parametrize(
    "state, headline, severity",
    [
        (ConnectionState.OFFLINE, "Not connected to BEC", ToolSeverity.WARNING),
        (ConnectionState.AVAILABLE, "BEC is reachable again", ToolSeverity.INFO),
        (ConnectionState.CONNECTING, "Connecting to BEC", ToolSeverity.INFO),
        (ConnectionState.LOST, "Connection to BEC lost", ToolSeverity.CRITICAL),
    ],
)
def test_model_and_pill_show_the_connection(state, headline, severity):
    model = ServiceStatusModel()
    model.set_connection(state, "localhost:6379")
    assert model.headline == headline
    assert model.severity == severity
    assert model.rows == []
    assert not model.can_restart
    assert model.can_reconnect == (state in (ConnectionState.OFFLINE, ConnectionState.AVAILABLE))
    indicator = server_indicator(model)
    assert indicator.summary == headline
    if state == ConnectionState.CONNECTING:
        assert indicator.active
    else:
        assert indicator.badge == "offline"
        assert indicator_icon(indicator)[0] in ("cloud_off", "cloud_sync")


def test_status_box_reconnect_button(qtbot, offline):
    box = create_widget(qtbot, BECStatusBox, bec_service_status_mixin=mock.MagicMock())
    header = box.view.header
    assert box.model.connection == ConnectionState.OFFLINE
    assert not header.reconnect_button.isHidden()
    assert header.restart_button.isHidden()
    assert not box.view.offline_label.isHidden()
    assert box.get_server_state() == "NOTCONNECTED"
    with mock.patch.object(offline.connection, "reconnect") as reconnect:
        # the box connected the bound method before the patch; call through the model
        box.model.reconnect_requested.disconnect()
        box.model.reconnect_requested.connect(reconnect)
        header.reconnect_button.click()
        reconnect.assert_called_once()

    offline.connection._set_state(ConnectionState.CONNECTED)
    assert header.reconnect_button.isHidden()
    assert not header.restart_button.isHidden()
    assert box.view.offline_label.isHidden()


def test_lost_connection_says_it_comes_back_by_itself(qtbot, bec_dispatcher):
    box = create_widget(qtbot, BECStatusBox, bec_service_status_mixin=mock.MagicMock())
    bec_dispatcher.connection._set_state(ConnectionState.LOST)
    assert box.view.header.reconnect_button.isHidden()
    assert "by itself" in box.view.offline_label.text()


def test_scan_control_starts_offline_with_no_scans(qtbot, offline):
    widget = create_widget(qtbot, ScanControl)
    assert widget.available_scans == {}
    assert widget.comboBox_scan_selection.count() == 0
