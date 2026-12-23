# pylint: disable=missing-function-docstring, missing-module-docstring, redefined-outer-name
# pylint: disable=protected-access
from unittest import mock

import pytest
from qtpy.QtWidgets import QPushButton

from bec_widgets.tests.utils import create_widget
from bec_widgets.utils.colors import apply_theme
from bec_widgets.widgets.containers.dock_area import profile_loader
from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea
from bec_widgets.widgets.containers.dock_area.profile_loader import DockPlaceholder
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    open_runtime_settings,
    read_manifest,
)

BENCH = {"plot": "Waveform", "ring_a": "RingProgressBar", "ring_b": "RingProgressBar"}


@pytest.fixture(autouse=True)
def isolate_profile_storage(tmp_path, monkeypatch):
    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(tmp_path))


@pytest.fixture
def dock_area(qtbot, mocked_client):
    """A dock area showing the profile "other", with a second profile "bench" to switch to."""
    area = create_widget(qtbot, BECDockArea, client=mocked_client, startup_profile=None)
    area.resize(1000, 700)
    area.new("Waveform", object_name="plot").title = "Saved title"
    area.new("RingProgressBar", object_name="ring_a", where="bottom")
    area.new("RingProgressBar", object_name="ring_b", relative_to="ring_a", where="right")
    area.save_profile("bench")
    area.delete_all()
    area.new("RingProgressBar", object_name="other_ring")
    area.save_profile("other")
    yield area


@pytest.fixture
def paused_loading(monkeypatch):
    """Keep progressive loads at the first step, with all docks still waiting."""
    monkeypatch.setattr(profile_loader, "STEP_INTERVAL_MS", 60_000)


def _placeholders(area: BECDockArea) -> dict[str, DockPlaceholder]:
    return {
        name: dock.widget()
        for name, dock in area.dock_map().items()
        if isinstance(dock.widget(), DockPlaceholder)
    }


def _classes(area: BECDockArea) -> dict[str, str]:
    return {name: type(widget).__name__ for name, widget in area.widget_map().items()}


def _saved_classes(area: BECDockArea, profile: str) -> dict[str, str]:
    settings = open_runtime_settings(profile, namespace=area.profile_namespace)
    return {item["object_name"]: item["widget_class"] for item in read_manifest(settings)}


def test_load_profile_returns_with_every_widget(dock_area, qtbot):
    with qtbot.waitSignal(dock_area.profile_load_finished, timeout=1000) as finished:
        dock_area.load_profile("bench")

    assert finished.args == ["bench"]
    assert _classes(dock_area) == BENCH
    assert dock_area.widget_map()["plot"].title == "Saved title"
    assert not dock_area.profile_load_in_progress


def test_progressive_load_shows_the_layout_first(dock_area, qtbot):
    with qtbot.waitSignal(dock_area.profile_load_finished, timeout=10_000):
        dock_area.load_profile_progressive("bench")

        assert dock_area.profile_load_in_progress
        assert dock_area._current_profile_name == "bench"
        waiting = _placeholders(dock_area)
        assert {name: p.profile_widget_class for name, p in waiting.items()} == BENCH

    assert not dock_area.profile_load_in_progress
    assert _classes(dock_area) == BENCH
    assert dock_area.widget_map()["plot"].title == "Saved title"


def test_docks_in_view_are_filled_before_hidden_tabs(dock_area, paused_loading):
    dock_area.load_profile("bench")
    dock_area.new("RingProgressBar", object_name="on_top", tab_with="plot")
    dock_area.save_profile("bench")
    dock_area.load_profile("other")

    dock_area.load_profile_progressive("bench")

    assert dock_area._profile_load_job._queue[-1] == "plot"


@pytest.mark.usefixtures("paused_loading")
def test_toolbar_list_loads_progressively(dock_area):
    combo = dock_area.toolbar.components.get_action("workspace_combo").widget
    combo.setCurrentText("bench")
    assert set(_placeholders(dock_area)) == set(BENCH)


@pytest.mark.usefixtures("paused_loading")
def test_saving_during_a_load_keeps_the_missing_widgets(dock_area):
    dock_area.load_profile_progressive("bench")
    dock_area.save_profile("copy")
    dock_area.load_profile("copy")

    assert _classes(dock_area) == BENCH
    assert dock_area.widget_map()["plot"].title == "Saved title"


