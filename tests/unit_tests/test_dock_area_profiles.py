# pylint: disable=missing-function-docstring, missing-module-docstring, unused-import
# pylint: disable=redefined-outer-name, protected-access
from pathlib import Path

import pytest
from qtpy.QtCore import QDateTime, Qt
from qtpy.QtGui import QPixmap
from qtpy.QtWidgets import QDialog

from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.utils.colors import apply_theme
from bec_widgets.widgets.containers.dock_area import profile_trash, profile_utils
from bec_widgets.widgets.containers.dock_area.dock_area import PREVIEW_WIDTH, BECDockArea
from bec_widgets.widgets.containers.dock_area.profile_trash import (
    KEEP_DAYS,
    list_trashed_profiles,
    purge_trash,
    restore_trashed_profile,
    trash_profile,
)
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    SETTINGS_KEYS,
    baseline_saved_at,
    copy_profile_files,
    get_last_profile,
    get_profile_info,
    is_quick_select,
    list_profiles,
    load_baseline_profile_screenshot,
    open_baseline_settings,
    open_runtime_settings,
    read_manifest,
    rename_profile_files,
    set_last_profile,
    set_profile_notes,
    set_quick_select,
    unique_profile_name,
)
from bec_widgets.widgets.containers.dock_area.settings.dialogs import (
    RestoreProfileDialog,
    SaveProfileDialog,
)
from bec_widgets.widgets.containers.dock_area.settings.profile_names import (
    MAX_NAME_LENGTH,
    check_profile_name,
)
from bec_widgets.widgets.containers.dock_area.settings.profile_ui import (
    HintLine,
    PreviewPanel,
    absolute_time,
    relative_time,
)
from bec_widgets.widgets.containers.dock_area.settings.workspace_manager import WorkSpaceManager
from bec_widgets.widgets.progress.stage_bar import Tone

NAMESPACE = "bl"
WIDGET = "RingProgressBar"


@pytest.fixture(autouse=True)
def profile_root(tmp_path, monkeypatch):
    """Keep the profiles of a test in its own folder."""
    root = tmp_path / "profiles_root"
    root.mkdir()
    monkeypatch.setenv("BECWIDGETS_PROFILE_DIR", str(root))
    return root


@pytest.fixture
def read_only_profile(tmp_path, monkeypatch):
    """A profile that is shipped with BEC Widgets."""
    folder = tmp_path / "module_profiles"
    folder.mkdir()
    (folder / "shipped.ini").write_text("[profile]\n")
    monkeypatch.setattr(profile_utils, "module_profiles_dir", lambda: str(folder))
    monkeypatch.setattr(profile_utils, "plugin_profiles_dir", lambda: None)
    return "shipped"


@pytest.fixture
def area(qtbot, mocked_client):
    widget = BECDockArea(client=mocked_client, profile_namespace=NAMESPACE, startup_profile=None)
    qtbot.addWidget(widget)
    widget.show()
    qtbot.waitExposed(widget)
    return widget


@pytest.fixture
def manager(qtbot, area):
    """The profile window for a dock area with the profiles "first" and "second" (loaded)."""
    area.save_profile("first")
    area.new(WIDGET)
    area.save_profile("second")
    widget = WorkSpaceManager(target_widget=area)
    qtbot.addWidget(widget)
    return widget


def create_profile(name: str, namespace: str | None = NAMESPACE, mark: str = "") -> None:
    for open_settings in (open_runtime_settings, open_baseline_settings):
        settings = open_settings(name, namespace)
        settings.setValue("test/mark", mark or name)
        settings.sync()


def mark_of(name: str, namespace: str | None = NAMESPACE) -> str:
    return open_runtime_settings(name, namespace).value("test/mark")


def answer_dialog(monkeypatch, name: str) -> None:
    """Type a name into the dialog and confirm it."""

    def fake_exec(dialog):
        dialog.name_edit.setText(name)
        dialog.save_btn.click()
        return dialog.result()

    monkeypatch.setattr(SaveProfileDialog, "exec", fake_exec)


def listed_names(manager: WorkSpaceManager) -> list[str]:
    return [entry.name for entry in manager._entries.values()]


################################################################################
# Files
################################################################################


