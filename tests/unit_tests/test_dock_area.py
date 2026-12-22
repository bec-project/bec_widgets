# pylint: disable=missing-function-docstring, missing-module-docstring, unused-import

import base64
import os
from unittest import mock
from unittest.mock import MagicMock, patch

import pytest
import shiboken6
from bec_material_icons import material_icon
from qtpy.QtCore import QSettings, QSize, Qt, QTimer
from qtpy.QtGui import QIcon, QPixmap
from qtpy.QtWidgets import QApplication, QDialog, QMessageBox, QSplitter, QToolButton, QWidget

import bec_widgets.widgets.containers.dock_area.basic_dock_area as basic_dock_module
import bec_widgets.widgets.containers.dock_area.dock_area as dock_area_module
import bec_widgets.widgets.containers.dock_area.profile_utils as profile_utils
from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.utils.colors import apply_theme, get_accent_colors
from bec_widgets.widgets.containers.dock_area.basic_dock_area import (
    DockAreaWidget,
    DockSettingsDialog,
)
from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea, SaveProfileDialog
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    SETTINGS_KEYS,
    baseline_profile_path,
    get_profile_info,
    is_experimental_features_enabled,
    is_profile_read_only,
    is_quick_select,
    list_profiles,
    load_baseline_profile_screenshot,
    load_runtime_profile_screenshot,
    open_baseline_settings,
    open_runtime_settings,
    read_manifest,
    restore_runtime_from_baseline,
    runtime_profile_path,
    set_experimental_features_enabled,
    set_quick_select,
    write_manifest,
)
from bec_widgets.widgets.containers.dock_area.settings.dialogs import (
    PreviewPanel,
    RestoreProfileDialog,
)
from bec_widgets.widgets.containers.dock_area.settings.workspace_manager import WorkSpaceManager
from bec_widgets.widgets.containers.qt_ads import CDockAreaWidget
from bec_widgets.widgets.control.device_control.positioner_grid import PositionerGrid
from bec_widgets.widgets.plots.waveform.waveform import Waveform


def _icon_colour(icon) -> str | None:
    """Return the colour of the first fully opaque pixel of an icon."""
    img = icon.pixmap(20, 20).toImage()
    for y in range(img.height()):
        for x in range(img.width()):
            colour = img.pixelColor(x, y)
            if colour.alpha() == 255:
                return colour.name()
    return None


@pytest.fixture
def advanced_dock_area(qtbot, mocked_client):
    """Create an AdvancedDockArea instance for testing."""
    widget = BECDockArea(client=mocked_client)
    qtbot.addWidget(widget)
    qtbot.waitExposed(widget)
    yield widget


@pytest.fixture(autouse=True)
def isolate_profile_storage(tmp_path, monkeypatch):
    """Ensure each test writes profiles into a unique temporary directory."""
    root = tmp_path / "profiles_root"
    root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(root))
    yield


@pytest.fixture
def temp_profile_dir():
    """Return the current temporary profile directory."""
    return os.environ["BECWIDGETS_PROFILE_DIR"]


@pytest.fixture
def clear_plugin_toolbar_actions_cache():
    dock_area_module._plugin_toolbar_actions.cache_clear()
    yield
    dock_area_module._plugin_toolbar_actions.cache_clear()


@pytest.fixture
def module_profile_factory(monkeypatch, tmp_path):
    """Provide a helper to create synthetic module-level (read-only) profiles."""
    module_dir = tmp_path / "module_profiles"
    module_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(profile_utils, "module_profiles_dir", lambda: str(module_dir))
    monkeypatch.setattr(profile_utils, "plugin_profiles_dir", lambda: None)

    def _create(name="readonly_profile", content="[profile]\n"):
        path = module_dir / f"{name}.ini"
        path.write_text(content)
        return name

    return _create


@pytest.fixture
def workspace_manager_target():
    class _Signal:
        def __init__(self):
            self._slot = None

        def connect(self, slot):
            self._slot = slot

        def emit(self, value):
            if self._slot:
                self._slot(value)

    class _Combo:
        def __init__(self):
            self.current_text = ""

        def setCurrentText(self, text):
            self.current_text = text

    class _Action:
        def __init__(self, widget):
            self.widget = widget

    class _Components:
        def __init__(self, combo):
            self._combo = combo

        def get_action(self, name):
            return _Action(self._combo)

    class _Toolbar:
        def __init__(self, combo):
            self.components = _Components(combo)

    class _Target:
        def __init__(self):
            self.profile_changed = _Signal()
            self._combo = _Combo()
            self.toolbar = _Toolbar(self._combo)
            self._current_profile_name = None
            self.load_profile_calls = []
            self.save_called = False
            self.refresh_calls = 0

        def load_profile(self, name):
            self.load_profile_calls.append(name)
            self._current_profile_name = name

        def save_profile(self):
            self.save_called = True

        def save_profile_dialog(self, name: str | None = None):
            """Mock save_profile_dialog that sets save_called flag."""
            self.save_called = True

        def _refresh_workspace_list(self):
            self.refresh_calls += 1

        def delete_profile(self, name: str, show_dialog: bool = False) -> bool:
            """Mock delete_profile that performs actual file deletion."""
            from qtpy.QtWidgets import QMessageBox

            from bec_widgets.widgets.containers.dock_area.profile_utils import (
                delete_profile_files,
                is_profile_read_only,
            )

            if is_profile_read_only(name):
                if show_dialog:
                    QMessageBox.information(
                        None,
                        "Delete Profile",
                        f"Profile '{name}' is read-only and cannot be deleted.",
                    )
                    return False
                raise ValueError(f"Profile '{name}' is read-only.")
            delete_profile_files(name)
            if self._current_profile_name == name:
                self._current_profile_name = None
            self._refresh_workspace_list()
            return True

    def _factory():
        return _Target()

    return _factory


@pytest.fixture
def basic_dock_area(qtbot, mocked_client):
    """Create a namesake DockAreaWidget without the advanced toolbar."""
    widget = DockAreaWidget(client=mocked_client, title="Test Dock Area")
    qtbot.addWidget(widget)
    qtbot.waitExposed(widget)
    yield widget


@pytest.fixture
def collapsed_dock_area(qtbot, mocked_client):
    """A two-column DockAreaWidget inside an outer QSplitter that collapses it to zero width."""
    outer = QSplitter()
    qtbot.addWidget(outer)
    outer.addWidget(QWidget())
    area = DockAreaWidget(parent=outer, client=mocked_client, title="Collapsed Dock Area")
    outer.addWidget(area)
    for name, where in (("left_panel", "left"), ("right_panel", "right")):
        panel = QWidget(parent=area)
        panel.setObjectName(name)
        area.new(panel, where=where)
    outer.resize(800, 600)
    outer.show()
    qtbot.waitExposed(outer)
    root = area.dock_manager.dockContainers()[0].rootSplitter()
    outer.setSizes([800, 0])
    qtbot.waitUntil(lambda: root.width() == 0)
    yield outer, area, root


class _NamespaceProfiles:
    """Helper that routes profile file helpers through a namespace."""

    def __init__(self, widget: BECDockArea):
        self.namespace = widget.profile_namespace

    def open_runtime(self, name: str):
        return open_runtime_settings(name, namespace=self.namespace)

    def open_baseline(self, name: str):
        return open_baseline_settings(name, namespace=self.namespace)

    def runtime_path(self, name: str) -> str:
        return runtime_profile_path(name, namespace=self.namespace)

    def baseline_path(self, name: str) -> str:
        return baseline_profile_path(name, namespace=self.namespace)

    def list_profiles(self) -> list[str]:
        return list_profiles(namespace=self.namespace)

    def set_quick_select(self, name: str, enabled: bool):
        set_quick_select(name, enabled, namespace=self.namespace)

    def is_quick_select(self, name: str) -> bool:
        return is_quick_select(name, namespace=self.namespace)


def profile_helper(widget: BECDockArea) -> _NamespaceProfiles:
    """Return a helper wired to the widget's profile namespace."""
    return _NamespaceProfiles(widget)


