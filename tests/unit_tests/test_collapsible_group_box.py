import pytest
from qtpy.QtCore import QPoint, Qt
from qtpy.QtWidgets import QComboBox, QLineEdit, QToolButton, QVBoxLayout, QWidget

from bec_widgets.tests.client_mocks import mocked_client  # noqa: F401
from bec_widgets.utils.collapsible_group_box import QWIDGETSIZE_MAX, CollapsibleGroupBox
from bec_widgets.utils.forms_from_types.entry_list_editor import ExtraFieldsSection
from bec_widgets.widgets.control.scan_control.scan_control import ScanControl

from .test_scan_control import scan_control  # noqa: F401


def _scan_group_boxes(scan_control: ScanControl) -> list[CollapsibleGroupBox]:
    return [box for box in [scan_control.arg_box, *scan_control.kwarg_boxes] if box is not None]


@pytest.fixture(autouse=True)
def _clean_session_state():
    CollapsibleGroupBox._session_state.clear()
    yield
    CollapsibleGroupBox._session_state.clear()


@pytest.fixture
def box(qtbot):
    widget = CollapsibleGroupBox("Section")
    layout = QVBoxLayout(widget.body)
    widget.line_edit = QLineEdit(widget.body)
    layout.addWidget(widget.line_edit)
    qtbot.addWidget(widget)
    widget.resize(300, 200)
    widget.show()
    qtbot.waitExposed(widget)
    return widget


def test_collapse_hides_the_content_and_keeps_the_title_row(box, qtbot):
    expanded = box.height()
    with qtbot.waitSignal(box.collapsed_changed) as blocker:
        box.set_collapsed(True, animate=False)

    assert blocker.args == [True]
    assert box.collapsed
    assert not box.body.isVisible()
    assert not box.line_edit.isVisible()
    assert box.maximumHeight() == box.collapsed_height()
    assert 0 < box.collapsed_height() < expanded


def test_expand_shows_the_content_and_frees_the_height(box):
    box.set_collapsed(True, animate=False)
    box.set_collapsed(False, animate=False)

    assert not box.collapsed
    assert box.line_edit.isVisible()
    assert box.maximumHeight() == QWIDGETSIZE_MAX


def test_animated_collapse_ends_folded(box, qtbot):
    box.set_collapsed(True)
    qtbot.waitUntil(lambda: not box.body.isVisible(), timeout=2000)
    assert box.maximumHeight() == box.collapsed_height()

    box.set_collapsed(False)
    qtbot.waitUntil(lambda: box.maximumHeight() == QWIDGETSIZE_MAX, timeout=2000)
    assert box.line_edit.isVisible()


def test_title_row_click_and_chevron_toggle(box, qtbot):
    qtbot.mouseClick(box, Qt.MouseButton.LeftButton, pos=QPoint(40, box.collapsed_height() // 2))
    assert box.collapsed

    box.toggle_button.click()
    assert not box.collapsed
    assert box.toggle_button.accessibleName() == "Collapse Section"


def test_click_below_the_title_row_does_not_toggle(box, qtbot):
    qtbot.mouseClick(box, Qt.MouseButton.LeftButton, pos=QPoint(40, box.height() - 5))
    assert not box.collapsed


def test_collapsing_moves_focus_out_of_the_content(box, qtbot):
    box.activateWindow()
    box.line_edit.setFocus()
    qtbot.waitUntil(box.line_edit.hasFocus, timeout=1000)
    box.set_collapsed(True, animate=False)
    assert not box.line_edit.hasFocus()


def test_state_key_restores_the_state_of_a_rebuilt_box(qtbot):
    first = CollapsibleGroupBox("Section", state_key="test/section")
    qtbot.addWidget(first)
    first.set_collapsed(True, animate=False)

    second = CollapsibleGroupBox("Section", state_key="test/section")
    qtbot.addWidget(second)
    assert second.collapsed

    other = CollapsibleGroupBox("Other", state_key="test/other")
    qtbot.addWidget(other)
    assert not other.collapsed


def test_extra_fields_section_opens_for_entries_and_errors(qtbot):
    section = ExtraFieldsSection(title="Additional metadata", empty_text="hint", collapsed=True)
    qtbot.addWidget(section)
    assert section.collapsed
    assert section.isFlat()

    section.editor.set_value({"": "value without a key"})
    section.show_row_errors(set())
    assert not section.collapsed


def test_scan_control_group_boxes_fold_and_stay_folded_on_rebuild(scan_control: ScanControl):
    boxes = _scan_group_boxes(scan_control)
    assert boxes and all(isinstance(box, CollapsibleGroupBox) for box in boxes)
    assert isinstance(scan_control._metadata_group, CollapsibleGroupBox)
    assert scan_control._metadata_form.form.extra_fields_section.collapsed

    title = boxes[-1].title()
    boxes[-1].set_collapsed(True, animate=False)
    current = scan_control.comboBox_scan_selection.currentText()
    other = next(
        scan_control.comboBox_scan_selection.itemText(i)
        for i in range(scan_control.comboBox_scan_selection.count())
        if scan_control.comboBox_scan_selection.itemText(i) != current
    )
    scan_control.comboBox_scan_selection.setCurrentText(other)
    scan_control.comboBox_scan_selection.setCurrentText(current)

    rebuilt = [box for box in _scan_group_boxes(scan_control) if box.title() == title]
    assert rebuilt and rebuilt[0] is not boxes[-1]
    assert rebuilt[0].collapsed
    assert all(not box.collapsed for box in _scan_group_boxes(scan_control) if box.title() != title)


def test_header_widgets_sit_in_the_title_row_and_stay_when_folded(box, qtbot):
    combo = QComboBox()
    box.add_header_widget(combo)
    box.set_collapsed(True, animate=False)

    assert combo.isVisible()
    header_rect = combo.geometry().translated(combo.parentWidget().pos())
    assert header_rect.bottom() < box.collapsed_height()
    assert header_rect.right() < box.toggle_button.x()


def test_header_widget_click_does_not_fold_the_box(box, qtbot):
    button = QToolButton()
    box.add_header_widget(button)
    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    assert not box.collapsed


def test_content_stays_below_a_header_taller_than_the_title(box, qtbot):
    tall = QWidget()
    tall.setFixedHeight(60)
    box.add_header_widget(tall)
    header = tall.parentWidget()
    qtbot.waitUntil(lambda: box.body.geometry().top() > header.geometry().bottom(), timeout=1000)