def test_deleted_profile_can_be_put_back(profile_root):
    create_profile("old")
    set_last_profile("old", NAMESPACE)
    set_last_profile("old", NAMESPACE, instance="left")

    entry = trash_profile("old", NAMESPACE)

    assert "old" not in list_profiles(NAMESPACE)
    assert get_last_profile(NAMESPACE) is None
    assert get_last_profile(NAMESPACE, instance="left") is None
    assert [e.name for e in list_trashed_profiles(NAMESPACE)] == ["old"]

    assert restore_trashed_profile(entry.token, NAMESPACE) == "old"

    assert mark_of("old") == "old"
    assert baseline_saved_at("old", NAMESPACE)
    assert not list_trashed_profiles(NAMESPACE)
    with pytest.raises(FileNotFoundError):
        restore_trashed_profile(entry.token, NAMESPACE)


def test_deleted_profile_does_not_come_back_from_fallback_files(profile_root):
    create_profile("shared", namespace=None)
    assert "shared" in list_profiles(NAMESPACE)

    trash_profile("shared", NAMESPACE)

    assert "shared" not in list_profiles(NAMESPACE)
    assert "shared" not in list_profiles(None)


def test_restored_profile_gets_a_free_name(profile_root):
    create_profile("scan", mark="before")
    entry = trash_profile("scan", NAMESPACE)
    create_profile("scan", mark="after")

    assert restore_trashed_profile(entry.token, NAMESPACE) == "scan_restored"

    assert mark_of("scan") == "after"
    assert mark_of("scan_restored") == "before"


def test_trash_forgets_old_profiles(profile_root, monkeypatch):
    long_ago = QDateTime.currentDateTimeUtc().addDays(-KEEP_DAYS - 1)
    create_profile("ancient")
    with monkeypatch.context() as patch:
        patch.setattr(
            profile_trash, "now_iso_utc", lambda: long_ago.toString("yyyy-MM-ddTHH:mm:ssZ")
        )
        trash_profile("ancient", NAMESPACE)
    create_profile("recent")
    trash_profile("recent", NAMESPACE)

    purge_trash(NAMESPACE)

    assert [e.name for e in list_trashed_profiles(NAMESPACE)] == ["recent"]
    assert len(list((profile_root / "_trash" / NAMESPACE).iterdir())) == 1


def test_unreadable_trash_entry_is_skipped(profile_root):
    folder = profile_root / "_trash" / NAMESPACE / "broken"
    folder.mkdir(parents=True)
    (folder / "trash.json").write_text("{")
    assert not list_trashed_profiles(NAMESPACE)


def test_read_only_profile_is_neither_deleted_nor_renamed(read_only_profile):
    list_profiles(NAMESPACE)
    assert trash_profile(read_only_profile, NAMESPACE) is None
    with pytest.raises(ValueError, match="read-only"):
        rename_profile_files(read_only_profile, "mine", NAMESPACE)
    assert read_only_profile in list_profiles(NAMESPACE)


def test_rename_moves_all_files_and_the_last_profile(profile_root):
    create_profile("before", namespace=None)
    set_last_profile("before", NAMESPACE, instance="left")

    rename_profile_files("before", "after", NAMESPACE)

    assert list_profiles(NAMESPACE) == ["after"]
    assert mark_of("after") == "before"
    assert not [path for path in Path(profile_root).rglob("*.ini") if path.stem == "before"]
    assert get_last_profile(NAMESPACE, instance="left") == "after"


def test_rename_and_copy_refuse_a_taken_name(profile_root):
    create_profile("one")
    create_profile("two")
    for action in (rename_profile_files, copy_profile_files):
        with pytest.raises(ValueError, match="already exists"):
            action("one", "two", NAMESPACE)
        with pytest.raises(ValueError, match="does not exist"):
            action("missing", "three", NAMESPACE)
    assert mark_of("two") == "two"


def test_copy_of_a_read_only_profile_is_writable(read_only_profile):
    list_profiles(NAMESPACE)
    copy_profile_files(read_only_profile, "mine", NAMESPACE)
    info = get_profile_info("mine", NAMESPACE)
    assert not info.is_read_only
    assert info.is_quick_select
    assert baseline_saved_at("mine", NAMESPACE)


