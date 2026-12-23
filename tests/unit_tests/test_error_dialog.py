import json

import pytest
import shiboken6
from qtpy.QtCore import QUrl
from qtpy.QtWidgets import QApplication, QDialog, QMainWindow

from bec_widgets.utils.error_dialog import MAX_ERRORS, ErrorDialog
from bec_widgets.utils.error_popups import ErrorPopupUtility, SafeSlot


@pytest.fixture
def suppress_message_box():
    """Replace the fixture that keeps the dialog closed in all other tests."""
    yield
    dialog = ErrorDialog._open_dialog
    if dialog is not None and shiboken6.isValid(dialog):
        dialog.close()
    ErrorDialog._open_dialog = None


def traceback_of(error: Exception) -> str:
    try:
        raise error
    except Exception as exc:
        return ErrorPopupUtility().get_error_message(type(exc), exc, exc.__traceback__)


@pytest.fixture
def dialog(qtbot):
    def show(*errors: str) -> ErrorDialog:
        for error in errors:
            shown = ErrorDialog.show_error("Error", error)
        return shown

    return show


def test_popup_slot_opens_dialog_without_blocking(qtbot):
    """The slot returns while the dialog is open."""

    @SafeSlot(popup_error=True)
    def failing_slot():
        raise ValueError("Target 12 is outside the limits.")

    failing_slot()

    shown = ErrorDialog._open_dialog
    assert shown.isVisible()
    assert not shown.isModal()
    assert shown._headline.text() == "Target 12 is outside the limits."
    assert shown._summary.text().startswith("ValueError in failing_slot")
    details = shown._details.toPlainText()
    assert "test_error_dialog.py" in details
    assert "error_popups.py" not in details


def test_library_calls_and_source_unfold_on_click(dialog):
    @SafeSlot(popup_error=True)
    def failing_slot():
        json.loads("{")

    failing_slot()
    shown = ErrorDialog._open_dialog
    assert "3 library calls" in shown._details.toPlainText()
    assert "decoder.py" not in shown._details.toPlainText()

    shown._details.anchorClicked.emit(QUrl("0/library-3"))
    assert "decoder.py" in shown._details.toPlainText()
    shown._details.anchorClicked.emit(QUrl("0/library-3"))
    assert "decoder.py" not in shown._details.toPlainText()

    shown._details.anchorClicked.emit(QUrl("0/0"))
    assert "def failing_slot():" not in shown._details.toPlainText()


def test_errors_share_one_dialog_and_repeats_are_counted(dialog):
    first, second = traceback_of(ValueError("First one")), traceback_of(ValueError("Second one"))
    shown = dialog(first)
    assert shown._list.isHidden()

    assert dialog(second, first, first) is shown
    assert not shown._list.isHidden()
    texts = [shown._list.item(row).text() for row in range(shown._list.count())]
    assert texts == ["Second one", "3× First one"]


@pytest.mark.parametrize("reading, headline", [(True, "First one"), (False, "Second one")])
def test_new_error_does_not_replace_the_one_being_read(dialog, monkeypatch, reading, headline):
    shown = dialog(traceback_of(ValueError("First one")))
    monkeypatch.setattr(shown, "isActiveWindow", lambda: reading)
    dialog(traceback_of(ValueError("Second one")))
    assert shown._headline.text() == headline


def test_repeat_keeps_unfolded_calls_and_window(dialog, monkeypatch):
    """An error of a timer must not take the focus or reset the view again and again."""
    error = traceback_of(ValueError("Some error"))
    shown = dialog(error)
    monkeypatch.setattr(shown, "present", lambda: pytest.fail("window raised"))
    monkeypatch.setattr(shown, "_render_details", lambda: pytest.fail("view reset"))
    dialog(error)
    assert "2 times" in shown._summary.text()


def test_number_of_errors_is_limited(dialog):
    shown = dialog(*(f"Error number {number}" for number in range(MAX_ERRORS + 5)))
    assert shown._list.count() == len(shown._entries) == MAX_ERRORS
    assert shown._entries[0].headline == f"Error number {MAX_ERRORS + 4}"


def test_copy_report(dialog):
    error = traceback_of(ValueError("Some error"))
    shown = dialog(error)
    shown._copy_button.click()
    report = QApplication.clipboard().text()
    assert report.startswith("Some error\n")
    assert "bec_widgets " in report
    assert error.strip() in report
    assert shown._copy_button.text() == "Copied"
    shown._reset_copy_button()
    assert shown._copy_button.text() == "Copy report"


def test_text_without_traceback(dialog):
    shown = dialog("Only a sentence")
    assert shown._headline.text() == "Only a sentence"
    assert shown._details.isHidden()


def test_message_is_escaped(dialog):
    shown = dialog(traceback_of(ValueError("Two lines\nwith <b>markup</b>")))
    assert "with <b>markup</b>" in shown._details.toPlainText()


def test_dialog_opens_in_front_of_modal_dialog(qtbot, dialog):
    """A modal dialog blocks the input of all other windows, the error must not be one of them."""
    window = QMainWindow()
    qtbot.addWidget(window)
    window.show()
    modal = QDialog(window)
    modal.setModal(True)
    modal.show()

    shown = ErrorDialog.show_error("Error", "Some error", parent=modal)
    assert QApplication.activeModalWidget() is shown
    assert shown.parentWidget() is window

    modal.close()
    assert shown.isVisible()


def test_dialog_opens_at_last_size(dialog, monkeypatch):
    monkeypatch.setattr(ErrorDialog, "_size", ErrorDialog._size)
    error = traceback_of(ValueError("Some error"))
    shown = dialog(error)
    shown.resize(700, 400)
    shown.close()

    reopened = dialog(error)
    assert reopened is not shown
    assert (reopened.width(), reopened.height()) == (700, 400)
