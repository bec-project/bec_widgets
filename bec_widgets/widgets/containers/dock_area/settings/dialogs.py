"""Dialogs to save, rename, duplicate and revert dock area profiles."""

from __future__ import annotations

from qtpy.QtCore import Qt
from qtpy.QtGui import QPalette, QPixmap
from qtpy.QtWidgets import (
    QCheckBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from bec_widgets import SafeSlot
from bec_widgets.widgets.containers.dock_area.profile_utils import (
    get_profile_info,
    is_profile_read_only,
    profile_origin,
    unique_profile_name,
)
from bec_widgets.widgets.containers.dock_area.settings.profile_names import (
    NameMode,
    check_profile_name,
)
from bec_widgets.widgets.containers.dock_area.settings.profile_ui import (
    HintLine,
    PreviewPanel,
    absolute_time,
    relative_time,
)
from bec_widgets.widgets.progress.stage_bar import Tone


def _button(text: str, variant: str, parent: QWidget) -> QPushButton:
    button = QPushButton(text, parent)
    button.setProperty("variant", variant)
    return button


class SaveProfileDialog(QDialog):
    """
    Asks for the name of a profile to save, rename or duplicate.

    The name is checked while typing. What confirming it does, and why it cannot be used, is
    written below the field.

    Args:
        parent(QWidget | None): Parent widget.
        mode(NameMode): Save the layout on screen, or rename or duplicate a profile.
        namespace(str | None): Namespace of the profiles.
        original(str | None): The profile to rename or duplicate.
        current(str | None): The profile that is loaded.
        initial_name(str | None): Name to start with. By default the loaded profile to save, the
            old name to rename, and a free name for a copy.
    """

    _TITLES = {"save": "Save profile", "rename": "Rename profile", "duplicate": "Duplicate profile"}

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        mode: NameMode = "save",
        namespace: str | None = None,
        original: str | None = None,
        current: str | None = None,
        initial_name: str | None = None,
    ):
        super().__init__(parent)
        self._mode = mode
        self._namespace = namespace
        self._original = original
        self._current = current
        self.setWindowTitle(self._TITLES[mode])
        self.setModal(True)
        self.setMinimumWidth(420)

        self.name_edit = QLineEdit(initial_name or self._default_name(), self)
        self.name_edit.setPlaceholderText("For example alignment")
        self.name_edit.selectAll()
        self.hint = HintLine(self)
        # Room for two lines, so that the dialog does not jump while typing
        self.hint.setFixedHeight(2 * self.fontMetrics().lineSpacing() + 4)
        self.suggestion_button = _button("", "outline", self)
        self.suggestion_button.clicked.connect(self._use_suggestion)

        known = initial_name or current
        info = (
            get_profile_info(known, namespace)
            if known and profile_origin(known, namespace) != "unknown"
            else None
        )
        self.notes_edit = QLineEdit(info.notes if info else "", self)
        self.notes_edit.setPlaceholderText("Optional, shown in the profile list")
        self.quick_select_checkbox = QCheckBox("Show in the toolbar list", self)
        self.quick_select_checkbox.setChecked(info.is_quick_select if info else True)

        self.cancel_btn = _button("Cancel", "outline", self)
        self.save_btn = _button("", "primary", self)
        self.save_btn.setDefault(True)
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.setSpacing(6)
        name_label = QLabel("Name", self)
        name_label.setBuddy(self.name_edit)
        layout.addWidget(name_label)
        layout.addWidget(self.name_edit)
        layout.addWidget(self.hint)
        layout.addWidget(self.suggestion_button, 0, Qt.AlignmentFlag.AlignLeft)
        notes_label = QLabel("Description", self)
        notes_label.setBuddy(self.notes_edit)
        for widget in (notes_label, self.notes_edit, self.quick_select_checkbox):
            layout.addWidget(widget)
            widget.setVisible(mode == "save")
        layout.addSpacing(12)
        layout.addStretch(1)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.cancel_btn)
        buttons.addWidget(self.save_btn)
        layout.addLayout(buttons)

        self.name_edit.textChanged.connect(self._check_name)
        self._check_name()

    def _default_name(self) -> str:
        if self._mode == "rename":
            return self._original or ""
        if self._mode == "duplicate":
            return unique_profile_name(self._original or "profile", "copy", self._namespace)
        if self._current and is_profile_read_only(self._current, self._namespace):
            return unique_profile_name(self._current, "custom", self._namespace)
        return self._current or ""

    @SafeSlot()
    @SafeSlot(str)
    def _check_name(self, _text: str = "") -> None:
        self._check = check_profile_name(
            self.name_edit.text(),
            self._mode,
            namespace=self._namespace,
            original=self._original,
            current=self._current,
        )
        self.hint.set_hint(self._check.message, self._check.tone)
        state = {Tone.BAD: "error", Tone.WARN: "warning"}.get(self._check.tone, "")
        if self.name_edit.property("state") != state:
            self.name_edit.setProperty("state", state)
            self.name_edit.style().unpolish(self.name_edit)
            self.name_edit.style().polish(self.name_edit)
        self.suggestion_button.setText(f"Use '{self._check.suggestion}'")
        self.suggestion_button.setVisible(bool(self._check.suggestion))
        self.save_btn.setText(self._check.confirm_text)
        self.save_btn.setEnabled(self._check.ok)

    @SafeSlot()
    def _use_suggestion(self) -> None:
        self.name_edit.setText(self._check.suggestion)
        self.name_edit.setFocus()

    def get_profile_name(self) -> str:
        """Return the entered profile name."""
        return self.name_edit.text().strip()

    def get_notes(self) -> str:
        """Return the entered description."""
        return self.notes_edit.text().strip()

    def is_quick_select(self) -> bool:
        """Return whether the profile should appear in the toolbar list."""
        return self.quick_select_checkbox.isChecked()

    def replaces_profile(self) -> bool:
        """Return whether the entered name belongs to another profile, which is replaced."""
        return self._check.replaces

    def accept(self) -> None:
        """Close the dialog if the name can be used."""
        if self._check.ok:
            super().accept()