def test_reverting_keeps_description_and_toolbar_choice(profile_root):
    create_profile("scan")
    open_baseline_settings("scan", NAMESPACE).setValue(SETTINGS_KEYS["is_quick_select"], True)
    set_quick_select("scan", False, NAMESPACE)
    set_profile_notes("scan", "Sample alignment", NAMESPACE)

    profile_utils.restore_runtime_from_baseline("scan", NAMESPACE)

    assert get_profile_info("scan", NAMESPACE).notes == "Sample alignment"
    assert not is_quick_select("scan", NAMESPACE)
    set_profile_notes("scan", "", NAMESPACE)
    assert get_profile_info("scan", NAMESPACE).notes == ""


def test_unique_profile_name(profile_root):
    assert unique_profile_name("scan", "copy", NAMESPACE) == "scan_copy"
    create_profile("scan_copy")
    assert unique_profile_name("scan", "copy", NAMESPACE) == "scan_copy_2"


################################################################################
# Names
################################################################################


@pytest.mark.parametrize(
    "name, message",
    [
        ("  ", "Enter a name"),
        ("a/b", "cannot contain /"),
        (".hidden", "start with a dot"),
        ("x" * (MAX_NAME_LENGTH + 1), "characters"),
    ],
)
def test_unusable_names_are_explained(name, message):
    check = check_profile_name(name, "save", namespace=NAMESPACE)
    assert not check.ok
    assert message in check.message


def test_name_check_tells_what_happens(profile_root):
    create_profile("taken")

    new = check_profile_name("new", "save", namespace=NAMESPACE)
    update = check_profile_name("taken", "save", namespace=NAMESPACE, current="taken")
    replace = check_profile_name("taken", "save", namespace=NAMESPACE, current="other")
    same = check_profile_name("taken", "rename", namespace=NAMESPACE, original="taken")

    assert new.ok and not new.replaces and new.confirm_text == "Save"
    assert update.ok and not update.replaces and "Updates" in update.message
    assert replace.ok and replace.replaces and replace.confirm_text == "Replace"
    assert replace.tone == Tone.WARN
    assert not same.ok


def test_name_of_a_read_only_profile_gets_a_suggestion(read_only_profile):
    check = check_profile_name(read_only_profile, "save", namespace=NAMESPACE)
    assert not check.ok
    assert check.suggestion == f"{read_only_profile}_custom"


def test_changing_only_the_case_is_no_conflict(profile_root, monkeypatch):
    create_profile("scan")
    # A file system that ignores case finds the same files under both names
    monkeypatch.setattr(
        "bec_widgets.widgets.containers.dock_area.settings.profile_names.profile_origin",
        lambda name, _namespace: "settings" if name.lower() == "scan" else "unknown",
    )
    monkeypatch.setattr(
        "bec_widgets.widgets.containers.dock_area.settings.profile_names.is_same_profile",
        lambda name, other, _namespace: name.lower() == other.lower(),
    )
    check = check_profile_name("Scan", "rename", namespace=NAMESPACE, original="scan")
    assert check.ok and not check.replaces


def test_relative_and_absolute_time():
    now = QDateTime.fromString("2026-10-09T12:00:00Z", Qt.DateFormat.ISODate)
    assert relative_time("2026-10-09T11:59:30Z", now) == "just now"
    assert relative_time("2026-10-09T11:15:00Z", now) == "45 min ago"
    assert relative_time("2026-10-09T09:00:00Z", now) == "3 h ago"
    assert relative_time("2026-10-08T09:00:00Z", now) == "1 day ago"
    assert relative_time("2026-10-04T12:00:00Z", now) == "5 days ago"
    assert "2026" in relative_time("2026-01-04T12:00:00Z", now)
    assert "2026" in absolute_time("2026-01-04T12:00:00Z")
    assert relative_time("nonsense") == absolute_time("nonsense") == ""


################################################################################
# Dialogs
################################################################################


