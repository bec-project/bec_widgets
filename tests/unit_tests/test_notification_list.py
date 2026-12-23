# pylint: skip-file
import pytest
from qtpy.QtCore import QSettings, Qt
from qtpy.QtTest import QTest
from qtpy.QtWidgets import QWidget

from bec_widgets.tests.utils import create_widget
from bec_widgets.widgets.containers.main_window.addons.notification_center.notification_banner import (
    NotificationCentre,
    SeverityKind,
)
from bec_widgets.widgets.containers.main_window.addons.notification_center.notification_list import (
    NotificationList,
)
from bec_widgets.widgets.containers.main_window.addons.notification_status_item import (
    NotificationStatusItem,
)
from bec_widgets.widgets.containers.main_window.addons.status_pill import ToolSeverity


@pytest.fixture
def centre(qtbot, mocked_client):
    parent = QWidget()
    qtbot.addWidget(parent)
    parent.resize(600, 400)
    parent.show()
    yield NotificationCentre(parent=parent, fixed_width=300, margin=8)


@pytest.fixture
def notifications(qtbot, centre, mocked_client):
    widget = create_widget(qtbot, NotificationList, centre=centre, client=mocked_client)
    widget.resize(420, 500)
    return widget


@pytest.fixture
def item(qtbot, centre, mocked_client, tmp_path):
    return create_widget(
        qtbot,
        NotificationStatusItem,
        centre=centre,
        client=mocked_client,
        settings=lambda: QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat),
    )


def _add(centre, title, kind, traceback=None):
    return centre.add_notification(
        title=title, body=f"Body of {title}", kind=kind, traceback=traceback, lifetime_ms=0
    )


def _shown(notifications):
    return [row.toast.title for row in notifications.rows if not row.isHidden()]


def test_list_shows_the_newest_first(notifications, centre):
    assert not notifications.empty.isHidden()
    _add(centre, "First", SeverityKind.INFO)
    _add(centre, "Second", SeverityKind.MAJOR)
    assert _shown(notifications) == ["Second", "First"]
    assert notifications.empty.isHidden()


def test_filters_have_counts_and_fall_back_to_all(notifications, centre):
    _add(centre, "Note", SeverityKind.INFO)
    error = _add(centre, "Error", SeverityKind.MAJOR)
    _add(centre, "Minor", SeverityKind.MINOR)
    buttons = notifications.filter_buttons
    assert buttons["Errors"].text() == "Errors 2"
    assert buttons["Warnings"].isHidden()
    QTest.mouseClick(buttons["Info"], Qt.MouseButton.LeftButton)
    assert _shown(notifications) == ["Note"]
    notifications.rows[-1].toast.close()
    assert set(_shown(notifications)) == {"Error", "Minor"}  # nothing left for the Info filter
    assert error in centre.toasts


def test_details_are_shown_on_request(notifications, centre):
    _add(centre, "Plain", SeverityKind.INFO)
    _add(centre, "Error", SeverityKind.MAJOR, traceback="Traceback: boom")
    error, plain = notifications.rows
    assert plain.details_button.isHidden()
    QTest.mouseClick(error.details_button, Qt.MouseButton.LeftButton)
    assert error.details.toPlainText() == "Traceback: boom"
    QTest.mouseClick(error.details_button, Qt.MouseButton.LeftButton)
    assert error.details.isHidden()


def test_removing_a_row_and_clear_all(notifications, centre):
    _add(centre, "First", SeverityKind.INFO)
    _add(centre, "Second", SeverityKind.INFO)
    QTest.mouseClick(notifications.rows[0].close_button, Qt.MouseButton.LeftButton)
    assert [toast.title for toast in centre.toasts] == ["First"]
    centre.clear_all()
    assert _shown(notifications) == []


def test_pill_counts_what_was_not_seen(item, centre):
    assert item.pill_text() == ""
    _add(centre, "Note", SeverityKind.INFO)
    assert (item.pill_text(), item.indicator.severity) == ("1 unread", ToolSeverity.INFO)
    _add(centre, "Error", SeverityKind.MAJOR)
    assert (item.pill_text(), item.indicator.severity) == ("2 unread", ToolSeverity.CRITICAL)
    item.set_watching(True)
    _add(centre, "Seen at once", SeverityKind.WARNING)
    item.set_watching(False)
    assert item.pill_text() == ""
    assert item.indicator.summary == "3 notifications, all read"
    _add(centre, "Later", SeverityKind.WARNING)
    assert item.pill_text() == "1 unread"