class TestBasicDockArea:
    """Focused coverage for the lightweight DockAreaWidget base."""

    @pytest.mark.parametrize("variant, margin", [("cards", 8), ("compact", 0)])
    def test_cards_sit_inside_the_canvas(self, qtbot, mocked_client, variant, margin):
        area = DockAreaWidget(client=mocked_client, variant=variant)
        qtbot.addWidget(area)
        area.resize(600, 400)
        area.show()
        qtbot.waitExposed(area)
        area.new(QWidget(), object_name="left_card", where="left")
        area.new(QWidget(), object_name="right_card", where="right")
        manager = area.dock_manager
        manager.restoreState(manager.saveState())
        qtbot.wait(50)
        cards = manager.findChildren(CDockAreaWidget)
        assert len(cards) == 2
        for card in cards:
            top_left = card.mapTo(manager, card.rect().topLeft())
            bottom_right = card.mapTo(manager, card.rect().bottomRight())
            assert top_left.y() == margin
            assert bottom_right.y() == manager.height() - 1 - margin
        assert min(card.mapTo(manager, card.rect().topLeft()).x() for card in cards) == margin
        assert (
            max(card.mapTo(manager, card.rect().bottomRight()).x() for card in cards)
            == manager.width() - 1 - margin
        )

    def test_narrow_areas_keep_docks_inside_the_card_frame(self, qtbot, basic_dock_area):
        app = QApplication.instance()
        sheet = app.styleSheet()
        app.setStyleSheet(
            f"{sheet}\nads--CDockAreaWidget {{ border: 1px solid red; padding: 0px 7px 9px 7px; }}"
        )
        try:
            for name, where in (("one", "left"), ("two", "right"), ("three", "bottom")):
                content = QWidget()
                content.setMinimumSize(220, 160)
                basic_dock_area.new(content, object_name=name, where=where)
            basic_dock_area.show()
            qtbot.waitExposed(basic_dock_area)
            basic_dock_area.resize(basic_dock_area.minimumSizeHint())
            qtbot.wait(50)

            for dock in basic_dock_area.dock_list():
                area = dock.dockAreaWidget()
                assert area.contentsRect().contains(dock.geometry())
                assert dock.widget().width() >= 220
        finally:
            app.setStyleSheet(sheet)

    def test_an_area_created_by_undocking_keeps_room_for_its_frame(self, qtbot, basic_dock_area):
        app = QApplication.instance()
        sheet = app.styleSheet()
        app.setStyleSheet(
            f"{sheet}\nads--CDockAreaWidget {{ border: 1px solid red; padding: 0px 7px 9px 7px; }}"
        )
        try:
            contents = {name: QWidget(objectName=name) for name in ("one", "two")}
            contents["one"].setMinimumSize(220, 160)
            dock = basic_dock_area.new(contents["one"], return_dock=True)
            basic_dock_area.new(contents["two"], tab_with=dock)
            basic_dock_area.show()
            qtbot.waitExposed(basic_dock_area)

            dock.setFloating()

            area = dock.dockAreaWidget()
            frame = area.size() - area.contentsRect().size()
            assert frame.width() > 0
            assert area.minimumWidth() >= dock.minimumWidth() + frame.width()
        finally:
            app.setStyleSheet(sheet)

    def test_new_widget_instance_registers_in_maps(self, basic_dock_area):
        panel_non_bec = QWidget(parent=basic_dock_area)
        panel_non_bec.setObjectName("panel_non_bec")

        panel_bec = Waveform(parent=basic_dock_area)
        panel_bec.setObjectName("panel_bec")

        dock_non_bec = basic_dock_area.new(panel_non_bec, return_dock=True)
        dock_bec = basic_dock_area.new(panel_bec, return_dock=True)

        assert dock_non_bec.objectName() == "panel_non_bec"
        assert dock_bec.objectName() == "panel_bec"
        assert len(basic_dock_area.dock_map()) == 2
        assert basic_dock_area.dock_map()["panel_non_bec"] is dock_non_bec
        assert basic_dock_area.dock_map()["panel_bec"] is dock_bec
        assert len(basic_dock_area.widget_map(bec_widgets_only=False)) == 2
        assert len(basic_dock_area.widget_map()) == 1
        assert basic_dock_area.widget_map(bec_widgets_only=False)["panel_non_bec"] is panel_non_bec
        assert basic_dock_area.widget_map(bec_widgets_only=False)["panel_bec"] is panel_bec

    def test_new_widget_string_creates_widget(self, basic_dock_area, qtbot):
        basic_dock_area.new("RingProgressBar")
        qtbot.waitUntil(lambda: len(basic_dock_area.dock_list()) > 0, timeout=1000)

        assert basic_dock_area.widget_list()

    def test_custom_close_handler_invoked(self, basic_dock_area, qtbot):
        class CloseAwareWidget(QWidget):
            def __init__(self, parent=None):
                super().__init__(parent)
                self.setObjectName("closable")
                self.closed = False

            def handle_dock_close(self, dock, widget):  # pragma: no cover - exercised via signal
                self.closed = True
                dock.closeDockWidget()
                dock.deleteDockWidget()

        widget = CloseAwareWidget(parent=basic_dock_area)
        dock = basic_dock_area.new(widget, return_dock=True)

        dock.closeRequested.emit()
        qtbot.waitUntil(lambda: widget.closed, timeout=1000)

        assert widget.closed is True
        assert "closable" not in basic_dock_area.dock_map()

    def test_attach_all_and_delete_all(self, basic_dock_area):
        first = QWidget(parent=basic_dock_area)
        first.setObjectName("floating_one")
        second = QWidget(parent=basic_dock_area)
        second.setObjectName("floating_two")

        dock_one = basic_dock_area.new(first, return_dock=True, start_floating=True)
        dock_two = basic_dock_area.new(second, return_dock=True, start_floating=True)
        assert dock_one.isFloating() and dock_two.isFloating()

        basic_dock_area.attach_all()

        assert not dock_one.isFloating()
        assert not dock_two.isFloating()

        basic_dock_area.delete_all()
        assert basic_dock_area.dock_list() == []

    def test_remove_widget_by_object_name(self, basic_dock_area, qtbot):
        """Test remove_widget removes widget by object name."""
        panel_one = QWidget(parent=basic_dock_area)
        panel_one.setObjectName("panel_one")
        panel_two = QWidget(parent=basic_dock_area)
        panel_two.setObjectName("panel_two")

        basic_dock_area.new(panel_one, return_dock=True)
        basic_dock_area.new(panel_two, return_dock=True)

        assert len(basic_dock_area.dock_list()) == 2
        assert "panel_one" in basic_dock_area.dock_map()
        assert "panel_two" in basic_dock_area.dock_map()

        # Remove panel_one
        result = basic_dock_area.delete("panel_one")
        qtbot.wait(100)

        assert result is True
        assert len(basic_dock_area.dock_list()) == 1
        assert "panel_one" not in basic_dock_area.dock_map()
        assert "panel_two" in basic_dock_area.dock_map()

    def test_manifest_serialization_includes_floating_geometry(
        self, basic_dock_area, qtbot, tmp_path
    ):
        anchored = QWidget(parent=basic_dock_area)
        anchored.setObjectName("anchored_widget")
        floating = QWidget(parent=basic_dock_area)
        floating.setObjectName("floating_widget")

        basic_dock_area.new(anchored, return_dock=True)
        dock_floating = basic_dock_area.new(floating, return_dock=True, start_floating=True)
        qtbot.waitUntil(lambda: dock_floating.isFloating(), timeout=2000)

        settings_path = tmp_path / "manifest.ini"
        settings = QSettings(str(settings_path), QSettings.IniFormat)
        write_manifest(settings, basic_dock_area.dock_list())
        settings.sync()

        manifest_entries = read_manifest(settings)
        assert len(manifest_entries) == 2
        assert manifest_entries[0]["object_name"] == "floating_widget"
        assert manifest_entries[0]["floating"] is True
        assert manifest_entries[0]["floating_relative"] is not None
        assert manifest_entries[1]["object_name"] == "anchored_widget"
        assert manifest_entries[1]["floating"] is False

    def test_tabbed_docks_keep_parent_after_tab_switch(self, basic_dock_area, qtbot):
        first = QWidget(parent=basic_dock_area)
        first.setObjectName("tab_parent_first")
        second = QWidget(parent=basic_dock_area)
        second.setObjectName("tab_parent_second")

        first_dock = basic_dock_area.new(first, return_dock=True)
        second_dock = basic_dock_area.new(second, return_dock=True, tab_with=first_dock)

        dock_area = first_dock.dockAreaWidget()
        assert dock_area is not None
        qtbot.waitUntil(lambda: second_dock.dockAreaWidget() is dock_area, timeout=1000)

        dock_area.setCurrentDockWidget(second_dock)
        qtbot.waitUntil(
            lambda: first_dock.parent() is dock_area and second_dock.parent() is dock_area,
            timeout=1000,
        )

        dock_area.setCurrentDockWidget(first_dock)
        qtbot.waitUntil(
            lambda: first_dock.parent() is dock_area and second_dock.parent() is dock_area,
            timeout=1000,
        )

    def test_splitter_weight_coercion_supports_aliases(self, basic_dock_area):
        weights = {"default": 0.5, "left": 2, "center": 3, "right": 4}

        result = basic_dock_area._coerce_weights(weights, 3, Qt.Orientation.Horizontal)

        assert result == [2.0, 3.0, 4.0]
        assert basic_dock_area._coerce_weights([0.0], 3, Qt.Orientation.Vertical) == [0.0, 1.0, 1.0]
        assert basic_dock_area._coerce_weights([0.0, 0.0], 2, Qt.Orientation.Vertical) == [1.0, 1.0]

    def test_splitter_override_keys_are_normalized(self, basic_dock_area):
        overrides = {0: [1, 2], (1, 0): [3, 4], "2.1": [5], " / ": [6]}

        normalized = basic_dock_area._normalize_override_keys(overrides)

        assert normalized == {(0,): [1, 2], (1, 0): [3, 4], (2, 1): [5], (): [6]}

    def test_schedule_splitter_weights_sets_sizes(self, basic_dock_area, monkeypatch):
        monkeypatch.setattr(QTimer, "singleShot", lambda *_args: _args[-1]())

        class DummySplitter:
            def __init__(self):
                self._children = [object(), object(), object()]
                self.sizes = None
                self.stretch = []

            def count(self):
                return len(self._children)

            def orientation(self):
                return Qt.Orientation.Horizontal

            def width(self):
                return 300

            def height(self):
                return 120

            def setSizes(self, sizes):
                self.sizes = sizes

            def setStretchFactor(self, idx, value):
                self.stretch.append((idx, value))

            def findChildren(self, *_args, **_kwargs):
                return []

            def setProperty(self, name, value):
                self.__dict__[name] = value

            def property(self, name):
                return self.__dict__.get(name)

        splitter = DummySplitter()

        basic_dock_area._schedule_splitter_weights(splitter, [1, 2, 1])

        assert splitter.sizes == [75, 150, 75]
        assert splitter.stretch == [(0, 100), (1, 200), (2, 100)]

    def test_apply_splitter_tree_honors_overrides(self, basic_dock_area, monkeypatch):
        class DummySplitter:
            def __init__(self, orientation, children=None, label="splitter"):
                self._orientation = orientation
                self._children = list(children or [])
                self.label = label

            def count(self):
                return len(self._children)

            def orientation(self):
                return self._orientation

            def widget(self, idx):
                return self._children[idx]

        monkeypatch.setattr(basic_dock_module.QtAds, "CDockSplitter", DummySplitter)

        leaf = DummySplitter(Qt.Orientation.Horizontal, [], label="leaf")
        column_one = DummySplitter(Qt.Orientation.Vertical, [leaf], label="column_one")
        column_zero = DummySplitter(Qt.Orientation.Vertical, [], label="column_zero")
        root = DummySplitter(Qt.Orientation.Horizontal, [column_zero, column_one], label="root")

        calls = []

        def fake_schedule(self, splitter, weights):
            calls.append((splitter.label, weights))

        monkeypatch.setattr(DockAreaWidget, "_schedule_splitter_weights", fake_schedule)

        overrides = {(): ["root_override"], (0,): ["column_override"]}

        basic_dock_area._apply_splitter_tree(
            root, (), horizontal=[1, 2], vertical=[3, 4], overrides=overrides
        )

        assert calls[0] == ("root", ["root_override"])
        assert calls[1] == ("column_zero", ["column_override"])
        assert calls[2] == ("column_one", [3, 4])
        assert calls[3] == ("leaf", ["column_override"])

    def test_set_layout_ratios_normalizes_and_applies(self, basic_dock_area, monkeypatch):
        class DummyContainer:
            def __init__(self, splitter):
                self._splitter = splitter

            def rootSplitter(self):
                return self._splitter

        root_one = object()
        root_two = object()
        containers = [DummyContainer(root_one), DummyContainer(None), DummyContainer(root_two)]

        monkeypatch.setattr(basic_dock_area.dock_manager, "dockContainers", lambda: containers)

        calls = []

        def fake_apply(self, splitter, path, horizontal, vertical, overrides):
            calls.append((splitter, path, horizontal, vertical, overrides))

        monkeypatch.setattr(DockAreaWidget, "_apply_splitter_tree", fake_apply)

        basic_dock_area.set_layout_ratios(
            horizontal=[1, 1, 1], vertical=[2, 3], splitter_overrides={"1/0": [5, 5], "": [9]}
        )

        assert len(calls) == 2
        for splitter, path, horizontal, vertical, overrides in calls:
            assert splitter in {root_one, root_two}
            assert path == ()
            assert horizontal == [1, 1, 1]
            assert vertical == [2, 3]
            assert overrides == {(): [9], (1, 0): [5, 5]}

    def test_layout_ratios_skip_splitter_deleted_before_apply(self, basic_dock_area, qtbot):
        """Deferred ratio callbacks must skip splitters deleted before they run (#1317)."""
        panels = {}
        for name in ("left", "top", "bottom"):
            panel = QWidget(parent=basic_dock_area)
            panel.setObjectName(name)
            panels[name] = panel
        basic_dock_area.new(panels["left"], where="left")
        top_dock = basic_dock_area.new(panels["top"], where="right", return_dock=True)
        basic_dock_area.new(panels["bottom"], where="bottom", relative_to=top_dock)

        root = basic_dock_area.dock_manager.dockContainers()[0].rootSplitter()
        nested = [
            root.widget(idx)
            for idx in range(root.count())
            if isinstance(root.widget(idx), basic_dock_module.QtAds.CDockSplitter)
        ]
        assert len(nested) == 1

        basic_dock_area.set_layout_ratios(horizontal=[1, 3], vertical=[3, 1])
        # Removing a dock from the nested column makes ADS delete that splitter right away,
        # before the deferred ratio callbacks had a chance to run.
        basic_dock_area.delete("bottom")
        assert not shiboken6.isValid(nested[0])

        with qtbot.captureExceptions() as exceptions:
            qtbot.wait(50)

        assert exceptions == []
        # The surviving root splitter still receives its ratios.
        left_px, right_px = root.sizes()
        assert right_px > 2 * left_px

    def test_splitter_weights_retry_skips_deleted_splitter(self, basic_dock_area, qtbot):
        """A re-scheduled apply (geometry not ready yet) must not touch a deleted splitter."""
        splitter = basic_dock_module.QtAds.CDockSplitter(Qt.Orientation.Horizontal, basic_dock_area)
        splitter.addWidget(QWidget())
        splitter.addWidget(QWidget())
        splitter.resize(0, 0)  # no usable geometry -> apply() waits to be retried

        basic_dock_area._schedule_splitter_weights(splitter, [1, 2])
        QApplication.processEvents()  # first apply() runs and re-schedules
        shiboken6.delete(splitter)

        with qtbot.captureExceptions() as exceptions:
            qtbot.wait(50)

        assert exceptions == []

    def test_floating_state_retry_skips_deleted_dock(self, basic_dock_area, qtbot):
        """The floating-geometry retry must not touch a dock deleted in the meantime."""
        panel = QWidget(parent=basic_dock_area)
        panel.setObjectName("floating_retry")
        dock = basic_dock_area.new(panel, return_dock=True)
        assert dock.floatingDockContainer() is None  # docked -> a retry gets scheduled

        basic_dock_area._apply_floating_state_to_dock(
            dock, {"relative": {"x": 0.1, "y": 0.1, "w": 0.5, "h": 0.5}}
        )
        basic_dock_area.delete("floating_retry")

        with qtbot.captureExceptions() as exceptions:
            qtbot.wait(200)

        assert not shiboken6.isValid(dock)
        assert exceptions == []

    def test_layout_ratios_wait_for_geometry_without_busy_polling(
        self, collapsed_dock_area, qtbot, monkeypatch
    ):
        """A dock area laid out at zero size must not re-arm a 0 ms timer until it gets geometry.

        The ratios are still applied once the area is given real space.
        """
        outer, area, root = collapsed_dock_area
        single_shots = []
        real_qtimer = basic_dock_module.QTimer

        class CountingQTimer(real_qtimer):
            @staticmethod
            def singleShot(*args):
                single_shots.append(args[0])
                return real_qtimer.singleShot(*args)

        monkeypatch.setattr(basic_dock_module, "QTimer", CountingQTimer)
        area.set_layout_ratios(horizontal=[1, 3])
        qtbot.wait(100)
        scheduled_while_collapsed = len(single_shots)

        outer.setSizes([400, 400])  # give the dock area real width again
        qtbot.waitUntil(lambda: root.width() > 0)
        qtbot.waitUntil(lambda: root.sizes()[1] > 2 * root.sizes()[0])

        # Without geometry the callback used to re-arm itself every event-loop pass (tens of
        # thousands of times in 100 ms); now it waits for the splitter's resize instead.
        assert scheduled_while_collapsed <= 2

    def test_layout_ratios_latest_call_wins_while_collapsed(self, collapsed_dock_area, qtbot):
        """Repeated ratio requests on a zero-size splitter keep one pending retry, the latest."""
        outer, area, root = collapsed_dock_area
        area.set_layout_ratios(horizontal=[1, 3])
        qtbot.wait(20)
        area.set_layout_ratios(horizontal=[3, 1])
        qtbot.wait(20)

        pending = root.findChildren(
            basic_dock_module._ResizeWatcher, options=Qt.FindChildOption.FindDirectChildrenOnly
        )
        assert len(pending) == 1

        outer.setSizes([400, 400])
        qtbot.waitUntil(lambda: root.width() > 0)
        qtbot.waitUntil(lambda: root.sizes()[0] > 2 * root.sizes()[1])
        qtbot.wait(20)
        assert root.findChildren(basic_dock_module._ResizeWatcher) == []

    def test_layout_ratios_newer_call_wins_over_pending_resize_retry(
        self, collapsed_dock_area, qtbot
    ):
        """A retry waiting for a resize must not overwrite ratios requested after it."""
        outer, area, root = collapsed_dock_area
        area.set_layout_ratios(horizontal=[1, 3])
        qtbot.wait(20)  # applied while collapsed -> waits for the next resize
        area.set_layout_ratios(horizontal=[3, 1])
        # Resizing before the newer request ran used to fire the older retry after it.
        outer.setSizes([400, 400])
        qtbot.waitUntil(lambda: root.width() > 0)
        qtbot.wait(50)

        left_px, right_px = root.sizes()
        assert left_px > 2 * right_px
        assert root.findChildren(basic_dock_module._ResizeWatcher) == []

    def test_layout_ratios_superseded_request_does_not_apply(self, collapsed_dock_area, qtbot):
        """An older request still queued when a newer one arrives must not win either."""
        outer, area, root = collapsed_dock_area
        area.set_layout_ratios(horizontal=[1, 3])
        # The area gets its width back between the two queued applies.
        QTimer.singleShot(0, outer, lambda: outer.setSizes([400, 400]))
        area.set_layout_ratios(horizontal=[3, 1])
        qtbot.waitUntil(lambda: root.width() > 0)
        qtbot.wait(50)

        left_px, right_px = root.sizes()
        assert left_px > 2 * right_px

    def test_first_dock_title_bar_preference_survives_second_dock(self, basic_dock_area):
        first = QWidget(parent=basic_dock_area)
        first.setObjectName("first_panel")
        second = QWidget(parent=basic_dock_area)
        second.setObjectName("second_panel")

        first_dock = basic_dock_area.new(first, return_dock=True, show_title_bar=False)
        assert first_dock.dockAreaWidget().titleBar().isHidden()

        # Adding a second dock makes ADS force-reshow the first area's title bar;
        # the stored preference must win.
        basic_dock_area.new(second, where="bottom", relative_to=first_dock, show_title_bar=False)

        assert first_dock.dockAreaWidget().titleBar().isHidden()

    def test_show_settings_action_defaults_disabled(self, basic_dock_area):
        widget = QWidget(parent=basic_dock_area)
        widget.setObjectName("settings_default")

        dock = basic_dock_area.new(widget, return_dock=True)

        assert dock._dock_preferences.get("show_settings_action") is False
        assert not hasattr(dock, "setting_action")

    def test_show_settings_action_can_be_enabled(self, basic_dock_area):
        widget = QWidget(parent=basic_dock_area)
        widget.setObjectName("settings_enabled")

        dock = basic_dock_area.new(widget, return_dock=True, show_settings_action=True)

        assert dock._dock_preferences.get("show_settings_action") is True
        assert hasattr(dock, "setting_action")
        assert dock.setting_action.toolTip() == "Dock settings"

    def test_collect_splitter_info_describes_children(self, basic_dock_area, monkeypatch):
        class DummyDockWidget:
            def __init__(self, name):
                self._name = name

            def objectName(self):
                return self._name

        class DummyDockArea:
            def __init__(self, dock_names):
                self._docks = [DummyDockWidget(name) for name in dock_names]

            def dockWidgets(self):
                return self._docks

        class DummySplitter:
            def __init__(self, orientation, children=None):
                self._orientation = orientation
                self._children = list(children or [])

            def orientation(self):
                return self._orientation

            def count(self):
                return len(self._children)

            def widget(self, idx):
                return self._children[idx]

        class Spacer:
            pass

        monkeypatch.setattr(basic_dock_module, "CDockSplitter", DummySplitter)
        monkeypatch.setattr(basic_dock_module, "CDockAreaWidget", DummyDockArea)
        monkeypatch.setattr(basic_dock_module, "CDockWidget", DummyDockWidget)

        nested_splitter = DummySplitter(Qt.Orientation.Horizontal)
        dock_area_child = DummyDockArea(["left", "right"])
        dock_child = DummyDockWidget("solo")
        spacer = Spacer()
        root_splitter = DummySplitter(
            Qt.Orientation.Vertical, [nested_splitter, dock_area_child, dock_child, spacer]
        )

        results = []

        basic_dock_area._collect_splitter_info(root_splitter, (2,), results, container_index=5)

        assert len(results) == 2
        root_entry = results[0]
        assert root_entry["container"] == 5
        assert root_entry["path"] == (2,)
        assert root_entry["orientation"] == "vertical"
        assert root_entry["children"] == [
            {"index": 0, "type": "splitter"},
            {"index": 1, "type": "dock_area", "docks": ["left", "right"]},
            {"index": 2, "type": "dock", "name": "solo"},
            {"index": 3, "type": "Spacer"},
        ]
        nested_entry = results[1]
        assert nested_entry["path"] == (2, 0)
        assert nested_entry["orientation"] == "horizontal"

    def test_describe_layout_aggregates_containers(self, basic_dock_area, monkeypatch):
        class DummyContainer:
            def __init__(self, splitter):
                self._splitter = splitter

            def rootSplitter(self):
                return self._splitter

        containers = [DummyContainer("root0"), DummyContainer(None), DummyContainer("root2")]
        monkeypatch.setattr(basic_dock_area.dock_manager, "dockContainers", lambda: containers)

        calls = []

        def recorder(self, splitter, path, results, container_index):
            entry = {"container": container_index, "splitter": splitter, "path": path}
            results.append(entry)
            calls.append(entry)

        monkeypatch.setattr(DockAreaWidget, "_collect_splitter_info", recorder)

        info = basic_dock_area.describe_layout()

        assert info == calls
        assert [entry["splitter"] for entry in info] == ["root0", "root2"]
        assert [entry["container"] for entry in info] == [0, 2]
        assert all(entry["path"] == () for entry in info)

    def test_print_layout_structure_formats_output(self, basic_dock_area, monkeypatch, capsys):
        entries = [
            {
                "container": 1,
                "path": (0,),
                "orientation": "horizontal",
                "children": [
                    {"index": 0, "type": "dock_area", "docks": ["alpha", "beta"]},
                    {"index": 1, "type": "dock", "name": "solo"},
                    {"index": 2, "type": "splitter"},
                    {"index": 3, "type": "Placeholder"},
                ],
            }
        ]

        monkeypatch.setattr(DockAreaWidget, "describe_layout", lambda self: entries)

        basic_dock_area.print_layout_structure()

        captured = capsys.readouterr().out.strip().splitlines()
        assert captured == [
            "container=1 path=(0,) orientation=horizontal -> "
            "[0:dock_area[alpha, beta], 1:dock(solo), 2:splitter, 3:Placeholder]"
        ]