def test_save_dialog_starts_with_the_loaded_profile(qtbot, profile_root):
    create_profile("scan")
    set_quick_select("scan", False, NAMESPACE)
    set_profile_notes("scan", "Sample alignment", NAMESPACE)

    dialog = SaveProfileDialog(namespace=NAMESPACE, current="scan")
    qtbot.addWidget(dialog)

    assert dialog.get_profile_name() == "scan"
    assert dialog.get_notes() == "Sample alignment"
    assert not dialog.is_quick_select()
    assert dialog.save_btn.isEnabled()


def test_save_dialog_explains_conflicts_below_the_field(qtbot, read_only_profile):
    create_profile("taken")
    dialog = SaveProfileDialog(namespace=NAMESPACE)
    qtbot.addWidget(dialog)
    assert not dialog.save_btn.isEnabled()

    dialog.name_edit.setText("taken")
    assert dialog.save_btn.text() == "Replace"
    assert dialog.replaces_profile()
    assert dialog.name_edit.property("state") == "warning"

    dialog.name_edit.setText(read_only_profile)
    assert not dialog.save_btn.isEnabled()
    assert dialog.name_edit.property("state") == "error"
    dialog.accept()
    assert dialog.result() == QDialog.DialogCode.Rejected

    dialog.suggestion_button.click()
    assert dialog.get_profile_name() == f"{read_only_profile}_custom"
    assert dialog.suggestion_button.isHidden()
    dialog.save_btn.click()
    assert dialog.result() == QDialog.DialogCode.Accepted


def test_save_dialog_suggests_a_name_for_a_read_only_profile(qtbot, read_only_profile):
    dialog = SaveProfileDialog(namespace=NAMESPACE, current=read_only_profile)
    qtbot.addWidget(dialog)
    assert dialog.get_profile_name() == f"{read_only_profile}_custom"
    assert dialog.save_btn.isEnabled()


def test_revert_dialog_cancels_by_default(qtbot):
    picture = QPixmap(40, 20)
    picture.fill(Qt.GlobalColor.red)
    dialog = RestoreProfileDialog(None, "scan", picture, None)
    qtbot.addWidget(dialog)
    assert dialog.cancel_btn.isDefault()
    assert not dialog.restore_btn.isDefault()
    assert dialog.current_preview.pixmap() is picture
    assert dialog.baseline_preview.pixmap() is None
    dialog.restore_btn.click()
    assert dialog.result() == QDialog.DialogCode.Accepted


def test_preview_panel_paints_picture_and_placeholder(qtbot):
    picture = QPixmap(40, 20)
    picture.fill(Qt.GlobalColor.red)
    panel = PreviewPanel(picture)
    qtbot.addWidget(panel)
    panel.resize(200, 200)
    center = panel.rect().center()
    assert panel.grab().toImage().pixelColor(center).name() == "#ff0000"
    panel.set_pixmap(QPixmap(), "Nothing here")
    assert panel.pixmap() is None
    assert panel.grab().toImage().pixelColor(center).name() != "#ff0000"


def test_hint_line_shows_an_icon_for_a_tone(qtbot):
    hint = HintLine()
    qtbot.addWidget(hint)
    hint.set_hint("Taken", Tone.BAD)
    assert hint.text() == "Taken"
    assert not hint._icon.isHidden()
    hint.set_hint("Fine")
    assert hint._icon.isHidden()


################################################################################
# Dock area
################################################################################


def test_picture_shows_the_docks_and_is_small(area):
    area.resize(2 * PREVIEW_WIDTH, 800)
    area.new(WIDGET)
    area.save_profile("wide")
    picture = load_baseline_profile_screenshot("wide", NAMESPACE)
    assert picture.width() == PREVIEW_WIDTH


def test_saving_under_a_taken_name_keeps_the_replaced_profile(area, monkeypatch):
    create_profile("taken", mark="precious")
    answer_dialog(monkeypatch, "taken")

    area.save_profile_dialog()

    assert area._current_profile_name == "taken"
    assert [e.name for e in list_trashed_profiles(NAMESPACE)] == ["taken"]
    assert mark_of("taken") is None


def test_saving_the_loaded_profile_replaces_nothing(area, monkeypatch):
    area.save_profile("scan")
    area.new(WIDGET)
    answer_dialog(monkeypatch, "scan")

    area.save_profile_dialog()

    assert not list_trashed_profiles(NAMESPACE)
    assert len(read_manifest(open_baseline_settings("scan", NAMESPACE))) == 1


