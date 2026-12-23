"""The window to find, load and look after the profiles of a dock area."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from bec_lib import bec_logger
from bec_qthemes import crisp_icon, css, theme_colors, theme_icon
from qtpy.QtCore import QEvent, QKeyCombination, QSize, Qt, Signal
from qtpy.QtGui import QKeySequence, QPalette, QShortcut
from qtpy.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from bec_widgets import SafeSlot
from bec_widgets.utils.eliding_label import ElidingLabel
from bec_widgets.utils.error_popups import SafeConnect
from bec_widgets.widgets.containers.dock_area.profile_trash import (
    KEEP_DAYS,
    TrashedProfile,
    list_trashed_profiles,
    purge_trash,
)
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    ProfileInfo,
    baseline_saved_at,
    get_profile_info,
    has_baseline,
    list_profiles,
    set_profile_notes,
    set_quick_select,
)
from bec_widgets.widgets.containers.dock_area.settings.dialogs import SaveProfileDialog
from bec_widgets.widgets.containers.dock_area.settings.profile_names import NameMode
from bec_widgets.widgets.containers.dock_area.settings.profile_ui import (
    HintLine,
    PreviewPanel,
    absolute_time,
    relative_time,
)
from bec_widgets.widgets.progress.stage_bar import Chip, Tone
from bec_widgets.widgets.services.bec_queue.queue_ui import GroupTitle, IconButton

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea

logger = bec_logger.logger

ProfileEntry = ProfileInfo | TrashedProfile


class _StarButton(IconButton):
    """Shows and switches whether a profile is in the toolbar list."""

    def __init__(self, checked: bool, parent: QWidget | None = None):
        self._checked = checked
        tooltip = "Hide from the toolbar list" if checked else "Show in the toolbar list"
        super().__init__("star", tooltip, parent=parent)

    def refresh_style(self) -> None:
        super().refresh_style()
        color = theme_colors()["warn" if self._checked else "muted"]
        self.setIcon(crisp_icon("star", 18, color, filled=self._checked, widget=self))


class _ProfileRow(QWidget):
    """One profile in the list: name, facts, and the star or the button to put it back."""

    star_clicked = Signal(str)
    restore_clicked = Signal(str)

    def __init__(self, entry: ProfileEntry, loaded: bool, parent: QWidget | None = None):
        super().__init__(parent)
        deleted = isinstance(entry, TrashedProfile)
        name = ElidingLabel(self)
        name.setText(entry.name)
        facts = ElidingLabel(self)
        facts.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        if deleted:
            facts.setText(f"Deleted {relative_time(entry.deleted_at)}")
            name.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        else:
            facts.setText(f"{_count_widgets(entry.widget_count)} · {relative_time(entry.modified)}")
        text = QVBoxLayout()
        text.setSpacing(0)
        text.addWidget(name)
        text.addWidget(facts)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 4, 4)
        layout.addLayout(text, 1)
        self.chip = Chip("Loaded", Tone.ACCENT, self)
        self.chip.setVisible(loaded)
        layout.addWidget(self.chip)
        if deleted:
            self.button = IconButton("restore_from_trash", "Put back", parent=self)
            self.button.clicked.connect(lambda: self.restore_clicked.emit(entry.token))
        else:
            self.button = _StarButton(entry.is_quick_select, self)
            self.button.clicked.connect(lambda: self.star_clicked.emit(entry.name))
        layout.addWidget(self.button)

    def refresh_style(self) -> None:
        """Read the theme colors again."""
        self.chip.refresh_style()
        self.button.refresh_style()


def _count_widgets(count: int) -> str:
    return "1 widget" if count == 1 else f"{count} widgets"


class WorkSpaceManager(QWidget):
    """
    Lists the profiles of a dock area and lets the user load, rename, copy, revert and delete them.

    What an action did is written at the bottom of the window. Deleting needs no confirmation,
    because it can be undone there and later from the "Recently deleted" section.

    Args:
        parent(QWidget | None): Parent widget.
        target_widget(BECDockArea): The dock area.
    """

    _KEY_ROLE = Qt.ItemDataRole.UserRole
    _ROW_HEIGHT = 46

    def __init__(self, parent: QWidget | None = None, *, target_widget: BECDockArea):
        super().__init__(parent)
        self.target_widget = target_widget
        self._entries: dict[str, ProfileEntry] = {}
        self._undo: Callable[[], None] | None = None
        #: Name and saved description of the profile in the description field
        self._shown_notes: tuple[str, str] | None = None

        self.search_edit = QLineEdit(self)
        self.search_edit.setPlaceholderText("Search profiles")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.addAction(theme_icon("search"), QLineEdit.ActionPosition.LeadingPosition)
        self.save_button = self._make_button("Save current layout…", "save", "primary")

        self.profile_list = QListWidget(self)
        self.profile_list.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.profile_list.setMinimumWidth(240)
        self._init_details()

        header = QHBoxLayout()
        header.addWidget(self.search_edit, 1)
        header.addStretch(1)
        header.addWidget(self.save_button)

        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        splitter.addWidget(self.profile_list)
        splitter.addWidget(self.details)
        splitter.setStretchFactor(1, 1)
        splitter.setChildrenCollapsible(False)
        splitter.setSizes([310, 630])

        self.status = HintLine(self)
        self.undo_button = self._make_button("Undo", "undo", "outline")
        footer = QHBoxLayout()
        footer.addWidget(self.status, 1, Qt.AlignmentFlag.AlignVCenter)
        footer.addWidget(self.undo_button)
        # The status has its place also without a button, so that nothing moves
        footer.addStrut(self.undo_button.sizeHint().height())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.addLayout(header)
        layout.addWidget(splitter, 1)
        layout.addLayout(footer)

        self._connect_actions()
        theme = getattr(QApplication.instance(), "theme", None)
        if theme is not None:
            SafeConnect(self, theme.theme_changed, self._update_theme)
        self._style_list()
        purge_trash(self.profile_namespace)
        self.refresh(select=target_widget._current_profile_name)
        self._show_status("")

    @property
    def profile_namespace(self) -> str | None:
        """Namespace of the listed profiles."""
        return self.target_widget.profile_namespace

    def _make_button(self, text: str, icon: str, variant: str) -> QPushButton:
        button = QPushButton(text, self)
        button.setIcon(theme_icon(icon, "ON_PRIMARY" if variant == "primary" else None))
        button.setProperty("variant", variant)
        return button

    def _init_details(self) -> None:
        self.details = QFrame(self)
        self.details.setProperty("variant", "card")
        self.preview = PreviewPanel(parent=self.details)
        self.name_label = ElidingLabel(self.details)
        font = self.name_label.font()
        font.setBold(True)
        self.name_label.setFont(font)
        self.facts_label = ElidingLabel(self.details)
        self.facts_label.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        self.notes_edit = QLineEdit(self.details)
        self.notes_edit.setPlaceholderText("Add a description")
        self.hint = QLabel(self.details)
        self.hint.setWordWrap(True)
        self.hint.setForegroundRole(QPalette.ColorRole.PlaceholderText)

        self.load_button = self._make_button("Load", "play_arrow", "primary")
        self.put_back_button = self._make_button("Put back", "restore_from_trash", "primary")
        self.rename_button = self._make_button("Rename…", "edit", "outline")
        self.duplicate_button = self._make_button("Duplicate…", "content_copy", "outline")
        self.revert_button = self._make_button("Revert…", "history", "outline")
        self.delete_button = self._make_button("Delete", "delete", "outline")
        actions = QHBoxLayout()
        actions.addWidget(self.load_button)
        actions.addWidget(self.put_back_button)
        actions.addWidget(self.rename_button)
        actions.addWidget(self.duplicate_button)
        actions.addWidget(self.revert_button)
        actions.addStretch(1)
        actions.addWidget(self.delete_button)

        layout = QVBoxLayout(self.details)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.addWidget(self.preview, 1)
        layout.addWidget(self.name_label)
        layout.addWidget(self.facts_label)
        layout.addWidget(self.notes_edit)
        layout.addWidget(self.hint)
        layout.addSpacing(4)
        layout.addLayout(actions)

    def _connect_actions(self) -> None:
        self.target_widget.profile_changed.connect(self.on_profile_changed)
        self.search_edit.textChanged.connect(self._filter_changed)
        self.search_edit.returnPressed.connect(self._load_selected)
        self.search_edit.installEventFilter(self)
        self.profile_list.currentItemChanged.connect(self._selection_changed)
        self.profile_list.itemDoubleClicked.connect(self._load_selected)
        self.notes_edit.editingFinished.connect(self._save_notes)
        self.save_button.clicked.connect(self.save_current_as_profile)
        self.undo_button.clicked.connect(self._run_undo)
        for button, action in (
            (self.load_button, self.switch_profile),
            (self.rename_button, self.rename_profile),
            (self.duplicate_button, self.duplicate_profile),
            (self.revert_button, self.revert_profile),
            (self.delete_button, self.delete_profile),
        ):
            button.clicked.connect(lambda _=False, run=action: run(self.selected_profile()))
        self.put_back_button.clicked.connect(
            lambda: self.restore_deleted_profile(self._selected_entry().token)
        )
        for keys, button in (
            (QKeySequence.StandardKey.Save, self.save_button),
            (Qt.Key.Key_F2, self.rename_button),
            (QKeyCombination(Qt.Modifier.CTRL, Qt.Key.Key_D), self.duplicate_button),
        ):
            shortcut = QShortcut(QKeySequence(keys), self)
            shortcut.activated.connect(button.click)
        find = QShortcut(QKeySequence(QKeySequence.StandardKey.Find), self)
        find.activated.connect(self.search_edit.setFocus)
        for keys, action in (
            (QKeySequence.StandardKey.Delete, self.delete_button.click),
            (Qt.Key.Key_Return, self._load_selected),
        ):
            shortcut = QShortcut(QKeySequence(keys), self.profile_list)
            shortcut.setContext(Qt.ShortcutContext.WidgetShortcut)
            shortcut.activated.connect(action)

    def _style_list(self) -> None:
        # The selection is a tint, because the rows hold text and icons in several colors
        colors = theme_colors()
        self.profile_list.setStyleSheet(
            f"QListWidget::item:selected, QListWidget::item:selected:!active"
            f" {{ background: {css(colors['primary'], 0.18)}; }}"
            f"QListWidget::item:selected:hover {{ background: {css(colors['primary'], 0.24)}; }}"
        )

    @SafeSlot(str)
    def _update_theme(self, _theme: str) -> None:
        self._style_list()
        for item in self._items():
            self.profile_list.itemWidget(item).refresh_style()

    def eventFilter(self, watched, event: QEvent) -> bool:  # pylint: disable=invalid-name
        """Let the arrow keys move the selection while typing in the search field."""
        if (
            watched is self.search_edit
            and event.type() == QEvent.Type.KeyPress
            and event.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down)
        ):
            self.profile_list.event(event)
            return True
        return super().eventFilter(watched, event)

    ################################################################################
    # List
    ################################################################################

    def _items(self) -> list[QListWidgetItem]:
        return [self.profile_list.item(row) for row in range(self.profile_list.count())]

    def refresh(self, select: str | None = None) -> None:
        """
        Read the profiles again.

        Args:
            select(str | None): Name of the profile to select. By default the selection stays.
        """
        namespace = self.profile_namespace
        current = self.target_widget._current_profile_name
        names = sorted(list_profiles(namespace), key=str.lower)
        profiles = [get_profile_info(name, namespace) for name in names]
        for info in profiles:
            if info.name == current:
                info.widget_count = len(self.target_widget.dock_list())
        own = [info for info in profiles if not info.is_read_only]
        read_only = [info for info in profiles if info.is_read_only]
        trashed = list_trashed_profiles(namespace)

        selected_key = f"profile:{select}" if select else self._selected_key()
        self._entries = {}
        self.profile_list.blockSignals(True)
        self.profile_list.clear()
        for title, entries in (
            ("My profiles", own),
            ("Read-only profiles", read_only),
            ("Recently deleted", trashed),
        ):
            entries = [entry for entry in entries if self._matches(entry)]
            if entries:
                self._add_title(title)
            for entry in entries:
                self._add_row(entry, loaded=entry.name == current)
        self.profile_list.blockSignals(False)
        self._select(selected_key)
        self._show_details()

    def _matches(self, entry: ProfileEntry) -> bool:
        text = f"{entry.name} {getattr(entry, 'notes', '')}".lower()
        return all(word in text for word in self.search_edit.text().lower().split())

    def _add_title(self, title: str) -> None:
        item = QListWidgetItem(self.profile_list)
        item.setFlags(Qt.ItemFlag.NoItemFlags)
        label = GroupTitle(title)
        label.setContentsMargins(8, 8, 8, 2)
        item.setSizeHint(label.sizeHint())
        self.profile_list.setItemWidget(item, label)

    def _add_row(self, entry: ProfileEntry, loaded: bool) -> None:
        deleted = isinstance(entry, TrashedProfile)
        key = f"deleted:{entry.token}" if deleted else f"profile:{entry.name}"
        self._entries[key] = entry
        item = QListWidgetItem(self.profile_list)
        item.setData(self._KEY_ROLE, key)
        item.setData(Qt.ItemDataRole.AccessibleTextRole, entry.name)
        item.setSizeHint(QSize(0, self._ROW_HEIGHT))
        row = _ProfileRow(entry, loaded and not deleted)
        row.star_clicked.connect(self.toggle_quick_select)
        row.restore_clicked.connect(self.restore_deleted_profile)
        self.profile_list.setItemWidget(item, row)

    def _select(self, key: str | None) -> None:
        items = [item for item in self._items() if item.data(self._KEY_ROLE)]
        item = next((i for i in items if i.data(self._KEY_ROLE) == key), None)
        self.profile_list.setCurrentItem(item or (items[0] if items else None))

    def _selected_key(self) -> str | None:
        item = self.profile_list.currentItem()
        return item.data(self._KEY_ROLE) if item is not None else None

    def _selected_entry(self) -> ProfileEntry | None:
        return self._entries.get(self._selected_key())

    def selected_profile(self) -> str | None:
        """Name of the selected profile, or None if a deleted one or nothing is selected."""
        entry = self._selected_entry()
        return entry.name if isinstance(entry, ProfileInfo) else None

    @SafeSlot(str)
    def _filter_changed(self, _text: str) -> None:
        self.refresh()

    @SafeSlot(QListWidgetItem, QListWidgetItem)
    def _selection_changed(self, _item: QListWidgetItem, _previous: QListWidgetItem) -> None:
        self._save_notes()
        self._show_details()

    ################################################################################
    # Details
    ################################################################################

    def _show_details(self) -> None:
        entry = self._selected_entry()
        profile = entry if isinstance(entry, ProfileInfo) else None
        for widget in (
            self.load_button,
            self.rename_button,
            self.duplicate_button,
            self.revert_button,
            self.delete_button,
        ):
            widget.setVisible(profile is not None)
        self.put_back_button.setVisible(isinstance(entry, TrashedProfile))
        self.notes_edit.setVisible(profile is not None and not profile.is_read_only)
        self._shown_notes = (profile.name, profile.notes) if profile else None
        if profile is not None:
            self._show_profile(profile)
            return
        self.facts_label.setToolTip("")
        self.facts_label.setVisible(entry is not None)
        if entry is not None:
            self.name_label.setText(entry.name)
            self.facts_label.setText(f"Deleted {absolute_time(entry.deleted_at)}")
            self.hint.setVisible(True)
            self.hint.setText(f"Deleted profiles are kept for {KEEP_DAYS} days.")
            self.preview.set_pixmap(None, "Put the profile back to use it")
            return
        self.hint.setVisible(True)
        searching = bool(self.search_edit.text().strip())
        self.name_label.setText("No profile found" if searching else "No profiles yet")
        self.hint.setText(
            "Try another name or description."
            if searching
            else "Arrange the docks and save the layout to create the first one."
        )
        self.preview.set_pixmap(None, "")

    def _show_profile(self, profile: ProfileInfo) -> None:
        namespace = self.profile_namespace
        loaded = profile.name == self.target_widget._current_profile_name
        self.name_label.setText(profile.name)
        self.facts_label.setVisible(True)
        facts = [_count_widgets(profile.widget_count), f"changed {relative_time(profile.modified)}"]
        if not profile.is_read_only and has_baseline(profile.name, namespace):
            facts.append(f"saved {absolute_time(baseline_saved_at(profile.name, namespace))}")
        self.facts_label.setText(" · ".join(facts))
        self.facts_label.setToolTip(
            f"Working copy: {profile.runtime_path}\nSaved layout: {profile.baseline_path}"
        )
        self.notes_edit.setText(profile.notes)
        self.hint.setText(
            f"Read-only profile from {profile.author}. Your changes to it are kept, and Revert "
            "brings back the original. Duplicate it to get a version of your own."
            if profile.is_read_only
            else ""
        )
        self.hint.setVisible(bool(self.hint.text()))
        self.preview.set_pixmap(self.target_widget.profile_picture(profile.name))

        self.load_button.setEnabled(not loaded)
        # The icon color of a primary button would be invisible on the disabled button
        self.load_button.setIcon(theme_icon("play_arrow", None if loaded else "ON_PRIMARY"))
        self.load_button.setToolTip("This profile is loaded" if loaded else "")
        self.rename_button.setEnabled(not profile.is_read_only)
        self.delete_button.setEnabled(not profile.is_read_only)
        for button in (self.rename_button, self.delete_button):
            button.setToolTip("The profile is read-only" if profile.is_read_only else "")
        self.revert_button.setToolTip("Go back to the saved layout")

    @SafeSlot()
    def _save_notes(self) -> None:
        if self._shown_notes is None:
            return
        name, notes = self._shown_notes
        new_notes = self.notes_edit.text().strip()
        if new_notes == notes or self.notes_edit.isHidden():
            return
        set_profile_notes(name, new_notes, self.profile_namespace)
        self._shown_notes = (name, new_notes)
        self._entries[f"profile:{name}"].notes = new_notes
        self._show_status(f"Saved the description of '{name}'.")

    def _show_status(
        self, text: str, tone: Tone = Tone.OK, undo: Callable[[], None] | None = None
    ) -> None:
        self._undo = undo
        self.undo_button.setVisible(undo is not None)
        if text:
            self.status.set_hint(text, tone)
        else:
            self.status.set_hint("The star shows a profile in the toolbar list.")

    @SafeSlot()
    def _run_undo(self) -> None:
        if self._undo is not None:
            self._undo()

    def _run(self, action: Callable[[], None]) -> bool:
        """Run an action on the files and show why it failed."""
        try:
            action()
        except (OSError, ValueError) as exc:
            logger.warning(f"Profile action failed: {exc}")
            self.refresh()
            self._show_status(str(exc), Tone.BAD)
            return False
        return True

    ################################################################################
    # Actions
    ################################################################################

    @SafeSlot(str)
    def on_profile_changed(self, _name: str) -> None:
        """Show which profile is loaded now."""
        self.refresh()

    @SafeSlot()
    @SafeSlot(QListWidgetItem)
    def _load_selected(self, _item: QListWidgetItem | None = None) -> None:
        name = self.selected_profile()
        if name and name != self.target_widget._current_profile_name:
            self.switch_profile(name)

    @SafeSlot(str)
    def switch_profile(self, name: str) -> None:
        """
        Load a profile.

        Args:
            name(str): Name of the profile.
        """
        self.target_widget.load_profile_progressive(name)
        self.refresh(select=name)
        self._show_status(f"Loaded '{name}'.")

    @SafeSlot(str)
    def toggle_quick_select(self, name: str) -> None:
        """
        Show a profile in the toolbar list, or hide it there.

        Args:
            name(str): Name of the profile.
        """
        show = not self._entries[f"profile:{name}"].is_quick_select
        set_quick_select(name, show, namespace=self.profile_namespace)
        self.target_widget._refresh_workspace_list()
        self.refresh(select=name)
        change = "is now in" if show else "is no longer in"
        self._show_status(f"'{name}' {change} the toolbar list.")

    @SafeSlot()
    def save_current_as_profile(self) -> None:
        """Save the layout on screen, after asking for a name."""
        saved = []
        self.target_widget.profile_changed.connect(saved.append)
        self.target_widget.save_profile_dialog()
        self.target_widget.profile_changed.disconnect(saved.append)
        if saved:
            self.refresh(select=saved[-1])
            self._show_status(f"Saved '{saved[-1]}'.")

    def _ask_name(self, mode: NameMode, name: str) -> tuple[str, bool] | None:
        dialog = SaveProfileDialog(
            self,
            mode=mode,
            namespace=self.profile_namespace,
            original=name,
            current=self.target_widget._current_profile_name,
        )
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        dialog.deleteLater()
        return (dialog.get_profile_name(), dialog.replaces_profile()) if accepted else None

    @SafeSlot(str)
    def rename_profile(self, name: str) -> None:
        """
        Rename a profile, after asking for the new name.

        Args:
            name(str): Name of the profile.
        """
        answer = self._ask_name("rename", name)
        if answer is None:
            return
        new_name, replace = answer
        if self._run(lambda: self.target_widget.rename_profile(name, new_name, replace)):
            self.refresh(select=new_name)
            self._show_status(f"Renamed '{name}' to '{new_name}'.")

    @SafeSlot(str)
    def duplicate_profile(self, name: str) -> None:
        """
        Copy a profile, after asking for the name of the copy.

        Args:
            name(str): Name of the profile.
        """
        answer = self._ask_name("duplicate", name)
        if answer is None:
            return
        new_name, replace = answer
        if self._run(lambda: self.target_widget.duplicate_profile(name, new_name, replace)):
            self.refresh(select=new_name)
            self._show_status(f"Created '{new_name}' from '{name}'.")

    @SafeSlot(str)
    def revert_profile(self, name: str) -> None:
        """
        Go back to the saved layout of a profile, after asking.

        Args:
            name(str): Name of the profile.
        """
        if self.target_widget.confirm_revert(name):
            self.target_widget.revert_profile(name)
            self.refresh(select=name)
            self._show_status(f"'{name}' is back at its saved layout.")

    @SafeSlot(str)
    def delete_profile(self, name: str) -> None:
        """
        Delete a profile. It can be put back.

        Args:
            name(str): Name of the profile.
        """
        loaded = name == self.target_widget._current_profile_name
        if not self.target_widget.delete_profile(name):
            self.refresh()
            self._show_status(f"'{name}' could not be deleted.", Tone.BAD)
            return
        token = list_trashed_profiles(self.profile_namespace)[0].token
        self.refresh()
        text = f"Deleted '{name}'."
        if loaded:
            text += " Its docks stay open, but are not saved as a profile any more."
        self._show_status(text, undo=lambda: self.restore_deleted_profile(token, loaded))

    @SafeSlot(str)
    def restore_deleted_profile(self, token: str, activate: bool = False) -> None:
        """
        Put a deleted profile back.

        Args:
            token(str): The ``token`` of the `TrashedProfile`.
            activate(bool): If True, the unsaved workspace on screen becomes this profile again.
        """
        restored = []
        if self._run(
            lambda: restored.append(self.target_widget.restore_deleted_profile(token, activate))
        ):
            self.refresh(select=restored[0])
            self._show_status(f"Put back '{restored[0]}'.")