class TestDockManagement:
    """Test dock creation, management, and manipulation."""

    def test_new_widget_string(self, advanced_dock_area, qtbot):
        """Test creating a new widget from string."""
        initial_count = len(advanced_dock_area.dock_list())

        # Create a widget by string name
        widget = advanced_dock_area.new("RingProgressBar")

        # Wait for the dock to be created (since it's async)
        qtbot.wait(200)

        # Check that dock was actually created
        assert len(advanced_dock_area.dock_list()) == initial_count + 1

        # Check widget was returned
        assert widget is not None
        assert hasattr(widget, "name_established")

    def test_new_widget_instance(self, advanced_dock_area, qtbot):
        """Test creating dock with existing widget instance."""
        from bec_widgets.widgets.plots.waveform.waveform import Waveform

        initial_count = len(advanced_dock_area.dock_list())

        # Create widget instance
        widget_instance = Waveform(parent=advanced_dock_area, client=advanced_dock_area.client)
        widget_instance.setObjectName("test_widget")

        # Add it to dock area
        result = advanced_dock_area.new(widget_instance)

        # Should return the same instance
        assert result == widget_instance

        qtbot.wait(200)

        assert len(advanced_dock_area.dock_list()) == initial_count + 1

    def test_dock_map(self, advanced_dock_area, qtbot):
        """Test dock_map returns correct mapping."""
        # Initially empty
        dock_map = advanced_dock_area.dock_map()
        assert isinstance(dock_map, dict)
        initial_count = len(dock_map)

        # Create a widget
        advanced_dock_area.new("Waveform")
        qtbot.wait(200)

        # Check dock map updated
        new_dock_map = advanced_dock_area.dock_map()
        assert len(new_dock_map) == initial_count + 1

    def test_dock_list(self, advanced_dock_area, qtbot):
        """Test dock_list returns list of docks."""
        dock_list = advanced_dock_area.dock_list()
        assert isinstance(dock_list, list)
        initial_count = len(dock_list)

        # Create a widget
        advanced_dock_area.new("Waveform")
        qtbot.wait(200)

        # Check dock list updated
        new_dock_list = advanced_dock_area.dock_list()
        assert len(new_dock_list) == initial_count + 1

    def test_widget_map(self, advanced_dock_area, qtbot):
        """Test widget_map returns widget mapping."""
        widget_map = advanced_dock_area.widget_map()
        assert isinstance(widget_map, dict)
        initial_count = len(widget_map)

        # Create a widget
        advanced_dock_area.new("RingProgressBar")
        qtbot.wait(200)

        # Check widget map updated
        new_widget_map = advanced_dock_area.widget_map()
        assert len(new_widget_map) == initial_count + 1

    def test_widget_list(self, advanced_dock_area, qtbot):
        """Test widget_list returns list of widgets."""
        widget_list = advanced_dock_area.widget_list()
        assert isinstance(widget_list, list)
        initial_count = len(widget_list)

        # Create a widget
        advanced_dock_area.new("RingProgressBar")
        qtbot.wait(200)

        # Check widget list updated
        new_widget_list = advanced_dock_area.widget_list()
        assert len(new_widget_list) == initial_count + 1

    def test_delete_all(self, advanced_dock_area, qtbot):
        """Test delete_all functionality."""
        # Create multiple widgets
        advanced_dock_area.new("RingProgressBar")
        advanced_dock_area.new("RingProgressBar")

        # Wait for docks to be created
        qtbot.wait(200)

        initial_count = len(advanced_dock_area.dock_list())
        assert initial_count >= 2

        # Delete all
        advanced_dock_area.delete_all()

        # Wait for deletion to complete
        qtbot.wait(200)

        # Should have no docks
        assert len(advanced_dock_area.dock_list()) == 0


class TestAdvancedDockSettingsAction:
    """Ensure AdvancedDockArea exposes dock settings actions by default."""

    def test_settings_action_installed_by_default(self, advanced_dock_area):
        widget = QWidget(parent=advanced_dock_area)
        widget.setObjectName("advanced_default_settings")

        dock = advanced_dock_area.new(widget, return_dock=True)

        assert hasattr(dock, "setting_action")
        assert dock.setting_action.toolTip() == "Dock settings"
        assert dock._dock_preferences.get("show_settings_action") is True

    def test_settings_action_can_be_disabled(self, advanced_dock_area):
        widget = QWidget(parent=advanced_dock_area)
        widget.setObjectName("advanced_settings_off")

        dock = advanced_dock_area.new(widget, return_dock=True, show_settings_action=False)

        assert not hasattr(dock, "setting_action")
        assert dock._dock_preferences.get("show_settings_action") is False


class TestWorkspaceLocking:
    """Test workspace locking functionality."""

    def test_lock_workspace_property_getter(self, advanced_dock_area):
        """Test workspace_is_locked property getter."""
        # Initially unlocked
        assert advanced_dock_area.workspace_is_locked is False

        # Set locked state directly
        advanced_dock_area._locked = True
        assert advanced_dock_area.workspace_is_locked is True

    def test_lock_workspace_property_setter(self, advanced_dock_area, qtbot):
        """Test workspace_is_locked property setter."""
        # Create a dock first
        advanced_dock_area.new("RingProgressBar")
        qtbot.wait(200)

        # Initially unlocked
        assert advanced_dock_area.workspace_is_locked is False

        # Lock workspace
        advanced_dock_area.workspace_is_locked = True
        assert advanced_dock_area._locked is True
        assert advanced_dock_area.workspace_is_locked is True

        # Unlock workspace
        advanced_dock_area.workspace_is_locked = False
        assert advanced_dock_area._locked is False
        assert advanced_dock_area.workspace_is_locked is False


class TestDeveloperMode:
    """Test developer mode functionality."""

    def test_developer_mode_toggle(self, advanced_dock_area):
        """Test developer mode toggle functionality."""
        # Check initial state
        initial_editable = advanced_dock_area._editable

        # Toggle developer mode
        advanced_dock_area._on_developer_mode_toggled(True)
        assert advanced_dock_area._editable is True
        assert advanced_dock_area.workspace_is_locked is False

        advanced_dock_area._on_developer_mode_toggled(False)
        assert advanced_dock_area._editable is False
        assert advanced_dock_area.workspace_is_locked is True

    def test_set_editable(self, advanced_dock_area):
        """Test _set_editable functionality."""
        # Test setting editable to True
        advanced_dock_area._set_editable(True)
        assert advanced_dock_area.workspace_is_locked is False
        assert advanced_dock_area._editable is True

        # Test setting editable to False
        advanced_dock_area._set_editable(False)
        assert advanced_dock_area.workspace_is_locked is True
        assert advanced_dock_area._editable is False