def test_renaming_the_loaded_profile_keeps_it_loaded(area):
    area.new(WIDGET)
    area.save_profile("before")
    docks = area.dock_list()

    area.rename_profile("before", "after")

    combo = area.toolbar.components.get_action("workspace_combo").widget
    assert area._current_profile_name == combo.currentText() == "after"
    assert area.dock_list() == docks
    assert area.list_profiles() == ["after"]
    area.prepare_for_shutdown()
    assert area.list_profiles() == ["after"]


def test_duplicate_holds_the_layout_on_screen(area):
    area.save_profile("scan")
    area.new(WIDGET)

    area.duplicate_profile("scan", "scan_copy")

    assert area._current_profile_name == "scan"
    assert len(read_manifest(open_runtime_settings("scan_copy", NAMESPACE))) == 1


def test_deleting_the_loaded_profile_keeps_the_docks(area):
    area.new(WIDGET)
    area.save_profile("scan")
    revert = area.toolbar.components.get_action("reset_baseline_workspace").action
    combo = area.toolbar.components.get_action("workspace_combo").widget
    assert revert.isEnabled()

    assert area.delete_profile("scan")

    assert len(area.dock_list()) == 1
    assert area._current_profile_name is None
    assert combo.currentText() == ""
    assert not revert.isEnabled()
    area.prepare_for_shutdown()
    assert area.list_profiles() == []


def test_unsaved_workspace_is_named_in_the_toolbar(area):
    combo = area.toolbar.components.get_action("workspace_combo").widget
    assert combo.currentIndex() == -1
    assert combo.placeholderText() == "Unsaved workspace"


def test_reverting_another_profile_does_not_switch(area):
    area.save_profile("other")
    open_runtime_settings("other", NAMESPACE).setValue("test/mark", "changed")
    area.save_profile("scan")

    area.revert_profile("other")

    assert area._current_profile_name == "scan"
    assert mark_of("other") is None


def test_reverting_the_loaded_profile_brings_the_saved_docks_back(area, qtbot):
    area.save_profile("scan")
    area.new(WIDGET)
    area.revert_profile("scan")
    qtbot.waitUntil(lambda: not area.profile_load_in_progress)
    assert not area.dock_list()


################################################################################
# Profile window
################################################################################


def test_window_lists_profiles_in_sections(qtbot, area, read_only_profile):
    create_profile("gone")
    trash_profile("gone", NAMESPACE)
    area.save_profile("mine")
    manager = WorkSpaceManager(target_widget=area)
    qtbot.addWidget(manager)

    assert listed_names(manager) == ["mine", read_only_profile, "gone"]
    assert manager.profile_list.count() == 6  # with the titles of the three sections
    assert manager.selected_profile() == "mine"
    assert not manager.load_button.isEnabled()

    manager._select(f"profile:{read_only_profile}")
    assert manager.load_button.isEnabled()
    assert not manager.rename_button.isEnabled()
    assert not manager.delete_button.isEnabled()
    assert manager.notes_edit.isHidden()
    assert "Read-only" in manager.hint.text()


def test_window_without_profiles_says_how_to_start(qtbot, area):
    manager = WorkSpaceManager(target_widget=area)
    qtbot.addWidget(manager)
    assert manager.name_label.text() == "No profiles yet"
    assert manager.load_button.isHidden()


def test_window_search_finds_names_and_descriptions(manager):
    set_profile_notes("first", "Sample alignment", NAMESPACE)
    manager.search_edit.setText("align")
    assert listed_names(manager) == ["first"]
    assert manager.selected_profile() == "first"
    manager.search_edit.setText("nothing like this")
    assert manager.name_label.text() == "No profile found"
    manager.search_edit.clear()
    assert listed_names(manager) == ["first", "second"]


def test_window_loads_a_profile(manager, area, qtbot):
    manager._select("profile:first")
    manager.load_button.click()
    qtbot.waitUntil(lambda: not area.profile_load_in_progress)
    assert area._current_profile_name == "first"
    assert manager.selected_profile() == "first"
    assert "Loaded" in manager.status.text()


def test_window_follows_the_toolbar(manager, area):
    area.load_profile("first")
    manager._select("profile:first")
    assert not manager.load_button.isEnabled()


