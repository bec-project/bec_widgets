import pytest
from qtpy.QtWidgets import QPushButton

from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.utils.collapsible_group_box import CollapsibleGroupBox
from bec_widgets.utils.settings_dialog import SettingsDialog
from bec_widgets.widgets.progress.ring_progress_bar.ring_progress_bar import RingProgressBar
from bec_widgets.widgets.progress.ring_progress_bar.ring_progress_settings_cards import (
    RingCardWidget,
    RingSettings,
)


@pytest.fixture
def ring_progress_bar_widget(qtbot, mocked_client):
    widget = RingProgressBar(client=mocked_client)
    qtbot.addWidget(widget)
    qtbot.waitExposed(widget)
    yield widget


@pytest.fixture
def rpb_settings_dialog(qtbot, ring_progress_bar_widget):
    settings = RingSettings(
        parent=ring_progress_bar_widget, target_widget=ring_progress_bar_widget, popup=True
    )
    dialog = SettingsDialog(
        ring_progress_bar_widget,
        settings_widget=settings,
        window_title="Ring Progress Bar Settings",
        modal=False,
    )
    qtbot.addWidget(dialog)
    qtbot.waitExposed(dialog)
    yield dialog


@pytest.fixture
def rpb_settings_dialog_with_rings(qtbot, ring_progress_bar_widget):
    ring_progress_bar_widget.add_ring()
    ring_progress_bar_widget.add_ring()
    settings = RingSettings(
        parent=ring_progress_bar_widget, target_widget=ring_progress_bar_widget, popup=True
    )
    dialog = SettingsDialog(
        ring_progress_bar_widget,
        settings_widget=settings,
        window_title="Ring Progress Bar Settings",
        modal=False,
    )
    qtbot.addWidget(dialog)
    qtbot.waitExposed(dialog)
    yield dialog


def test_ring_progress_settings_dialog_opens(rpb_settings_dialog):
    """Test that the Ring Progress Bar settings dialog opens correctly."""
    dialog = rpb_settings_dialog
    dialog.show()
    assert dialog.isVisible()
    assert dialog.windowTitle() == "Ring Progress Bar Settings"
    dialog.accept()


def test_ring_progress_settings_dialog_with_rings(rpb_settings_dialog_with_rings):
    """Test that the Ring Progress Bar settings dialog opens correctly with rings."""
    dialog = rpb_settings_dialog_with_rings
    dialog.show()
    assert dialog.isVisible()
    assert dialog.windowTitle() == "Ring Progress Bar Settings"
    dialog.accept()  # Close the dialog


def _cards(dialog) -> list[RingCardWidget]:
    return [card for card in dialog.findChildren(RingCardWidget) if not card.isHidden()]


def test_ring_cards_are_foldable_group_boxes_with_mode_and_delete_in_the_title(
    rpb_settings_dialog_with_rings,
):
    cards = _cards(rpb_settings_dialog_with_rings)
    assert [card.title() for card in cards] == ["Ring 1", "Ring 2"]
    for card in cards:
        assert isinstance(card, CollapsibleGroupBox)
        assert card.collapsed
        assert card.mode_combo.isVisibleTo(card)
        assert card.header_layout.indexOf(card.mode_combo) >= 0
        # No push button in the card's title row that could become the dialog's default button
        header_buttons = [
            card.header_layout.itemAt(i).widget() for i in range(card.header_layout.count())
        ]
        assert not any(isinstance(widget, QPushButton) for widget in header_buttons)


def test_added_ring_opens_and_deleting_a_ring_renumbers_the_rest(
    qtbot, rpb_settings_dialog_with_rings
):
    settings = rpb_settings_dialog_with_rings.widget
    settings.add_ring()
    cards = _cards(rpb_settings_dialog_with_rings)
    assert not cards[-1].collapsed

    cards[0]._delete_self()
    qtbot.waitUntil(lambda: len(_cards(rpb_settings_dialog_with_rings)) == 2, timeout=2000)
    assert [card.title() for card in _cards(rpb_settings_dialog_with_rings)] == ["Ring 1", "Ring 2"]