class TestToolbarFunctionality:
    """Test toolbar setup and functionality."""

    def test_toolbar_plot_actions(self, advanced_dock_area):
        """Test plot toolbar actions trigger widget creation."""
        plot_actions = [
            "waveform",
            "scatter_waveform",
            "multi_waveform",
            "image",
            "motor_map",
            "heatmap",
        ]

        for action_name in plot_actions:
            with patch.object(advanced_dock_area, "new") as mock_new:
                menu_plots = advanced_dock_area.toolbar.components.get_action("menu_plots")
                action = menu_plots.actions[action_name].action

                # Get the expected widget type from the action mappings
                widget_type = advanced_dock_area._ACTION_MAPPINGS["menu_plots"][action_name][2]

                action.trigger()
                mock_new.assert_called_once_with(widget=widget_type)

    def test_toolbar_device_actions(self, advanced_dock_area):
        """Test device toolbar actions trigger widget creation."""
        device_actions = ["scan_control", "positioner_grid", "positioner_box_2D"]

        for action_name in device_actions:
            with patch.object(advanced_dock_area, "new") as mock_new:
                menu_devices = advanced_dock_area.toolbar.components.get_action("menu_devices")
                action = menu_devices.actions[action_name].action

                # Get the expected widget type from the action mappings
                widget_type = advanced_dock_area._ACTION_MAPPINGS["menu_devices"][action_name][2]

                action.trigger()
                mock_new.assert_called_once_with(widget=widget_type)

    def test_toolbar_utils_actions(self, advanced_dock_area):
        """Test utils toolbar actions trigger widget creation."""
        utils_actions = [
            "queue",
            "terminal",
            "status",
            "progress_bar",
            "scan_progress_bar",
            "sbb_monitor",
            "beamline_state_manager",
        ]

        for action_name in utils_actions:
            with patch.object(advanced_dock_area, "new") as mock_new:
                menu_utils = advanced_dock_area.toolbar.components.get_action("menu_utils")
                action = menu_utils.actions[action_name].action

                # Skip log_panel as it's disabled
                if action_name == "log_panel":
                    assert not action.isEnabled()
                    continue

                # Get the expected widget type from the action mappings
                widget_type = advanced_dock_area._ACTION_MAPPINGS["menu_utils"][action_name][2]

                action.trigger()
                if action_name == "terminal":
                    mock_new.assert_called_once_with(
                        widget="BecConsole", closable=True, startup_cmd=None
                    )
                else:
                    mock_new.assert_called_once_with(widget=widget_type)

    def test_attach_all_action(self, advanced_dock_area, qtbot):
        """Test attach_all toolbar action."""
        # Create floating docks
        advanced_dock_area.new("RingProgressBar", start_floating=True)
        advanced_dock_area.new("RingProgressBar", start_floating=True)

        qtbot.wait(200)

        initial_floating = len(advanced_dock_area.dock_manager.floatingWidgets())

        # Trigger attach all action
        action = advanced_dock_area.toolbar.components.get_action("attach_all").action
        action.trigger()

        # Wait a bit for the operation
        qtbot.wait(200)

        # Should have fewer or same floating widgets
        final_floating = len(advanced_dock_area.dock_manager.floatingWidgets())
        assert final_floating <= initial_floating

    def test_load_profile_restores_floating_dock(self, advanced_dock_area, qtbot):
        helper = profile_helper(advanced_dock_area)
        settings = helper.open_runtime("floating_profile")
        settings.clear()

        settings.setValue("profile/created_at", "2025-11-23T00:00:00Z")
        settings.beginWriteArray(SETTINGS_KEYS["manifest"], 2)

        # Floating entry
        settings.setArrayIndex(0)
        settings.setValue("object_name", "FloatingWaveform")
        settings.setValue("widget_class", "RingProgressBar")
        settings.setValue("closable", True)
        settings.setValue("floatable", True)
        settings.setValue("movable", True)
        settings.setValue("floating", True)
        settings.setValue("floating_screen", "")
        settings.setValue("floating_rel_x", 0.1)
        settings.setValue("floating_rel_y", 0.1)
        settings.setValue("floating_rel_w", 0.2)
        settings.setValue("floating_rel_h", 0.2)
        settings.setValue("floating_abs_x", 50)
        settings.setValue("floating_abs_y", 50)
        settings.setValue("floating_abs_w", 200)
        settings.setValue("floating_abs_h", 150)

        # Anchored entry
        settings.setArrayIndex(1)
        settings.setValue("object_name", "EmbeddedWaveform")
        settings.setValue("widget_class", "RingProgressBar")
        settings.setValue("closable", True)
        settings.setValue("floatable", True)
        settings.setValue("movable", True)
        settings.setValue("floating", False)
        settings.setValue("floating_screen", "")
        settings.setValue("floating_rel_x", 0.0)
        settings.setValue("floating_rel_y", 0.0)
        settings.setValue("floating_rel_w", 0.0)
        settings.setValue("floating_rel_h", 0.0)
        settings.setValue("floating_abs_x", 0)
        settings.setValue("floating_abs_y", 0)
        settings.setValue("floating_abs_w", 0)
        settings.setValue("floating_abs_h", 0)
        settings.endArray()
        settings.sync()

        advanced_dock_area.delete_all()
        advanced_dock_area.load_profile("floating_profile")

        qtbot.waitUntil(lambda: "FloatingWaveform" in advanced_dock_area.dock_map(), timeout=3000)
        floating_dock = advanced_dock_area.dock_map()["FloatingWaveform"]
        assert floating_dock.isFloating()

    def test_screenshot_action(self, advanced_dock_area, tmpdir):
        """Test screenshot toolbar action."""
        # Create a test screenshot file path in tmpdir
        screenshot_path = tmpdir.join("test_screenshot.png")

        # Mock the QFileDialog.getSaveFileName to return a test filename
        with mock.patch("bec_widgets.utils.bec_widget.QFileDialog.getSaveFileName") as mock_dialog:
            mock_dialog.return_value = (str(screenshot_path), "PNG Files (*.png)")

            # Mock the screenshot.save method
            with mock.patch.object(advanced_dock_area, "grab") as mock_grab:
                mock_screenshot = mock.MagicMock()
                mock_grab.return_value = mock_screenshot

                # Trigger the screenshot main button
                action = advanced_dock_area.toolbar.components.get_action("screenshot")
                action.main_button.click()

                # Verify the dialog was called
                mock_dialog.assert_called_once()

                # Verify grab was called
                mock_grab.assert_called_once()

                # Verify save was called with the filename
                mock_screenshot.save.assert_called_once_with(str(screenshot_path))

    def test_screenshot_button_has_scilog_dropdown(self, advanced_dock_area):
        """Test screenshot toolbar button exposes a SciLog dropdown option."""
        action = advanced_dock_area.toolbar.components.get_action("screenshot")
        button = action.main_button

        assert isinstance(button, QToolButton)
        assert button.popupMode() == QToolButton.ToolButtonPopupMode.MenuButtonPopup
        assert button.menu() is not None
        assert [menu_action.text() for menu_action in button.menu().actions()] == [
            "Take Screenshot",
            "Send Screenshot to SciLog",
        ]

    def test_screenshot_to_scilog_action(self, advanced_dock_area):
        """Test sending a screenshot through the BEC SciLog messaging service."""
        mock_message = mock.MagicMock()
        mock_message.add_attachment.return_value = mock_message
        advanced_dock_area.client.messaging.scilog.new = mock.MagicMock(return_value=mock_message)
        advanced_dock_area.client.messaging.scilog._enabled = True

        with mock.patch.object(advanced_dock_area, "grab") as mock_grab:
            mock_screenshot = mock.MagicMock()
            mock_screenshot.isNull.return_value = False
            mock_screenshot.save.return_value = True
            mock_grab.return_value = mock_screenshot

            action = advanced_dock_area.toolbar.components.get_action("screenshot")
            assert action.main_button is not None
            scilog_menu_action = action.main_button.menu().actions()[1]
            scilog_menu_action.trigger()

        advanced_dock_area.client.messaging.scilog.new.assert_called_once_with()
        mock_message.add_attachment.assert_called_once()
        mock_message.send.assert_called_once_with()

    def test_plugin_toolbar_actions_empty_when_no_plugins(self, clear_plugin_toolbar_actions_cache):
        """Test that no plugin toolbar actions are produced when no plugin widgets exist."""
        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.get_plugin_rpc_widget_registry",
            return_value={},
        ):
            plugin_actions = dock_area_module._plugin_toolbar_actions()

        assert plugin_actions == {}

    def test_plugin_toolbar_actions_include_available_plugins(
        self, clear_plugin_toolbar_actions_cache
    ):
        """Test that plugin toolbar actions are built from RPC widgets and generated icons."""
        plugin_registry = {
            "FakePluginWidget": ("fake_plugin.widgets.fake_plugin_widget", "FakePluginWidget")
        }
        with (
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.get_plugin_rpc_widget_registry",
                return_value=plugin_registry,
            ),
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.get_plugin_widget_icons",
                return_value={"FakePluginWidget": "star"},
            ),
        ):
            plugin_actions = dock_area_module._plugin_toolbar_actions()

        assert plugin_actions == {
            "FakePluginWidget": ("star", "Fake Plugin Widget", "FakePluginWidget")
        }

    def test_plugin_toolbar_actions_ignore_builtin_name_collisions(
        self, clear_plugin_toolbar_actions_cache
    ):
        """Test that plugin widgets shadowed by built-ins are not added to the plugin menu."""
        plugin_registry = {"Waveform": ("fake_plugin.widgets.waveform", "Waveform")}
        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.get_plugin_rpc_widget_registry",
            return_value=plugin_registry,
        ):
            plugin_actions = dock_area_module._plugin_toolbar_actions()

        assert plugin_actions == {}

    def test_new_plugin_widget_passes_toolbar_icon_to_new(self):
        """Test that plugin widget creation passes the toolbar icon to dock creation."""
        dock_area = MagicMock()
        toolbar_action = MagicMock()
        dock_icon = object()
        toolbar_action.get_icon.return_value = dock_icon

        BECDockArea._new_plugin_widget(dock_area, "FakePluginWidget", toolbar_action)

        toolbar_action.get_icon.assert_called_once_with()
        dock_area.new.assert_called_once_with(widget="FakePluginWidget", dock_icon=dock_icon)


class TestDockSettingsDialog:
    """Test dock settings dialog functionality."""

    def test_dock_settings_dialog_init(self, advanced_dock_area):
        """Test DockSettingsDialog initialization."""
        from bec_widgets.widgets.utility.visual.dark_mode_button.dark_mode_button import (
            DarkModeButton,
        )

        # Create a real widget
        mock_widget = DarkModeButton(parent=advanced_dock_area)
        dialog = DockSettingsDialog(advanced_dock_area, mock_widget)

        assert dialog.windowTitle() == "Dock Settings"
        assert dialog.isModal()
        assert hasattr(dialog, "prop_editor")

    def test_open_dock_settings_dialog(self, advanced_dock_area, qtbot):
        """Test opening dock settings dialog."""
        from bec_widgets.widgets.utility.visual.dark_mode_button.dark_mode_button import (
            DarkModeButton,
        )

        # Create real widget and dock
        widget = DarkModeButton(parent=advanced_dock_area)
        widget.setObjectName("test_widget")

        # Create a real dock
        dock = advanced_dock_area._make_dock(widget, closable=True, floatable=True, movable=True)

        # Mock dialog exec to avoid blocking
        with patch.object(DockSettingsDialog, "exec") as mock_exec:
            mock_exec.return_value = QDialog.Accepted

            # Call the method
            advanced_dock_area._open_dock_settings_dialog(dock, widget)

            # Verify dialog was created and exec called
            mock_exec.assert_called_once()


class TestSaveProfileDialog:
    """Test save profile dialog functionality."""

    def test_save_profile_dialog_init(self, qtbot):
        """Test SaveProfileDialog initialization."""
        dialog = SaveProfileDialog(None, "test_profile")
        qtbot.addWidget(dialog)

        assert dialog.windowTitle() == "Save Workspace Profile"
        assert dialog.isModal()
        assert dialog.name_edit.text() == "test_profile"

    def test_save_profile_dialog_get_values(self, qtbot):
        """Test getting values from SaveProfileDialog."""
        dialog = SaveProfileDialog(None)
        qtbot.addWidget(dialog)

        dialog.name_edit.setText("my_profile")
        dialog.quick_select_checkbox.setChecked(True)

        assert dialog.get_profile_name() == "my_profile"
        assert dialog.is_quick_select() is True

    def test_save_button_enabled_state(self, qtbot):
        """Test save button is enabled/disabled based on name input."""
        dialog = SaveProfileDialog(None)
        qtbot.addWidget(dialog)

        # Initially should be disabled (empty name)
        assert not dialog.save_btn.isEnabled()

        # Should be enabled when name is entered
        dialog.name_edit.setText("test")
        assert dialog.save_btn.isEnabled()

        # Should be disabled when name is cleared
        dialog.name_edit.setText("")
        assert not dialog.save_btn.isEnabled()

    def test_accept_blocks_empty_name(self, qtbot):
        dialog = SaveProfileDialog(None)
        qtbot.addWidget(dialog)
        dialog.name_edit.clear()

        dialog.accept()

        assert dialog.result() == QDialog.Rejected
        assert dialog.overwrite_existing is False

    def test_accept_readonly_suggests_unique_name(self, qtbot, monkeypatch):
        info_calls = []
        monkeypatch.setattr(
            QMessageBox,
            "information",
            lambda *args, **kwargs: info_calls.append((args, kwargs)) or QMessageBox.Ok,
        )

        dialog = SaveProfileDialog(
            None,
            name_exists=lambda name: name == "readonly_custom",
            profile_origin=lambda name: "module" if name == "readonly" else "unknown",
            origin_label=lambda name: "ModuleDefaults",
        )
        qtbot.addWidget(dialog)
        dialog.name_edit.setText("readonly")

        dialog.accept()

        assert dialog.result() == QDialog.Rejected
        assert dialog.name_edit.text().startswith("readonly_custom")
        assert dialog.overwrite_checkbox.isChecked() is False
        assert info_calls, "Expected informational prompt for read-only profile"

    def test_accept_existing_profile_confirm_yes(self, qtbot, monkeypatch):
        monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: QMessageBox.Yes)

        dialog = SaveProfileDialog(
            None,
            current_profile_name="profile_a",
            name_exists=lambda name: name == "profile_a",
            profile_origin=lambda name: "settings" if name == "profile_a" else "unknown",
        )
        qtbot.addWidget(dialog)
        dialog.name_edit.setText("profile_a")

        dialog.accept()

        assert dialog.result() == QDialog.Accepted
        assert dialog.overwrite_existing is True

    def test_accept_existing_profile_confirm_no(self, qtbot, monkeypatch):
        monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: QMessageBox.No)

        dialog = SaveProfileDialog(
            None,
            current_profile_name="profile_a",
            name_exists=lambda name: False,
            profile_origin=lambda name: "settings" if name == "profile_a" else "unknown",
        )
        qtbot.addWidget(dialog)
        dialog.name_edit.setText("profile_a")

        dialog.accept()

        assert dialog.result() == QDialog.Rejected
        assert dialog.name_edit.text().startswith("profile_a_custom")
        assert dialog.overwrite_existing is False
        assert dialog.overwrite_checkbox.isChecked() is False

    def test_overwrite_toggle_sets_and_restores_name(self, qtbot):
        dialog = SaveProfileDialog(
            None, current_name="custom_name", current_profile_name="existing_profile"
        )
        qtbot.addWidget(dialog)

        dialog.overwrite_checkbox.setChecked(True)
        assert dialog.name_edit.text() == "existing_profile"
        dialog.name_edit.setText("existing_profile")
        dialog.overwrite_checkbox.setChecked(False)
        assert dialog.name_edit.text() == "custom_name"


