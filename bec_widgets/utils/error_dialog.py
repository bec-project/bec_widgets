"""
Dialog that shows the errors of slots and properties to the user.
"""

from __future__ import annotations

import platform
from dataclasses import dataclass, field
from datetime import datetime
from html import escape
from importlib import metadata
from textwrap import dedent

import shiboken6
from bec_material_icons import material_icon
from qtpy.QtCore import QSize, Qt, QTimer, QUrl
from qtpy.QtGui import QColor, QFont, QFontDatabase, QFontMetrics, QKeySequence, QShortcut
from qtpy.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.colors import get_accent_colors, theme_color
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.utils.screen_utils import available_screen_geometry
from bec_widgets.utils.theme_utils import connect_theme_change
from bec_widgets.utils.traceback_parser import (
    TRACEBACK_START,
    ParsedCall,
    ParsedException,
    parse_traceback,
)

MAX_ERRORS = 50
MAX_HEADLINE = 300
REPORTED_PACKAGES = ("bec_widgets", "bec_lib", "ophyd_devices", "PySide6")


@dataclass
class ErrorEntry:
    """An error in the dialog. The same error again only raises ``count``."""

    text: str
    time: datetime = field(default_factory=datetime.now)
    count: int = 1
    exceptions: list[ParsedException] = field(init=False)

    def __post_init__(self):
        self.exceptions = parse_traceback(self.text)

    @property
    def message(self) -> str:
        """The whole message of the error."""
        if self.exceptions:
            return self.exceptions[0].message
        return self.text.strip()

    @property
    def message_rest(self) -> str:
        """What the headline leaves out of the message."""
        if self.headline.endswith("…"):
            return self.message
        return dedent(self.message.partition("\n")[2]).strip("\n")

    @property
    def headline(self) -> str:
        """One line that says what went wrong."""
        if self.exceptions:
            headline = self.exceptions[0].headline
        else:
            headline = self.message.split("\n", 1)[0]
        if len(headline) > MAX_HEADLINE:
            headline = f"{headline[:MAX_HEADLINE].rstrip()}…"
        return headline

    @property
    def summary(self) -> str:
        """Where and when the error was raised, and how often."""
        parts = []
        if self.exceptions:
            origin = self.exceptions[0].origin
            place = f" in {origin.function}" if origin and origin.function else ""
            parts.append(f"{self.exceptions[0].name}{place}")
        if self.count > 1:
            parts.append(f"{self.count} times, last at {self.time:%H:%M:%S}")
        else:
            parts.append(f"{self.time:%H:%M:%S}")
        return "  ·  ".join(parts)

    @property
    def report(self) -> str:
        """The error with the versions in use, as plain text to pass on."""
        versions = []
        for package in REPORTED_PACKAGES:
            try:
                versions.append(f"{package} {metadata.version(package)}")
            except metadata.PackageNotFoundError:
                continue
        return "\n".join(
            [
                self.headline,
                f"{self.time:%Y-%m-%d %H:%M:%S}" + (f", {self.count} times" * (self.count > 1)),
                ", ".join(versions),
                f"Python {platform.python_version()}, {platform.platform()}",
                "",
                self.text.strip(),
            ]
        )