class RestoreProfileDialog(QDialog):
    """
    Asks whether to go back to the saved layout of a profile and shows both layouts.

    Args:
        parent(QWidget | None): Parent widget.
        name(str): Name of the profile.
        current_pixmap(QPixmap | None): Picture of the layout as it is now.
        baseline_pixmap(QPixmap | None): Picture of the saved layout.
        saved_at(str): When the layout was saved, in ISO 8601 format.
        read_only(bool): Whether it is a read-only profile, which goes back to its original.
    """

    def __init__(
        self,
        parent: QWidget | None,
        name: str,
        current_pixmap: QPixmap | None,
        baseline_pixmap: QPixmap | None,
        *,
        saved_at: str = "",
        read_only: bool = False,
    ):
        super().__init__(parent)
        self.setWindowTitle("Revert to saved layout")
        self.setModal(True)
        self.resize(760, 330)

        if read_only:
            target = "its original layout"
        else:
            target = (
                f"the layout saved {relative_time(saved_at)}" if saved_at else "its saved layout"
            )
        message = QLabel(
            f"'{name}' goes back to {target}. The changes made since then are lost.", self
        )
        message.setWordWrap(True)

        self.current_preview = PreviewPanel(current_pixmap, self)
        self.baseline_preview = PreviewPanel(baseline_pixmap, self)
        arrow = QLabel("\u2192", self)
        arrow.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        previews = QHBoxLayout()
        previews.addLayout(self._captioned("Now", self.current_preview), 1)
        previews.addWidget(arrow)
        after = "Original" if read_only else f"Saved {absolute_time(saved_at)}".strip()
        previews.addLayout(self._captioned(after, self.baseline_preview), 1)

        # Cancel is the default, because the changes cannot be brought back
        self.cancel_btn = _button("Cancel", "outline", self)
        self.cancel_btn.setDefault(True)
        self.restore_btn = _button("Revert", "danger", self)
        self.restore_btn.setAutoDefault(False)
        self.cancel_btn.clicked.connect(self.reject)
        self.restore_btn.clicked.connect(self.accept)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.cancel_btn)
        buttons.addWidget(self.restore_btn)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(message)
        layout.addLayout(previews, 1)
        layout.addLayout(buttons)

    def _captioned(self, text: str, preview: PreviewPanel) -> QVBoxLayout:
        caption = QLabel(text, self)
        caption.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        column = QVBoxLayout()
        column.setSpacing(4)
        column.addWidget(caption)
        column.addWidget(preview, 1)
        return column

    @staticmethod
    def confirm(
        parent: QWidget | None,
        name: str,
        current_pixmap: QPixmap | None,
        baseline_pixmap: QPixmap | None,
        *,
        saved_at: str = "",
        read_only: bool = False,
    ) -> bool:
        """
        Show the dialog and wait for the answer.

        Args:
            parent(QWidget | None): Parent widget.
            name(str): Name of the profile.
            current_pixmap(QPixmap | None): Picture of the layout as it is now.
            baseline_pixmap(QPixmap | None): Picture of the saved layout.
            saved_at(str): When the layout was saved, in ISO 8601 format.
            read_only(bool): Whether it is a read-only profile.

        Returns:
            bool: True if the profile is to be reverted.
        """
        dialog = RestoreProfileDialog(
            parent, name, current_pixmap, baseline_pixmap, saved_at=saved_at, read_only=read_only
        )
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        dialog.deleteLater()
        return accepted