class TestPreviewPanel:
    """Test preview panel scaling behavior."""

    def test_preview_panel_without_pixmap(self, qtbot):
        panel = PreviewPanel("Current", None)
        qtbot.addWidget(panel)
        assert "No preview available" in panel.image_label.text()

    def test_preview_panel_with_pixmap(self, qtbot):
        pixmap = QPixmap(40, 20)
        pixmap.fill(Qt.red)
        panel = PreviewPanel("Current", pixmap)
        qtbot.addWidget(panel)
        assert panel.image_label.pixmap() is not None

    def test_preview_panel_set_pixmap_resets_placeholder(self, qtbot):
        panel = PreviewPanel("Current", None)
        qtbot.addWidget(panel)
        pixmap = QPixmap(30, 30)
        pixmap.fill(Qt.blue)
        panel.setPixmap(pixmap)
        assert panel.image_label.pixmap() is not None
        panel.setPixmap(None)
        assert panel.image_label.pixmap() is None or panel.image_label.pixmap().isNull()
        assert "No preview available" in panel.image_label.text()


class TestProfileInfoAndScreenshots:
    """Tests for profile utilities metadata and screenshot helpers."""

    PNG_BYTES = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAIAAAACUFjqAAAACXBIWXMAAA9hAAAPYQGoP6dpAAAAFUlEQVQYlWP8//8/A27AhEduBEsDAKXjAxHmByO3AAAAAElFTkSuQmCC"
    )

    def _write_manifest(self, settings, count=2):
        settings.beginWriteArray(profile_utils.SETTINGS_KEYS["manifest"], count)
        for i in range(count):
            settings.setArrayIndex(i)
            settings.setValue("object_name", f"widget_{i}")
            settings.setValue("widget_class", "Dummy")
            settings.setValue("closable", True)
            settings.setValue("floatable", True)
            settings.setValue("movable", True)
        settings.endArray()
        settings.sync()

    def test_get_profile_info_runtime_origin(self, temp_profile_dir):
        name = "info_runtime"
        settings = open_runtime_settings(name)
        settings.setValue(profile_utils.SETTINGS_KEYS["created_at"], "2023-01-01T00:00:00Z")
        settings.setValue("profile/author", "Custom")
        set_quick_select(name, True)
        self._write_manifest(settings, count=3)

        info = get_profile_info(name)

        assert info.name == name
        assert info.origin == "settings"
        assert info.is_read_only is False
        assert info.is_quick_select is True
        assert info.widget_count == 3
        assert info.author == "User"
        assert info.runtime_path.endswith(f"{name}.ini")
        assert info.size_kb >= 0

    def test_get_profile_info_baseline_only(self, temp_profile_dir):
        name = "info_baseline"
        settings = open_baseline_settings(name)
        self._write_manifest(settings, count=1)

        runtime_path = runtime_profile_path(name)
        if os.path.exists(runtime_path):
            os.remove(runtime_path)

        info = get_profile_info(name)

        assert info.origin == "settings"
        assert info.baseline_path.endswith(f"{name}.ini")
        assert info.widget_count == 1

    def test_get_profile_info_module_readonly(self, module_profile_factory):
        name = module_profile_factory("info_readonly")
        info = get_profile_info(name)
        assert info.origin == "module"
        assert info.is_read_only is True
        assert info.author == "BEC Widgets"

    def test_get_profile_info_unknown_profile(self):
        name = "nonexistent_profile"
        if os.path.exists(runtime_profile_path(name)):
            os.remove(runtime_profile_path(name))
        if os.path.exists(baseline_profile_path(name)):
            os.remove(baseline_profile_path(name))

        info = get_profile_info(name)

        assert info.origin == "unknown"
        assert info.is_read_only is False
        assert info.widget_count == 0

    def test_load_runtime_profile_screenshot(self, temp_profile_dir):
        name = "runtime_screenshot"
        settings = open_runtime_settings(name)
        settings.setValue(profile_utils.SETTINGS_KEYS["screenshot"], self.PNG_BYTES)
        settings.sync()

        pix = load_runtime_profile_screenshot(name)

        assert pix is not None and not pix.isNull()

    def test_load_baseline_profile_screenshot(self, temp_profile_dir):
        name = "baseline_screenshot"
        settings = open_baseline_settings(name)
        settings.setValue(profile_utils.SETTINGS_KEYS["screenshot"], self.PNG_BYTES)
        settings.sync()

        pix = load_baseline_profile_screenshot(name)

        assert pix is not None and not pix.isNull()

    def test_load_screenshot_from_settings_invalid(self, temp_profile_dir):
        name = "invalid_screenshot"
        settings = open_runtime_settings(name)
        settings.setValue(profile_utils.SETTINGS_KEYS["screenshot"], "not-an-image")
        settings.sync()

        pix = profile_utils._load_screenshot_from_settings(settings)

        assert pix is None

    def test_load_screenshot_from_settings_bytes(self, temp_profile_dir):
        name = "bytes_screenshot"
        settings = open_runtime_settings(name)
        settings.setValue(profile_utils.SETTINGS_KEYS["screenshot"], self.PNG_BYTES)
        settings.sync()

        pix = profile_utils._load_screenshot_from_settings(settings)

        assert pix is not None and not pix.isNull()


class TestWorkSpaceManager:
    """Test workspace manager interactions."""

    @staticmethod
    def _create_profiles(names):
        for name in names:
            settings = open_runtime_settings(name)
            settings.setValue("meta", "value")
            settings.sync()

    def test_render_table_populates_rows(self, qtbot):
        profile_names = ["profile_a", "profile_b"]
        self._create_profiles(profile_names)

        manager = WorkSpaceManager(target_widget=None)
        qtbot.addWidget(manager)

        assert manager.profile_table.rowCount() >= len(profile_names)

    def test_switch_profile_updates_target(self, qtbot, workspace_manager_target):
        name = "profile_switch"
        self._create_profiles([name])
        target = workspace_manager_target()
        manager = WorkSpaceManager(target_widget=target)
        qtbot.addWidget(manager)

        manager.switch_profile(name)

        assert target.load_profile_calls == [name]
        assert target._combo.current_text == name
        assert manager._current_selected_profile() == name

    def test_toggle_quick_select_updates_flag(self, qtbot, workspace_manager_target):
        name = "profile_toggle"
        self._create_profiles([name])
        target = workspace_manager_target()
        manager = WorkSpaceManager(target_widget=target)
        qtbot.addWidget(manager)

        initial = is_quick_select(name)
        manager.toggle_quick_select(name)

        assert is_quick_select(name) is (not initial)
        assert target.refresh_calls >= 1

    def test_action_icons_follow_theme(self, qtbot, workspace_manager_target):
        name = "profile_theme"
        self._create_profiles([name])
        target = workspace_manager_target()
        target._current_profile_name = name
        manager = WorkSpaceManager(target_widget=target)
        qtbot.addWidget(manager)
        manager._select_by_name(name)

        def row_icon_colours():
            for row in range(manager.profile_table.rowCount()):
                if manager.profile_table.item(row, manager.COL_NAME).text() == name:
                    cell = manager.profile_table.cellWidget(row, manager.COL_ACTIONS)
                    return [_icon_colour(b.icon()) for b in cell.findChildren(QToolButton)]
            return None

        light = row_icon_colours()

        apply_theme("dark")

        accents = get_accent_colors()
        play, star, delete = row_icon_colours()
        assert [play, star, delete] != light
        assert play == accents.success.name()
        assert star == _icon_colour(QIcon(material_icon("star")))
        assert delete == accents.emergency.name()
        assert manager._current_selected_profile() == name

    def test_global_experimental_features_flag_persists(self):
        assert is_experimental_features_enabled() is False

        set_experimental_features_enabled(True)

        assert is_experimental_features_enabled() is True
        meta_path = os.path.join(os.environ["BECWIDGETS_PROFILE_DIR"], "_meta.ini")
        assert (
            QSettings(meta_path, QSettings.IniFormat).value(
                SETTINGS_KEYS["experimental_features"], type=bool
            )
            is True
        )

    def test_save_current_as_profile_with_target(self, qtbot, workspace_manager_target):
        name = "profile_save"
        self._create_profiles([name])
        target = workspace_manager_target()
        target._current_profile_name = name
        manager = WorkSpaceManager(target_widget=target)
        qtbot.addWidget(manager)

        manager.save_current_as_profile()

        assert target.save_called is True
        assert manager._current_selected_profile() == name

    def test_delete_profile_removes_files(self, qtbot, workspace_manager_target, monkeypatch):
        name = "profile_delete"
        self._create_profiles([name])
        target = workspace_manager_target()
        target._current_profile_name = name
        manager = WorkSpaceManager(target_widget=target)
        qtbot.addWidget(manager)

        monkeypatch.setattr(QMessageBox, "question", lambda *a, **k: QMessageBox.Yes)

        manager.delete_profile(name)

        assert not os.path.exists(runtime_profile_path(name))
        assert target.refresh_calls >= 1

    def test_delete_readonly_profile_shows_message(
        self, qtbot, workspace_manager_target, module_profile_factory, monkeypatch
    ):
        readonly = module_profile_factory("readonly_delete")
        list_profiles()
        monkeypatch.setattr(
            profile_utils,
            "get_profile_info",
            lambda *a, **k: profile_utils.ProfileInfo(name=readonly, is_read_only=True),
        )
        info_calls = []
        monkeypatch.setattr(
            QMessageBox,
            "information",
            lambda *args, **kwargs: info_calls.append((args, kwargs)) or QMessageBox.Ok,
        )
        manager = WorkSpaceManager(target_widget=workspace_manager_target())
        qtbot.addWidget(manager)

        manager.delete_profile(readonly)

        assert info_calls, "Expected informational prompt for read-only profile"