@pytest.mark.usefixtures("paused_loading")
def test_switching_during_a_load_stops_it(dock_area):
    dock_area.load_profile_progressive("bench")
    dock_area.load_profile("other")

    assert _classes(dock_area) == {"other_ring": "RingProgressBar"}
    assert _saved_classes(dock_area, "bench") == BENCH


@pytest.mark.usefixtures("paused_loading")
def test_adding_a_widget_during_a_load_leaves_the_waiting_names_alone(dock_area):
    dock_area.load_profile("other")
    dock_area.new("RingProgressBar")
    dock_area.save_profile("default_name")
    dock_area.load_profile("bench")
    dock_area.load_profile_progressive("default_name")

    added = dock_area.new("RingProgressBar")
    dock_area._profile_load_job.run_to_completion()

    assert added.objectName() == "RingProgressBar_0"
    assert set(dock_area.widget_map()) == {"other_ring", "RingProgressBar", "RingProgressBar_0"}


@pytest.mark.usefixtures("paused_loading")
def test_dock_settings_open_once_the_widget_is_there(dock_area):
    dock_area.load_profile_progressive("bench")
    action = dock_area.dock_map()["plot"].setting_action
    dialog = "bec_widgets.widgets.containers.dock_area.basic_dock_area.DockSettingsDialog"
    with mock.patch(dialog) as opened:
        action.trigger()
        opened.assert_not_called()
        dock_area._profile_load_job.run_to_completion()
        action.trigger()
    opened.assert_called_once_with(dock_area, dock_area.widget_map()["plot"])


@pytest.mark.usefixtures("paused_loading")
def test_closing_a_waiting_dock_drops_its_widget(dock_area):
    dock_area.load_profile_progressive("bench")
    dock_area.dock_map()["ring_a"].requestCloseDockWidget()
    dock_area._profile_load_job.run_to_completion()
    assert set(dock_area.widget_map()) == {"plot", "ring_b"}


def test_a_broken_widget_does_not_stop_the_others(dock_area, monkeypatch):
    create = profile_loader.widget_handler.create_widget
    broken = mock.Mock(side_effect=RuntimeError("device missing"))
    monkeypatch.setattr(
        profile_loader.widget_handler,
        "create_widget",
        lambda widget_type, **kwargs: (broken if widget_type == "Waveform" else create)(
            widget_type=widget_type, **kwargs
        ),
    )
    dock_area.load_profile("bench")

    assert set(dock_area.widget_map()) == {"ring_a", "ring_b"}
    placeholder = _placeholders(dock_area)["plot"]
    assert placeholder.state == "failed"
    assert "device missing" in placeholder._status.text()

    monkeypatch.undo()
    placeholder.findChild(QPushButton).click()
    assert dock_area.widget_map()["plot"].title == "Saved title"


def test_settings_that_cannot_be_restored_do_not_stop_the_others(dock_area, monkeypatch, qtbot):
    def refuse(widget, _settings):
        raise ValueError(f"{widget.objectName()} does not take its settings")

    monkeypatch.setattr(dock_area.state_manager, "load_widget_state", refuse)

    with qtbot.waitSignal(dock_area.profile_load_finished, timeout=10_000):
        dock_area.load_profile_progressive("bench")

    assert _classes(dock_area) == BENCH


def test_docks_work_as_usual_after_the_load(dock_area):
    dock_area.load_profile("bench")
    plot = dock_area.widget_map()["plot"]
    dock = dock_area.dock_map()["plot"]
    assert dock.minimumSize().width() >= plot.minimumSizeHint().width()

    dock.requestCloseDockWidget()

    assert plot._destroyed
    assert "plot" not in dock_area.dock_map()


def test_progressive_startup(qtbot, dock_area, mocked_client):
    area = create_widget(
        qtbot,
        BECDockArea,
        client=mocked_client,
        profile_namespace=dock_area.profile_namespace,
        startup_profile="bench",
        progressive_startup=True,
    )
    assert set(_placeholders(area)) == set(BENCH)
    qtbot.waitSignal(area.profile_load_finished, timeout=10_000).wait()
    assert _classes(area) == BENCH


def test_placeholder_icon_follows_the_theme(qtbot):
    apply_theme("light")
    placeholder = DockPlaceholder("Waveform", "Waveform")
    qtbot.addWidget(placeholder)
    light = placeholder._icon.pixmap().toImage()
    apply_theme("dark")
    assert placeholder._icon.pixmap().toImage() != light