def test_window_deletes_and_undoes(manager, area):
    manager._select("profile:first")
    manager.delete_button.click()
    assert area.list_profiles() == ["second"]
    assert not manager.undo_button.isHidden()

    manager.undo_button.click()

    assert area.list_profiles() == ["first", "second"]
    assert manager.selected_profile() == "first"
    assert manager.undo_button.isHidden()


def test_undo_makes_the_docks_the_loaded_profile_again(manager, area):
    docks = area.dock_list()
    manager.delete_profile("second")
    assert "Its docks stay open" in manager.status.text()
    manager.undo_button.click()
    assert area._current_profile_name == "second"
    assert area.dock_list() == docks


def test_undo_does_not_touch_a_profile_loaded_since(manager, area):
    manager.delete_profile("second")
    area.load_profile("first")
    manager.undo_button.click()
    assert area._current_profile_name == "first"
    assert area.list_profiles() == ["first", "second"]


def test_window_puts_a_deleted_profile_back(manager, area):
    manager.delete_profile("first")
    key = next(key for key in manager._entries if key.startswith("deleted:"))
    manager._select(key)
    assert manager.selected_profile() is None
    assert manager.delete_button.isHidden()
    manager.put_back_button.click()
    assert area.list_profiles() == ["first", "second"]


def test_window_renames_and_duplicates(manager, area, monkeypatch):
    answer_dialog(monkeypatch, "renamed")
    manager.rename_profile("second")
    assert area._current_profile_name == manager.selected_profile() == "renamed"

    answer_dialog(monkeypatch, "copy")
    manager.duplicate_profile("renamed")
    assert manager.selected_profile() == "copy"
    assert area.list_profiles() == ["copy", "first", "renamed"]


def test_window_renames_over_the_loaded_profile(manager, area, monkeypatch):
    answer_dialog(monkeypatch, "second")
    manager.rename_profile("first")
    assert area.list_profiles() == ["second"]
    assert area._current_profile_name is None
    assert [e.name for e in list_trashed_profiles(NAMESPACE)] == ["second"]


def test_window_shows_why_an_action_failed(manager, monkeypatch):
    answer_dialog(monkeypatch, "renamed")
    trash_profile("first", NAMESPACE)
    manager.rename_profile("first")
    assert manager.status.tone == Tone.BAD
    assert "does not exist" in manager.status.text()


def test_window_reverts_after_asking(manager, area, monkeypatch, qtbot):
    area.new(WIDGET)
    monkeypatch.setattr(RestoreProfileDialog, "exec", lambda _: QDialog.DialogCode.Rejected)
    manager.revert_button.click()
    assert len(area.dock_list()) == 2

    monkeypatch.setattr(RestoreProfileDialog, "exec", lambda _: QDialog.DialogCode.Accepted)
    manager.revert_button.click()
    qtbot.waitUntil(lambda: not area.profile_load_in_progress)
    assert len(area.dock_list()) == 1


def test_window_saves_the_layout_under_a_new_name(manager, area, monkeypatch):
    answer_dialog(monkeypatch, "third")
    manager.save_button.click()
    assert manager.selected_profile() == area._current_profile_name == "third"


def test_star_changes_the_toolbar_list(manager, area):
    combo = area.toolbar.components.get_action("workspace_combo").widget
    assert combo.findText("first") >= 0
    manager.toggle_quick_select("first")
    assert combo.findText("first") == -1
    manager.toggle_quick_select("first")
    assert combo.findText("first") >= 0


def test_description_is_saved_when_another_profile_is_selected(manager):
    manager._select("profile:first")
    manager.notes_edit.setText("Sample alignment")
    manager._select("profile:second")
    assert get_profile_info("first", NAMESPACE).notes == "Sample alignment"
    assert manager.notes_edit.text() == ""
    assert get_profile_info("second", NAMESPACE).notes == ""


def test_window_follows_the_theme(manager):
    def star():
        item = manager.profile_list.item(1)
        return manager.profile_list.itemWidget(item).button.icon().pixmap(18, 18).toImage()

    apply_theme("light")
    light = star()
    apply_theme("dark")
    assert star() != light