class TestAdvancedDockAreaRestoreAndDialogs:
    """Additional coverage for restore flows and workspace dialogs."""

    def test_restore_runtime_profile_from_baseline_confirm_true(
        self, advanced_dock_area, monkeypatch
    ):
        profile_name = "profile_restore_true"
        helper = profile_helper(advanced_dock_area)
        helper.open_baseline(profile_name).sync()
        helper.open_runtime(profile_name).sync()
        advanced_dock_area._current_profile_name = profile_name
        advanced_dock_area.isVisible = lambda: False
        pix = QPixmap(8, 8)
        pix.fill(Qt.red)
        monkeypatch.setattr(
            "bec_widgets.widgets.containers.dock_area.dock_area.load_runtime_profile_screenshot",
            lambda name, namespace=None: pix,
        )
        monkeypatch.setattr(
            "bec_widgets.widgets.containers.dock_area.dock_area.load_baseline_profile_screenshot",
            lambda name, namespace=None: pix,
        )
        monkeypatch.setattr(
            "bec_widgets.widgets.containers.dock_area.dock_area.RestoreProfileDialog.confirm",
            lambda *args, **kwargs: True,
        )

        with (
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.restore_runtime_from_baseline"
            ) as mock_restore,
            patch.object(advanced_dock_area, "delete_all") as mock_delete_all,
            patch.object(advanced_dock_area, "load_profile") as mock_load_profile,
        ):
            advanced_dock_area.restore_baseline_profile(show_dialog=True)

        assert mock_restore.call_count == 1
        args, kwargs = mock_restore.call_args
        assert args == (profile_name,)
        assert kwargs.get("namespace") == advanced_dock_area.profile_namespace
        mock_delete_all.assert_called_once()
        mock_load_profile.assert_called_once_with(profile_name)

    def test_restore_runtime_profile_from_baseline_confirm_false(
        self, advanced_dock_area, monkeypatch
    ):
        profile_name = "profile_restore_false"
        helper = profile_helper(advanced_dock_area)
        helper.open_baseline(profile_name).sync()
        helper.open_runtime(profile_name).sync()
        advanced_dock_area._current_profile_name = profile_name
        advanced_dock_area.isVisible = lambda: False
        monkeypatch.setattr(
            "bec_widgets.widgets.containers.dock_area.dock_area.load_runtime_profile_screenshot",
            lambda name, namespace=None: QPixmap(),
        )
        monkeypatch.setattr(
            "bec_widgets.widgets.containers.dock_area.dock_area.load_baseline_profile_screenshot",
            lambda name, namespace=None: QPixmap(),
        )
        monkeypatch.setattr(
            "bec_widgets.widgets.containers.dock_area.dock_area.RestoreProfileDialog.confirm",
            lambda *args, **kwargs: False,
        )

        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.restore_runtime_from_baseline"
        ) as mock_restore:
            advanced_dock_area.restore_baseline_profile(show_dialog=True)

        mock_restore.assert_not_called()

    def test_restore_runtime_profile_from_baseline_without_dialog(self, advanced_dock_area):
        profile_name = "alignment_scan"
        helper = profile_helper(advanced_dock_area)
        helper.open_baseline(profile_name).sync()
        helper.open_runtime(profile_name).sync()

        with (
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.RestoreProfileDialog.confirm"
            ) as mock_confirm,
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.restore_runtime_from_baseline"
            ) as mock_restore,
            patch.object(advanced_dock_area, "delete_all") as mock_delete_all,
            patch.object(advanced_dock_area, "load_profile") as mock_load_profile,
        ):
            advanced_dock_area.restore_baseline_profile(profile_name, show_dialog=False)

        mock_confirm.assert_not_called()
        mock_restore.assert_called_once_with(
            profile_name, namespace=advanced_dock_area.profile_namespace
        )
        mock_delete_all.assert_called_once()
        mock_load_profile.assert_called_once_with(profile_name)

    def test_restore_runtime_profile_from_baseline_no_target(self, advanced_dock_area, monkeypatch):
        advanced_dock_area._current_profile_name = None
        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.RestoreProfileDialog.confirm"
        ) as mock_confirm:
            advanced_dock_area.restore_baseline_profile(show_dialog=True)
        mock_confirm.assert_not_called()

    def test_refresh_workspace_list_with_refresh_profiles(self, advanced_dock_area):
        profile_name = "refresh_profile"
        helper = profile_helper(advanced_dock_area)
        helper.open_runtime(profile_name).sync()
        # Simulate a normal named-profile state (not transient empty startup mode).
        advanced_dock_area._empty_profile_active = False
        advanced_dock_area._current_profile_name = profile_name
        combo = advanced_dock_area.toolbar.components.get_action("workspace_combo").widget
        combo.refresh_profiles = MagicMock()

        advanced_dock_area._refresh_workspace_list()

        combo.refresh_profiles.assert_called_once_with(profile_name)

    def test_refresh_workspace_list_with_empty_workspace_state(self, advanced_dock_area):
        combo = advanced_dock_area.toolbar.components.get_action("workspace_combo").widget
        combo.refresh_profiles = MagicMock()
        advanced_dock_area._current_profile_name = None
        advanced_dock_area._empty_profile_active = True

        advanced_dock_area._refresh_workspace_list()

        combo.refresh_profiles.assert_called_once_with(None, show_empty_profile=True)

    def test_refresh_workspace_list_fallback(self, advanced_dock_area):
        class ComboStub:
            def __init__(self):
                self.items = []
                self.tooltip = ""
                self.block_calls = []
                self.cleared = False
                self.current_index = -1

            def blockSignals(self, value):
                self.block_calls.append(value)

            def clear(self):
                self.items.clear()
                self.cleared = True

            def addItems(self, items):
                self.items.extend(items)

            def findText(self, text):
                try:
                    return self.items.index(text)
                except ValueError:
                    return -1

            def setCurrentIndex(self, idx):
                self.current_index = idx

            def setToolTip(self, text):
                self.tooltip = text

        active = "active_profile"
        quick = "quick_profile"
        helper = profile_helper(advanced_dock_area)
        helper.open_runtime(active).sync()
        helper.open_runtime(quick).sync()
        helper.set_quick_select(quick, True)

        combo_stub = ComboStub()

        class StubAction:
            def __init__(self, widget):
                self.widget = widget

        with patch.object(
            advanced_dock_area.toolbar.components, "get_action", return_value=StubAction(combo_stub)
        ):
            # Simulate a normal named-profile state (not transient empty startup mode).
            advanced_dock_area._empty_profile_active = False
            advanced_dock_area._current_profile_name = active
            advanced_dock_area._refresh_workspace_list()

        assert combo_stub.block_calls == [True, False]
        assert combo_stub.items[0] == active
        assert combo_stub.tooltip == "Active profile is not in quick select"

    def test_show_workspace_manager_creates_dialog(self, qtbot, advanced_dock_area):
        action = advanced_dock_area.toolbar.components.get_action("manage_workspaces").action
        assert not action.isChecked()

        advanced_dock_area._current_profile_name = "manager_profile"
        helper = profile_helper(advanced_dock_area)
        helper.open_runtime("manager_profile").sync()

        advanced_dock_area.show_workspace_manager()

        assert advanced_dock_area.manage_dialog is not None
        assert advanced_dock_area.manage_dialog.isVisible()
        assert action.isChecked()
        assert isinstance(advanced_dock_area.manage_widget, WorkSpaceManager)

        advanced_dock_area.manage_dialog.close()
        qtbot.waitUntil(lambda: advanced_dock_area.manage_dialog is None)
        assert not action.isChecked()

    def test_manage_dialog_closed(self, advanced_dock_area):
        widget_mock = MagicMock()
        dialog_mock = MagicMock()
        advanced_dock_area.manage_widget = widget_mock
        advanced_dock_area.manage_dialog = dialog_mock
        action = advanced_dock_area.toolbar.components.get_action("manage_workspaces").action
        action.setChecked(True)

        advanced_dock_area._manage_dialog_closed()

        widget_mock.close.assert_called_once()
        widget_mock.deleteLater.assert_called_once()
        dialog_mock.deleteLater.assert_called_once()
        assert advanced_dock_area.manage_dialog is None
        assert not action.isChecked()


class TestProfileManagement:
    """Test profile management functionality."""

    def test_profile_path(self, temp_profile_dir):
        """Test profile path generation."""
        path = runtime_profile_path("test_profile")
        expected = os.path.join(temp_profile_dir, "runtime", "test_profile.ini")
        assert path == expected

        baseline_path = baseline_profile_path("test_profile")
        expected_baseline = os.path.join(temp_profile_dir, "baseline", "test_profile.ini")
        assert baseline_path == expected_baseline

    def test_legacy_user_profile_is_mapped_to_runtime(self, temp_profile_dir):
        """Legacy user profiles are copied into the canonical runtime segment."""
        name = "legacy_runtime"
        legacy_dir = os.path.join(temp_profile_dir, "user")
        os.makedirs(legacy_dir, exist_ok=True)
        legacy_path = os.path.join(legacy_dir, f"{name}.ini")
        legacy_settings = QSettings(legacy_path, QSettings.IniFormat)
        legacy_settings.setValue("test/value", "legacy")
        legacy_settings.sync()

        canonical_path = runtime_profile_path(name)
        assert not os.path.exists(canonical_path)

        assert name in list_profiles()

        assert os.path.exists(canonical_path)
        assert open_runtime_settings(name).value("test/value", "", type=str) == "legacy"

    def test_legacy_default_profile_is_mapped_to_baseline(self, temp_profile_dir):
        """Legacy default profiles are copied into the canonical baseline segment."""
        name = "legacy_baseline"
        legacy_dir = os.path.join(temp_profile_dir, "default")
        os.makedirs(legacy_dir, exist_ok=True)
        legacy_path = os.path.join(legacy_dir, f"{name}.ini")
        legacy_settings = QSettings(legacy_path, QSettings.IniFormat)
        legacy_settings.setValue("test/value", "legacy")
        legacy_settings.sync()

        canonical_path = baseline_profile_path(name)
        assert not os.path.exists(canonical_path)

        assert name in list_profiles()

        assert os.path.exists(canonical_path)
        assert open_baseline_settings(name).value("test/value", "", type=str) == "legacy"

    def test_runtime_namespace_fallback_is_materialized(self, temp_profile_dir):
        """Canonical runtime namespace fallback is copied before opening primary settings."""
        name = "runtime_namespace_fallback"
        fallback_settings = open_runtime_settings(name)
        fallback_settings.setValue("test/value", "fallback")
        fallback_settings.sync()

        namespaced_path = runtime_profile_path(name, namespace="beamline")
        assert not os.path.exists(namespaced_path)

        settings = open_runtime_settings(name, namespace="beamline")

        assert os.path.exists(namespaced_path)
        assert settings.value("test/value", "", type=str) == "fallback"

    def test_baseline_namespace_fallback_is_materialized(self, temp_profile_dir):
        """Canonical baseline namespace fallback is copied before opening primary settings."""
        name = "baseline_namespace_fallback"
        fallback_settings = open_baseline_settings(name)
        fallback_settings.setValue("test/value", "fallback")
        fallback_settings.sync()

        namespaced_path = baseline_profile_path(name, namespace="beamline")
        assert not os.path.exists(namespaced_path)

        settings = open_baseline_settings(name, namespace="beamline")

        assert os.path.exists(namespaced_path)
        assert settings.value("test/value", "", type=str) == "fallback"

    def test_canonical_profile_wins_over_legacy_profile(self, temp_profile_dir):
        """Canonical runtime/baseline files are not overwritten by legacy fallback files."""
        name = "canonical_wins"
        runtime_settings = open_runtime_settings(name)
        runtime_settings.setValue("test/value", "canonical-runtime")
        runtime_settings.sync()
        baseline_settings = open_baseline_settings(name)
        baseline_settings.setValue("test/value", "canonical-baseline")
        baseline_settings.sync()

        for segment, value in (("user", "legacy-runtime"), ("default", "legacy-baseline")):
            legacy_dir = os.path.join(temp_profile_dir, segment)
            os.makedirs(legacy_dir, exist_ok=True)
            legacy_settings = QSettings(
                os.path.join(legacy_dir, f"{name}.ini"), QSettings.IniFormat
            )
            legacy_settings.setValue("test/value", value)
            legacy_settings.sync()

        assert name in list_profiles()
        assert open_runtime_settings(name).value("test/value", "", type=str) == "canonical-runtime"
        assert (
            open_baseline_settings(name).value("test/value", "", type=str) == "canonical-baseline"
        )

    def test_list_profiles_empty(self, temp_profile_dir):
        """Test listing profiles when directory is empty."""
        try:
            module_defaults = {
                os.path.splitext(f)[0]
                for f in os.listdir(profile_utils.module_profiles_dir())
                if f.endswith(".ini")
            }
        except FileNotFoundError:
            module_defaults = set()
        profiles = list_profiles()
        assert module_defaults.issubset(set(profiles))

    def test_list_profiles_with_files(self, temp_profile_dir):
        """Test listing profiles with existing files."""
        # Create some test profile files
        profile_names = ["profile1", "profile2", "profile3"]
        for name in profile_names:
            settings = open_runtime_settings(name)
            settings.setValue("test", "value")
            settings.sync()

        profiles = list_profiles()
        for name in profile_names:
            assert name in profiles

    def test_readonly_profile_operations(self, temp_profile_dir, module_profile_factory):
        """Test read-only profile functionality."""
        profile_name = "runtime_profile"

        # Initially should not be read-only
        assert not is_profile_read_only(profile_name)

        # Create a runtime profile and ensure it's writable
        settings = open_runtime_settings(profile_name)
        settings.setValue("test", "value")
        settings.sync()
        assert not is_profile_read_only(profile_name)

        # Verify a bundled module profile is detected as read-only
        readonly_name = module_profile_factory("module_baseline")
        assert is_profile_read_only(readonly_name)

    def test_write_and_read_manifest(self, temp_profile_dir, advanced_dock_area, qtbot):
        """Test writing and reading dock manifest."""
        settings = open_runtime_settings("test_manifest")

        # Create real docks
        advanced_dock_area.new("RingProgressBar")
        advanced_dock_area.new("RingProgressBar")
        advanced_dock_area.new("RingProgressBar")

        # Wait for docks to be created
        qtbot.wait(1000)

        docks = advanced_dock_area.dock_list()

        # Write manifest
        write_manifest(settings, docks)
        settings.sync()

        # Read manifest
        items = read_manifest(settings)

        assert len(items) >= 3
        for item in items:
            assert "object_name" in item
            assert "widget_class" in item
            assert "closable" in item
            assert "floatable" in item
            assert "movable" in item

    def test_restore_preserves_quick_select(self, temp_profile_dir):
        """Ensure restoring keeps the quick select flag when it was enabled."""
        profile_name = "restorable_profile"
        baseline_settings = open_baseline_settings(profile_name)
        baseline_settings.setValue("test", "baseline")
        baseline_settings.sync()

        runtime_settings = open_runtime_settings(profile_name)
        runtime_settings.setValue("test", "runtime")
        runtime_settings.sync()

        set_quick_select(profile_name, True)
        assert is_quick_select(profile_name)

        restore_runtime_from_baseline(profile_name)

        assert is_quick_select(profile_name)