class ErrorDialog(QDialog):
    """
    Dialog with the message of an error and the calls that led to it.

    It does not block the application. Errors raised while it is open are added to it, the same
    error again is only counted.
    """

    _open_dialog: ErrorDialog | None = None
    _size = QSize(860, 560)
    _size_without_details = QSize(480, 160)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.setMinimumSize(self._size_without_details)
        self._entries: list[ErrorEntry] = []
        self._unfolded: set[str] = set()
        self._sized_for_details = False

        self._list = QListWidget(self)
        self._list.setFixedWidth(240)
        self._list.setWordWrap(True)
        self._list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self._list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._list.setResizeMode(QListWidget.ResizeMode.Adjust)
        self._list.setSpacing(1)
        self._list.setVisible(False)
        self._list.currentRowChanged.connect(self._show_entry)

        self._icon = QLabel(self)
        self._headline = QLabel(self)
        self._headline.setObjectName("headline")
        self._headline.setStyleSheet("#headline { font-size: 16px; font-weight: 600; }")
        self._summary = QLabel(self)
        for label in (self._headline, self._summary):
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum)

        self._details = QTextBrowser(self)
        self._details.setOpenLinks(False)
        self._details.anchorClicked.connect(self._on_link_clicked)

        self._copy_button = QPushButton("Copy report", self)
        self._copy_button.setProperty("variant", "outline")
        self._copy_button.setToolTip("Copy the error with the versions in use")
        self._copy_button.clicked.connect(self.copy_report)
        self._copied_timer = QTimer(self, singleShot=True, interval=2000)
        self._copied_timer.timeout.connect(self._reset_copy_button)
        self._close_button = QPushButton("Close", self)
        self._close_button.setProperty("variant", "primary")
        self._close_button.clicked.connect(self.close)
        for button in (self._copy_button, self._close_button):
            # Enter typed for another window must not close an error nobody has read.
            button.setAutoDefault(False)
        close_shortcut = QShortcut(QKeySequence(QKeySequence.StandardKey.Close), self)
        close_shortcut.activated.connect(self.close)

        self._init_layout()
        self.resize(self._size_without_details)
        self._reset_copy_button()
        self.apply_theme()
        connect_theme_change(self, self.apply_theme)

    def _init_layout(self):
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        text_layout.addWidget(self._headline)
        text_layout.addWidget(self._summary)
        text_layout.addStretch(1)
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        header_layout.addWidget(self._icon, 0, Qt.AlignmentFlag.AlignTop)
        header_layout.addLayout(text_layout, 1)
        button_layout = QHBoxLayout()
        button_layout.addWidget(self._copy_button)
        button_layout.addStretch(1)
        button_layout.addWidget(self._close_button)
        error_layout = QVBoxLayout()
        error_layout.setSpacing(12)
        error_layout.addLayout(header_layout)
        error_layout.addWidget(self._details, 1)
        error_layout.addLayout(button_layout)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        layout.addWidget(self._list)
        layout.addLayout(error_layout, 1)

    @classmethod
    def show_error(cls, title: str, text: str, parent: QWidget | None = None) -> ErrorDialog:
        """
        Show an error in the open dialog, or in a new one.

        Args:
            title(str): Title of the window.
            text(str): The traceback, or any other text.
            parent(QWidget | None): Widget the error belongs to, by default the active window.

        Returns:
            ErrorDialog: The dialog.
        """
        dialog = cls._open_dialog
        if dialog is None or not shiboken6.isValid(dialog) or not dialog.isVisible():
            dialog = cls._open_dialog = cls(cls._parent_window(parent))
        dialog.setWindowTitle(title)
        if dialog.add_error(text):
            dialog.present()
        return dialog

    @staticmethod
    def _parent_window(widget: QWidget | None) -> QWidget | None:
        """The main window to stay in front of. Its own dialogs may close at any time."""
        window = widget.window() if widget is not None else QApplication.activeWindow()
        while window is not None and window.parentWidget() is not None:
            window = window.parentWidget().window()
        return None if window is None or window.isModal() else window

    def add_error(self, text: str) -> bool:
        """
        Add an error. The dialog moves on to it, unless the user is reading another one.

        Args:
            text(str): The traceback, or any other text.

        Returns:
            bool: False if the error was in the dialog already and is only counted.
        """
        for row, entry in enumerate(self._entries):
            if entry.text == text:
                entry.count += 1
                entry.time = datetime.now()
                self._update_item(row)
                if row == self._list.currentRow():
                    self._summary.setText(entry.summary)
                return False

        self._entries.insert(0, ErrorEntry(text))
        self._list.insertItem(0, QListWidgetItem())
        self._update_item(0)
        self._list.setVisible(len(self._entries) > 1)
        if self._list.currentRow() < 0 or not self.isActiveWindow():
            self._list.setCurrentRow(0)
        if len(self._entries) > MAX_ERRORS:
            self._entries.pop()
            self._list.takeItem(MAX_ERRORS)
        return True

    def present(self):
        """Bring the dialog to the front, also in front of an open modal dialog."""
        modal = QApplication.activeModalWidget()
        if modal is not None and modal is not self:
            # A modal dialog blocks every other window but a modal one opened after it.
            self.hide()
            self.setWindowModality(Qt.WindowModality.ApplicationModal)
        if self._details.isVisibleTo(self) and not self._sized_for_details:
            self._sized_for_details = True
            size = ErrorDialog._size
            if (available := available_screen_geometry(widget=self)) is not None:
                size = size.boundedTo(available.size() * 0.9)
            self.resize(size)
        if self.isVisible():
            self.raise_()
            return
        self.show()
        self.raise_()
        self.activateWindow()
        self._details.setFocus()

    def _update_item(self, row: int):
        entry = self._entries[row]
        count = f"{entry.count}× " if entry.count > 1 else ""
        item = self._list.item(row)
        metrics = self._list.fontMetrics()
        width = self._list.width() - 32
        text = metrics.elidedText(
            f"{count}{entry.headline}", Qt.TextElideMode.ElideRight, int(1.6 * width)
        )
        item.setText(text)
        # The view leaves the padding of the theme out when it wraps the text for the height.
        wrapped = metrics.boundingRect(0, 0, width, 1000, Qt.TextFlag.TextWordWrap, text)
        item.setSizeHint(QSize(0, wrapped.height() + 10))
        item.setToolTip(entry.summary)

    @SafeSlot(int)
    def _show_entry(self, row: int):
        if row < 0:
            return
        entry = self._entries[row]
        self._headline.setText(entry.headline)
        self._summary.setText(entry.summary)
        self._reset_copy_button()
        self._unfolded = set()
        if entry.exceptions and entry.exceptions[0].calls:
            origin = entry.exceptions[0].calls.index(entry.exceptions[0].origin)
            self._unfolded.add(f"0/{origin}")
        self._render_details()
        self._details.verticalScrollBar().setValue(0)

    @SafeSlot(QUrl)
    def _on_link_clicked(self, url: QUrl):
        """Fold or unfold a call or a group of library calls."""
        self._unfolded ^= {url.path()}
        position = self._details.verticalScrollBar().value()
        self._render_details()
        self._details.verticalScrollBar().setValue(position)

    @SafeSlot()
    def copy_report(self):
        """Copy the shown error with the versions in use to the clipboard."""
        QApplication.clipboard().setText(self._entries[self._list.currentRow()].report)
        self._copy_button.setText("Copied")
        self._copied_timer.start()

    @SafeSlot()
    def _reset_copy_button(self):
        self._copied_timer.stop()
        self._copy_button.setText("Copy report")

    @SafeSlot(str)
    def apply_theme(self, _theme: str | None = None):
        """Use the colors of the current theme."""
        accent = get_accent_colors().emergency
        self._icon.setPixmap(material_icon("error", size=(28, 28), color=accent, filled=True))
        # Read-only text: a click in it to select or unfold needs no focus frame.
        self._details.setStyleSheet(
            f"QTextBrowser:focus {{ border: 1px solid {self._color('BORDER')}; padding: 4px 6px; }}"
        )
        muted = self._color("MUTED_FG")
        self._summary.setStyleSheet(f"color: {muted};")
        if self._entries:
            self._render_details()

    def closeEvent(self, event):  # pylint: disable=invalid-name
        """Open the next dialog at the size of this one."""
        if self._sized_for_details:
            ErrorDialog._size = self.size()
        super().closeEvent(event)

    ########################################
    # Details as HTML
    ########################################

    def _color(self, key: str) -> str:
        theme = getattr(QApplication.instance(), "theme", None)
        return theme_color(theme, key, self.palette().text().color()).name()

    def _render_details(self):
        entry = self._entries[self._list.currentRow()]
        blocks = []
        if entry.message_rest:
            blocks.append(
                self._message_html(entry.message_rest, code=TRACEBACK_START in entry.message)
            )
        for index, exception in enumerate(entry.exceptions):
            if index:
                blocks.append(self._exception_html(exception))
            blocks.extend(self._calls_html(index, exception.calls))
        self._details.setHtml("".join(blocks))
        self._details.setVisible(bool(blocks))

    @staticmethod
    def _message_html(message: str, code: bool) -> str:
        font = _code_style() if code else ""
        return (
            f'<p style="white-space: pre-wrap; margin: 4px 0 14px 0; {font}">{escape(message)}</p>'
        )

    def _exception_html(self, exception: ParsedException) -> str:
        message = f": {escape(exception.message)}" if exception.message else ""
        return (
            '<p style="white-space: pre-wrap; margin: 18px 0 6px 0;">'
            f'<span style="color: {self._color("MUTED_FG")};">{exception.relation} </span>'
            f"<b>{escape(exception.name)}</b>{message}</p>"
        )

    def _calls_html(self, index: int, calls: list[ParsedCall]) -> list[str]:
        """The calls of an exception, the last one first, with library calls folded to a line."""
        blocks = []
        library: list[tuple[str, ParsedCall]] = []

        def add_library_calls():
            if not library:
                return
            key = f"{index}/library-{library[0][0]}"
            unfolded = key in self._unfolded
            number = f"{len(library)} library call{'s' if len(library) > 1 else ''}"
            blocks.append(self._line_html(key, unfolded, muted=number))
            if unfolded:
                blocks.extend(self._call_html(f"{index}/{call}", item) for call, item in library)
            library.clear()

        for number, call in reversed(list(enumerate(calls))):
            if call.is_library:
                library.append((str(number), call))
                continue
            add_library_calls()
            blocks.append(self._call_html(f"{index}/{number}", call))
        add_library_calls()
        return blocks

    def _line_html(self, key: str, unfolded: bool, text: str = "", muted: str = "") -> str:
        arrow = "▾" if unfolded else "▸"
        muted_color = self._color("MUTED_FG")
        return (
            '<p style="margin: 6px 0 2px 0;">'
            f'<a href="{key}" style="text-decoration: none; color: {self._color("FG")};">'
            f'<span style="color: {muted_color};">{arrow}&nbsp;&nbsp;</span>'
            f"<b>{escape(text)}</b>"
            f'<span style="color: {muted_color};">{escape(muted)}</span></a></p>'
        )

    def _call_html(self, key: str, call: ParsedCall) -> str:
        unfolded = key in self._unfolded
        header = self._line_html(
            key, unfolded, text=call.function, muted=f"  {call.short_file}:{call.line}"
        )
        if not unfolded:
            code = escape(call.code)
            return f'{header}<p style="margin: 0 0 0 22px; {_code_style()}">{code}</p>'
        lines = call.source()
        if not lines:
            return header
        number_width = QFontMetrics(_code_font()).horizontalAdvance(f"{lines[-1][0]}") + 20
        muted = self._color("MUTED_FG")
        panel = QColor(self._color("PANEL_BG"))
        marked = _mix(panel, get_accent_colors().emergency, 0.2)
        rows = []
        for number, text in lines:
            code = escape(text).replace(" ", "&nbsp;") or "&nbsp;"
            rows.append(
                f'<tr bgcolor="{(marked if number == call.line else panel).name()}">'
                f'<td width="{number_width}" align="right" style="color: {muted};">{number}</td>'
                f'<td style="padding-left: 12px;">{code}</td></tr>'
            )
        return (
            f'{header}<table width="100%" cellspacing="0" cellpadding="1"'
            f' style="margin: 4px 0 6px 22px; {_code_style()}">{"".join(rows)}</table>'
        )


def _mix(color: QColor, other: QColor, amount: float) -> QColor:
    pairs = zip(color.getRgb()[:3], other.getRgb()[:3])
    return QColor(*(round(a + (b - a) * amount) for a, b in pairs))


def _code_font() -> QFont:
    font = QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont)
    font.setPixelSize(12)
    return font


def _code_style() -> str:
    font = _code_font()
    return f"font-family: '{font.family()}'; font-size: {font.pixelSize()}px;"