class TestWorkspaceProfileOperations:
    """Test workspace profile save/load/delete operations."""

    def test_empty_startup_profile_creates_transient_unsaved_workspace(self, qtbot, mocked_client):
        widget = BECDockArea(client=mocked_client, startup_profile=None)
        qtbot.addWidget(widget)
        qtbot.waitExposed(widget)
        helper = profile_helper(widget)

        assert widget._empty_profile_active is True
        assert widget._empty_profile_consumed is False
        assert widget._current_profile_name is None
        combo = widget.toolbar.components.get_action("workspace_combo").widget
        assert combo.currentText() == ""

        with patch.object(widget, "_write_snapshot_to_settings") as mock_write:
            widget.prepare_for_shutdown()
        mock_write.assert_not_called()

        helper.open_runtime("real_profile").sync()
        widget.load_profile("real_profile")
        assert widget._empty_profile_active is False
        assert widget._empty_profile_consumed is True
        assert widget._current_profile_name == "real_profile"
        assert combo.currentText() == "real_profile"

    def test_save_profile_readonly_conflict(
        self, advanced_dock_area, temp_profile_dir, module_profile_factory
    ):
        """Test saving profile when read-only profile exists."""
        profile_name = module_profile_factory("readonly_profile")
        new_profile = f"{profile_name}_custom"
        helper = profile_helper(advanced_dock_area)
        target_path = helper.runtime_path(new_profile)
        if os.path.exists(target_path):
            os.remove(target_path)

        class StubDialog:
            def __init__(self, *args, **kwargs):
                self.overwrite_existing = False

            def exec(self):
                return QDialog.Accepted

            def get_profile_name(self):
                return new_profile

            def is_quick_select(self):
                return False

        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.SaveProfileDialog", StubDialog
        ):
            advanced_dock_area.save_profile(profile_name, show_dialog=True)

        assert os.path.exists(target_path)

    def test_load_profile_with_manifest(self, advanced_dock_area, temp_profile_dir, qtbot):
        """Test loading profile with widget manifest."""
        profile_name = "test_load_profile"
        helper = profile_helper(advanced_dock_area)

        # Create a profile with manifest
        settings = helper.open_runtime(profile_name)
        settings.beginWriteArray("manifest/widgets", 1)
        settings.setArrayIndex(0)
        settings.setValue("object_name", "test_widget")
        settings.setValue("widget_class", "RingProgressBar")
        settings.setValue("closable", True)
        settings.setValue("floatable", True)
        settings.setValue("movable", True)
        settings.endArray()
        settings.sync()

        # Load profile
        advanced_dock_area.load_profile(profile_name)

        # Wait for widget to be created
        qtbot.wait(1000)

        # Check widget was created
        widget_map = advanced_dock_area.widget_map()
        assert "test_widget" in widget_map

    @pytest.mark.parametrize(
        "old_class, saved, devices",
        [
            ("PositionerBox", {"device": "samx"}, ["samx"]),
            ("PositionerBox", {"device": ""}, []),
            ("PositionerBox", {"device": "no_such_device"}, []),
            ("PositionerControlLine", {"device": "samy"}, ["samy"]),
            ("PositionerGroup", {"devices_list": "samx samy"}, ["samx", "samy"]),
            ("PositionerGroup", {"devices_list": "samx no_such_device"}, ["samx"]),
        ],
    )
    def test_load_profile_opens_replaced_positioner_boxes_as_grid(
        self, advanced_dock_area, temp_profile_dir, qtbot, old_class, saved, devices
    ):
        """A profile saved with a positioner box of before opens a grid with its device."""
        area = advanced_dock_area
        area.new("PositionerGrid", object_name="PositionerBox")
        area.new("RingProgressBar", object_name="Ring")
        area.save_profile("with_old_box", show_dialog=False)
        settings = profile_helper(area).open_runtime("with_old_box")
        group = next(k for k in settings.allKeys() if k.endswith(".PositionerBox/devices_list"))
        group = group.removesuffix("/devices_list")
        settings.remove(f"{group}/devices_list")
        settings.remove(f"{group}/enable_toolbar")
        settings.setValue(f"{group}/minimumSize", QSize(226, 234))
        for name, value in saved.items():
            settings.setValue(f"{group}/{name}", value)
        items = read_manifest(settings)
        index = next(i for i, d in enumerate(items, 1) if d["object_name"] == "PositionerBox")
        settings.setValue(f"{SETTINGS_KEYS['manifest']}/{index}/widget_class", old_class)
        settings.sync()

        area.load_profile("with_old_box")

        widgets = area.widget_map()
        assert set(widgets) == {"PositionerBox", "Ring"}
        grid = widgets["PositionerBox"]
        assert isinstance(grid, PositionerGrid)
        assert grid.positioners() == devices
        assert grid.enable_toolbar
        assert grid.minimumSize() == QSize(0, 0)

        # saved again, the profile is one of the grid
        area.save_profile("with_old_box", show_dialog=False)
        settings = profile_helper(area).open_runtime("with_old_box")
        assert "PositionerGrid" in {d["widget_class"] for d in read_manifest(settings)}
        area.load_profile("with_old_box")
        assert area.widget_map()["PositionerBox"].positioners() == devices

    def test_load_profile_default_does_not_restore_baseline(self, advanced_dock_area):
        """Regular profile loading should not restore the runtime copy."""
        profile_name = "load_without_baseline_restore"
        helper = profile_helper(advanced_dock_area)
        helper.open_runtime(profile_name).sync()

        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.restore_runtime_from_baseline"
        ) as mock_restore:
            advanced_dock_area.load_profile(profile_name)

        mock_restore.assert_not_called()
        assert advanced_dock_area._current_profile_name == profile_name

    def test_load_profile_restores_baseline_without_dialog(self, advanced_dock_area):
        """CLI loading can restore the runtime copy from baseline without confirmation."""
        profile_name = "alignment_scan"
        helper = profile_helper(advanced_dock_area)
        helper.open_baseline(profile_name).sync()
        helper.open_runtime(profile_name).sync()

        with (
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.RestoreProfileDialog.confirm"
            ) as mock_confirm,
            patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.restore_runtime_from_baseline"
            ) as mock_restore,
        ):
            advanced_dock_area.load_profile(profile_name, restore_baseline=True)

        mock_confirm.assert_not_called()
        mock_restore.assert_called_once_with(
            profile_name, namespace=advanced_dock_area.profile_namespace
        )
        assert advanced_dock_area._current_profile_name == profile_name

    def test_load_profile_materializes_runtime_namespace_fallback(self, advanced_dock_area):
        """Loading a runtime fallback copies it into the active namespace before opening."""
        profile_name = "load_runtime_namespace_fallback"
        helper = profile_helper(advanced_dock_area)
        fallback_settings = open_runtime_settings(profile_name)
        fallback_settings.setValue("test/value", "fallback")
        fallback_settings.sync()

        namespaced_path = helper.runtime_path(profile_name)
        assert not os.path.exists(namespaced_path)

        advanced_dock_area.load_profile(profile_name)

        assert os.path.exists(namespaced_path)
        assert (
            QSettings(namespaced_path, QSettings.IniFormat).value("test/value", "", type=str)
            == "fallback"
        )
        assert advanced_dock_area._current_profile_name == profile_name

    def test_load_profile_materializes_baseline_namespace_fallback(self, advanced_dock_area):
        """Loading a baseline fallback copies it into the active namespace before opening."""
        profile_name = "load_baseline_namespace_fallback"
        helper = profile_helper(advanced_dock_area)
        fallback_settings = open_baseline_settings(profile_name)
        fallback_settings.setValue("test/value", "fallback")
        fallback_settings.sync()

        namespaced_path = helper.baseline_path(profile_name)
        assert not os.path.exists(namespaced_path)

        advanced_dock_area.load_profile(profile_name)

        assert os.path.exists(namespaced_path)
        assert (
            QSettings(namespaced_path, QSettings.IniFormat).value("test/value", "", type=str)
            == "fallback"
        )
        assert advanced_dock_area._current_profile_name == profile_name

    def test_save_as_skips_autosave_source_profile(
        self, advanced_dock_area, temp_profile_dir, qtbot
    ):
        """Saving a new profile avoids overwriting the source profile during the switch."""
        source_profile = "autosave_source"
        new_profile = "autosave_new"
        helper = profile_helper(advanced_dock_area)

        settings = helper.open_runtime(source_profile)
        settings.beginWriteArray("manifest/widgets", 1)
        settings.setArrayIndex(0)
        settings.setValue("object_name", "source_widget")
        settings.setValue("widget_class", "RingProgressBar")
        settings.setValue("closable", True)
        settings.setValue("floatable", True)
        settings.setValue("movable", True)
        settings.endArray()
        settings.sync()

        advanced_dock_area.load_profile(source_profile)
        qtbot.wait(500)
        advanced_dock_area.new("RingProgressBar")
        qtbot.wait(500)

        class StubDialog:
            def __init__(self, *args, **kwargs):
                self.overwrite_existing = False

            def exec(self):
                return QDialog.Accepted

            def get_profile_name(self):
                return new_profile

            def is_quick_select(self):
                return False

        with patch(
            "bec_widgets.widgets.containers.dock_area.dock_area.SaveProfileDialog", StubDialog
        ):
            widgets_before_save = list(advanced_dock_area.widget_list())
            with patch.object(advanced_dock_area, "load_profile") as mock_load_profile:
                advanced_dock_area.save_profile(show_dialog=True)
                qtbot.wait(100)
                mock_load_profile.assert_not_called()

        qtbot.wait(500)
        assert list(advanced_dock_area.widget_list()) == widgets_before_save
        source_manifest = read_manifest(helper.open_runtime(source_profile))
        new_manifest = read_manifest(helper.open_runtime(new_profile))

        assert len(source_manifest) == 1
        assert len(new_manifest) == 2

    def test_switch_autosaves_previous_profile(self, advanced_dock_area, temp_profile_dir, qtbot):
        """Regular profile switches should persist the outgoing layout."""
        profile_a = "autosave_keep"
        profile_b = "autosave_target"
        helper = profile_helper(advanced_dock_area)

        for profile in (profile_a, profile_b):
            settings = helper.open_runtime(profile)
            settings.beginWriteArray("manifest/widgets", 1)
            settings.setArrayIndex(0)
            settings.setValue("object_name", f"{profile}_widget")
            settings.setValue("widget_class", "RingProgressBar")
            settings.setValue("closable", True)
            settings.setValue("floatable", True)
            settings.setValue("movable", True)
            settings.endArray()
            settings.sync()

        advanced_dock_area.load_profile(profile_a)
        qtbot.wait(500)
        advanced_dock_area.new("RingProgressBar")
        qtbot.wait(500)

        advanced_dock_area.load_profile(profile_b)
        qtbot.wait(500)

        manifest_a = read_manifest(helper.open_runtime(profile_a))
        assert len(manifest_a) == 2

    def test_delete_profile_readonly(
        self, advanced_dock_area, temp_profile_dir, module_profile_factory
    ):
        """Test deleting bundled profile removes only the writable copy."""
        profile_name = module_profile_factory("readonly_profile")
        helper = profile_helper(advanced_dock_area)
        helper.list_profiles()  # ensure baseline and runtime copies are materialized
        helper.open_baseline(profile_name).sync()
        settings = helper.open_runtime(profile_name)
        settings.setValue("test", "value")
        settings.sync()
        runtime_path = helper.runtime_path(profile_name)
        baseline_path = helper.baseline_path(profile_name)
        assert os.path.exists(runtime_path)
        assert os.path.exists(baseline_path)

        with patch.object(advanced_dock_area.toolbar.components, "get_action") as mock_get_action:
            mock_combo = MagicMock()
            mock_combo.currentText.return_value = profile_name
            mock_get_action.return_value.widget = mock_combo

            with (
                patch(
                    "bec_widgets.widgets.containers.dock_area.dock_area.QMessageBox.question",
                    return_value=QMessageBox.Yes,
                ) as mock_question,
                patch(
                    "bec_widgets.widgets.containers.dock_area.dock_area.QMessageBox.information",
                    return_value=None,
                ) as mock_info,
            ):
                advanced_dock_area.delete_profile(show_dialog=True)

                mock_question.assert_not_called()
                mock_info.assert_called_once()
                # Read-only profile should remain intact (runtime + baseline copies)
                assert os.path.exists(runtime_path)
                assert os.path.exists(baseline_path)

    def test_delete_profile_success(self, advanced_dock_area, temp_profile_dir):
        """Test successful profile deletion."""
        profile_name = "deletable_profile"
        helper = profile_helper(advanced_dock_area)

        # Create regular profile
        settings = helper.open_runtime(profile_name)
        settings.setValue("test", "value")
        settings.sync()
        runtime_path = helper.runtime_path(profile_name)
        assert os.path.exists(runtime_path)

        with patch.object(advanced_dock_area.toolbar.components, "get_action") as mock_get_action:
            mock_combo = MagicMock()
            mock_combo.currentText.return_value = profile_name
            mock_get_action.return_value.widget = mock_combo

            with patch(
                "bec_widgets.widgets.containers.dock_area.dock_area.QMessageBox.question"
            ) as mock_question:
                mock_question.return_value = QMessageBox.Yes

                with patch.object(advanced_dock_area, "_refresh_workspace_list") as mock_refresh:
                    advanced_dock_area.delete_profile(show_dialog=True)

                    mock_question.assert_called_once()
                    mock_refresh.assert_called_once()
                    # Profile should be deleted
                    assert not os.path.exists(runtime_path)

    def test_delete_profile_cli_usage(self, advanced_dock_area, temp_profile_dir):
        """Test delete_profile with explicit name (CLI usage - no dialog by default)."""
        profile_name = "cli_deletable_profile"
        helper = profile_helper(advanced_dock_area)

        # Create regular profile
        settings = helper.open_runtime(profile_name)
        settings.setValue("test", "value")
        settings.sync()
        runtime_path = helper.runtime_path(profile_name)
        assert os.path.exists(runtime_path)

        # Delete without dialog (CLI usage - default behavior)
        result = advanced_dock_area.delete_profile(profile_name)

        assert result is True
        assert not os.path.exists(runtime_path)

    def test_refresh_workspace_list(self, advanced_dock_area, temp_profile_dir):
        """Test refreshing workspace list."""
        # Create some profiles
        helper = profile_helper(advanced_dock_area)
        for name in ["profile1", "profile2"]:
            settings = helper.open_runtime(name)
            settings.setValue("test", "value")
            settings.sync()

        with patch.object(advanced_dock_area.toolbar.components, "get_action") as mock_get_action:
            mock_combo = MagicMock()
            mock_combo.refresh_profiles = MagicMock()
            mock_get_action.return_value.widget = mock_combo

            advanced_dock_area._refresh_workspace_list()

            mock_combo.refresh_profiles.assert_called_once()


class TestCleanupAndMisc:
    """Test cleanup and miscellaneous functionality."""

    def test_delete_dock(self, advanced_dock_area, qtbot):
        """Test _delete_dock functionality."""
        from bec_widgets.widgets.utility.visual.dark_mode_button.dark_mode_button import (
            DarkModeButton,
        )

        # Create a real widget and dock
        widget = DarkModeButton(parent=advanced_dock_area)
        widget.setObjectName("test_widget")

        dock = advanced_dock_area._make_dock(widget, closable=True, floatable=True, movable=True)

        initial_count = len(advanced_dock_area.dock_list())

        # Delete the dock
        advanced_dock_area._delete_dock(dock)

        # Wait for deletion to complete
        qtbot.wait(200)

        # Verify dock was removed
        assert len(advanced_dock_area.dock_list()) == initial_count - 1

    def test_make_dock(self, advanced_dock_area):
        """Test _make_dock functionality."""
        from bec_widgets.widgets.utility.visual.dark_mode_button.dark_mode_button import (
            DarkModeButton,
        )

        # Create a real widget
        widget = DarkModeButton(parent=advanced_dock_area)
        widget.setObjectName("test_widget")

        initial_count = len(advanced_dock_area.dock_list())

        # Create dock
        dock = advanced_dock_area._make_dock(widget, closable=True, floatable=True, movable=True)

        # Verify dock was created
        assert dock is not None
        assert len(advanced_dock_area.dock_list()) == initial_count + 1
        assert dock.widget() == widget

    def test_install_dock_settings_action(self, advanced_dock_area):
        """Test _install_dock_settings_action functionality."""
        from bec_widgets.widgets.utility.visual.dark_mode_button.dark_mode_button import (
            DarkModeButton,
        )

        # Create real widget and dock
        widget = DarkModeButton(parent=advanced_dock_area)
        widget.setObjectName("test_widget")

        with patch.object(advanced_dock_area, "_open_dock_settings_dialog") as mock_open_dialog:
            dock = advanced_dock_area._make_dock(
                widget, closable=True, floatable=True, movable=True
            )

            # Verify dock has settings action
            assert hasattr(dock, "setting_action")
            assert dock.setting_action is not None
            assert dock.setting_action.toolTip() == "Dock settings"

            dock.setting_action.trigger()
            mock_open_dialog.assert_called_once_with(dock, widget)


class TestModeSwitching:
    """Test mode switching functionality."""

    def test_mode_property_setter_valid_modes(self, advanced_dock_area):
        """Test setting valid modes."""
        valid_modes = ["plot", "device", "utils", "creator", "user"]

        for mode in valid_modes:
            advanced_dock_area.mode = mode
            assert advanced_dock_area.mode == mode

    def test_mode_changed_signal_emission(self, advanced_dock_area, qtbot):
        """Test that mode_changed signal is emitted when mode changes."""
        # Set up signal spy
        with qtbot.waitSignal(advanced_dock_area.mode_changed, timeout=1000) as blocker:
            advanced_dock_area.mode = "plot"

        # Check signal was emitted with correct argument
        assert blocker.args == ["plot"]


class TestToolbarModeBundles:
    """Test toolbar bundle creation and visibility for different modes."""

    def test_flat_bundles_created(self, advanced_dock_area):
        """Test that flat bundles are created during toolbar setup."""
        # Check that flat bundles exist
        assert "flat_plots" in advanced_dock_area.toolbar.bundles
        assert "flat_devices" in advanced_dock_area.toolbar.bundles
        assert "flat_utils" in advanced_dock_area.toolbar.bundles

    def test_plot_mode_toolbar_visibility(self, advanced_dock_area):
        """Test toolbar bundle visibility in plot mode."""
        advanced_dock_area.mode = "plot"

        # Should show only flat_plots bundle (and essential bundles in real implementation)
        shown_bundles = advanced_dock_area.toolbar.shown_bundles
        assert "flat_plots" in shown_bundles

        # Should not show other flat bundles
        assert "flat_devices" not in shown_bundles
        assert "flat_utils" not in shown_bundles

        # Should not show menu bundles
        assert "menu_plots" not in shown_bundles
        assert "menu_devices" not in shown_bundles
        assert "menu_utils" not in shown_bundles

    def test_device_mode_toolbar_visibility(self, advanced_dock_area):
        """Test toolbar bundle visibility in device mode."""
        advanced_dock_area.mode = "device"

        shown_bundles = advanced_dock_area.toolbar.shown_bundles
        assert "flat_devices" in shown_bundles

        # Should not show other flat bundles
        assert "flat_plots" not in shown_bundles
        assert "flat_utils" not in shown_bundles

    def test_utils_mode_toolbar_visibility(self, advanced_dock_area):
        """Test toolbar bundle visibility in utils mode."""
        advanced_dock_area.mode = "utils"

        shown_bundles = advanced_dock_area.toolbar.shown_bundles
        assert "flat_utils" in shown_bundles

        # Should not show other flat bundles
        assert "flat_plots" not in shown_bundles
        assert "flat_devices" not in shown_bundles

    def test_developer_mode_toolbar_visibility(self, advanced_dock_area):
        """Test toolbar bundle visibility in developer mode."""
        advanced_dock_area.mode = "creator"

        shown_bundles = advanced_dock_area.toolbar.shown_bundles

        # Should show menu bundles
        assert "menu_plots" in shown_bundles
        assert "menu_devices" in shown_bundles
        assert "menu_utils" in shown_bundles

        # Should show essential bundles
        assert "spacer_bundle" in shown_bundles
        assert "workspace" in shown_bundles
        assert "dock_actions" in shown_bundles

    def test_user_mode_toolbar_visibility(self, advanced_dock_area):
        """Test toolbar bundle visibility in user mode."""
        advanced_dock_area.mode = "user"

        shown_bundles = advanced_dock_area.toolbar.shown_bundles

        # Should show only essential bundles
        assert "spacer_bundle" in shown_bundles
        assert "workspace" in shown_bundles
        assert "dock_actions" in shown_bundles

        # Should not show any widget creation bundles
        assert "menu_plots" not in shown_bundles
        assert "menu_devices" not in shown_bundles
        assert "menu_utils" not in shown_bundles
        assert "flat_plots" not in shown_bundles
        assert "flat_devices" not in shown_bundles
        assert "flat_utils" not in shown_bundles


class TestFlatToolbarActions:
    """Test flat toolbar actions functionality."""

    def test_flat_plot_actions_created(self, advanced_dock_area):
        """Test that flat plot actions are created."""
        plot_actions = [
            "flat_waveform",
            "flat_scatter_waveform",
            "flat_multi_waveform",
            "flat_image",
            "flat_motor_map",
            "flat_heatmap",
        ]

        for action_name in plot_actions:
            assert advanced_dock_area.toolbar.components.exists(action_name)

    def test_flat_device_actions_created(self, advanced_dock_area):
        """Test that flat device actions are created."""
        device_actions = ["flat_scan_control", "flat_positioner_grid"]

        for action_name in device_actions:
            assert advanced_dock_area.toolbar.components.exists(action_name)

    def test_flat_utils_actions_created(self, advanced_dock_area):
        """Test that flat utils actions are created."""
        utils_actions = [
            "flat_queue",
            "flat_status",
            "flat_progress_bar",
            "flat_scan_progress_bar",
            "flat_terminal",
            "flat_bec_shell",
            "flat_sbb_monitor",
            "flat_beamline_state_manager",
        ]

        for action_name in utils_actions:
            assert advanced_dock_area.toolbar.components.exists(action_name)

    def test_flat_plot_actions_trigger_widget_creation(self, advanced_dock_area):
        """Test flat plot actions trigger widget creation."""
        plot_action_mapping = {
            "flat_waveform": "Waveform",
            "flat_scatter_waveform": "ScatterWaveform",
            "flat_multi_waveform": "MultiWaveform",
            "flat_image": "Image",
            "flat_motor_map": "MotorMap",
            "flat_heatmap": "Heatmap",
        }

        for action_name, widget_type in plot_action_mapping.items():
            with patch.object(advanced_dock_area, "new") as mock_new:
                action = advanced_dock_area.toolbar.components.get_action(action_name).action
                action.trigger()
                mock_new.assert_called_once_with(widget_type)

    def test_flat_device_actions_trigger_widget_creation(self, advanced_dock_area):
        """Test flat device actions trigger widget creation."""
        device_action_mapping = {
            "flat_scan_control": "ScanControl",
            "flat_positioner_grid": "PositionerGrid",
        }

        for action_name, widget_type in device_action_mapping.items():
            with patch.object(advanced_dock_area, "new") as mock_new:
                action = advanced_dock_area.toolbar.components.get_action(action_name).action
                action.trigger()
                mock_new.assert_called_once_with(widget_type)

    def test_flat_utils_actions_trigger_widget_creation(self, advanced_dock_area):
        """Test flat utils actions trigger widget creation."""
        utils_action_mapping = {
            "flat_queue": "BECQueue",
            "flat_status": "BECStatusBox",
            "flat_progress_bar": "RingProgressBar",
            "flat_scan_progress_bar": "ScanProgressBar",
            "flat_terminal": "BecConsole",
            "flat_bec_shell": "BECShell",
            "flat_sbb_monitor": "SBBMonitor",
            "flat_beamline_state_manager": "BeamlineStateManager",
        }

        for action_name, widget_type in utils_action_mapping.items():
            with patch.object(advanced_dock_area, "new") as mock_new:
                action = advanced_dock_area.toolbar.components.get_action(action_name).action

                # Skip log_panel as it's disabled
                if action_name == "flat_log_panel":
                    assert not action.isEnabled()
                    continue

                action.trigger()
                mock_new.assert_called_once_with(widget_type)


class TestModeTransitions:
    """Test mode transitions and state consistency."""

    def test_mode_transition_sequence(self, advanced_dock_area, qtbot):
        """Test sequence of mode transitions."""
        modes = ["plot", "device", "utils", "creator", "user"]

        for mode in modes:
            with qtbot.waitSignal(advanced_dock_area.mode_changed, timeout=1000) as blocker:
                advanced_dock_area.mode = mode

            assert advanced_dock_area.mode == mode
            assert blocker.args == [mode]

    def test_mode_consistency_after_multiple_changes(self, advanced_dock_area):
        """Test mode consistency after multiple rapid changes."""
        # Rapidly change modes
        advanced_dock_area.mode = "plot"
        advanced_dock_area.mode = "device"
        advanced_dock_area.mode = "utils"
        advanced_dock_area.mode = "creator"
        advanced_dock_area.mode = "user"

        # Final state should be consistent
        assert advanced_dock_area.mode == "user"

        # Toolbar should show correct bundles for user mode
        shown_bundles = advanced_dock_area.toolbar.shown_bundles
        assert "spacer_bundle" in shown_bundles
        assert "workspace" in shown_bundles
        assert "dock_actions" in shown_bundles

    def test_toolbar_refresh_on_mode_change(self, advanced_dock_area):
        """Test that toolbar is properly refreshed when mode changes."""
        initial_bundles = set(advanced_dock_area.toolbar.shown_bundles)

        # Change to a different mode
        advanced_dock_area.mode = "plot"
        plot_bundles = set(advanced_dock_area.toolbar.shown_bundles)

        # Bundles should be different
        assert initial_bundles != plot_bundles
        assert "flat_plots" in plot_bundles

    def test_mode_switching_preserves_existing_docks(self, advanced_dock_area, qtbot):
        """Test that mode switching doesn't affect existing docked widgets."""
        # Create some widgets
        advanced_dock_area.new("RingProgressBar")
        advanced_dock_area.new("RingProgressBar")
        qtbot.wait(200)

        initial_dock_count = len(advanced_dock_area.dock_list())
        initial_widget_count = len(advanced_dock_area.widget_list())

        # Switch modes
        advanced_dock_area.mode = "plot"
        advanced_dock_area.mode = "device"
        advanced_dock_area.mode = "user"

        # Dock and widget counts should remain the same
        assert len(advanced_dock_area.dock_list()) == initial_dock_count
        assert len(advanced_dock_area.widget_list()) == initial_widget_count


class TestModeProperty:
    """Test mode property getter and setter behavior."""

    def test_mode_property_getter(self, advanced_dock_area):
        """Test mode property getter returns correct value."""
        # Set internal mode directly and test getter
        advanced_dock_area._mode = "plot"
        assert advanced_dock_area.mode == "plot"

        advanced_dock_area._mode = "device"
        assert advanced_dock_area.mode == "device"

    def test_mode_property_setter_updates_internal_state(self, advanced_dock_area):
        """Test mode property setter updates internal state."""
        advanced_dock_area.mode = "plot"
        assert advanced_dock_area._mode == "plot"

        advanced_dock_area.mode = "utils"
        assert advanced_dock_area._mode == "utils"

    def test_mode_property_setter_triggers_toolbar_update(self, advanced_dock_area):
        """Test mode property setter triggers toolbar update."""
        with patch.object(advanced_dock_area.toolbar, "show_bundles") as mock_show_bundles:
            advanced_dock_area.mode = "plot"
            mock_show_bundles.assert_called_once()

    def test_multiple_mode_changes(self, advanced_dock_area, qtbot):
        """Test multiple rapid mode changes."""
        modes = ["plot", "device", "utils", "creator", "user"]

        for i, mode in enumerate(modes):
            with qtbot.waitSignal(advanced_dock_area.mode_changed, timeout=1000) as blocker:
                advanced_dock_area.mode = mode

            assert advanced_dock_area.mode == mode
            assert blocker.args == [mode]


def test_dock_manager_stays_on_theme_stylesheet_after_theme_switch(advanced_dock_area, qapp):
    """CDockManager restores its built-in stylesheet on palette changes; the theme must win."""
    from bec_widgets.utils.colors import apply_theme

    apply_theme("light")
    qapp.processEvents()
    assert advanced_dock_area.dock_manager.styleSheet() == ""
    apply_theme("dark")
    qapp.processEvents()
    assert advanced_dock_area.dock_manager.styleSheet() == ""
