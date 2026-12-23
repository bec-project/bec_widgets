"""Small parts shared by the profile window and the profile dialogs."""

from __future__ import annotations

from bec_qthemes import crisp_pixmap, theme_colors
from qtpy.QtCore import QDateTime, QRectF, QSize, Qt
from qtpy.QtGui import QPainter, QPainterPath, QPalette, QPixmap
from qtpy.QtWidgets import QApplication, QHBoxLayout, QLabel, QSizePolicy, QWidget

from bec_widgets.utils.error_popups import SafeConnect, SafeSlot
from bec_widgets.widgets.progress.stage_bar import Tone
from bec_widgets.widgets.services.bec_queue.queue_ui import StatusIcon


def relative_time(iso: str, now: QDateTime | None = None) -> str:
    """
    Tell how long ago something happened, such as "3 h ago".

    Args:
        iso(str): Time in ISO 8601 format, in UTC.
        now(QDateTime | None): The time to compare with. Defaults to the current time.

    Returns:
        str: The time in words, or an empty string if it cannot be read.
    """
    time = QDateTime.fromString(iso, Qt.DateFormat.ISODate)
    if not time.isValid():
        return ""
    seconds = max(0, time.secsTo(now or QDateTime.currentDateTimeUtc()))
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{seconds // 60} min ago"
    if seconds < 86400:
        return f"{seconds // 3600} h ago"
    if seconds < 14 * 86400:
        days = seconds // 86400
        return "1 day ago" if days == 1 else f"{days} days ago"
    return time.toLocalTime().toString("d MMM yyyy")


def absolute_time(iso: str) -> str:
    """
    Format a time for reading, such as "9 Oct 2026, 14:02".

    Args:
        iso(str): Time in ISO 8601 format, in UTC.

    Returns:
        str: The local time, or an empty string if it cannot be read.
    """
    time = QDateTime.fromString(iso, Qt.DateFormat.ISODate)
    return time.toLocalTime().toString("d MMM yyyy, HH:mm") if time.isValid() else ""


class HintLine(QWidget):
    """A line of text with an icon for its tone, below a field or as the status of a window."""

    _ICONS = {Tone.OK: "check_circle", Tone.WARN: "warning", Tone.BAD: "error"}

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.tone = Tone.NEUTRAL
        self._icon = StatusIcon(self)
        self._label = QLabel(self)
        self._label.setWordWrap(True)
        self._label.setTextFormat(Qt.TextFormat.PlainText)
        # On the height of the icon, also with a second line
        self._label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self._label.setContentsMargins(0, 2, 0, 0)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        layout.addWidget(self._icon, 0, Qt.AlignmentFlag.AlignTop)
        layout.addWidget(self._label, 1)
        self._icon.hide()
        theme = getattr(QApplication.instance(), "theme", None)
        if theme is not None:
            SafeConnect(self, theme.theme_changed, self._update_theme)

    def text(self) -> str:
        """The shown text."""
        return self._label.text()

    def set_hint(self, text: str, tone: Tone = Tone.NEUTRAL) -> None:
        """
        Show a text.

        Args:
            text(str): The text.
            tone(Tone): Neutral text is muted and has no icon.
        """
        self.tone = tone
        self._label.setText(text)
        icon = self._ICONS.get(tone)
        self._icon.setVisible(icon is not None)
        if icon is not None:
            self._icon.set_status(icon, tone, "")
        neutral = tone == Tone.NEUTRAL
        self._label.setForegroundRole(
            QPalette.ColorRole.PlaceholderText if neutral else QPalette.ColorRole.WindowText
        )

    @SafeSlot(str)
    def _update_theme(self, _theme: str) -> None:
        self._icon.refresh_style()


class PreviewPanel(QWidget):
    """
    A picture of a layout, scaled to the panel, or a text if there is none.

    Args:
        pixmap(QPixmap | None): The picture.
        parent(QWidget | None): Parent widget.
    """

    _RADIUS = 6
    _ICON_SIZE = 32

    def __init__(self, pixmap: QPixmap | None = None, parent: QWidget | None = None):
        super().__init__(parent)
        self._pixmap: QPixmap | None = None
        self.placeholder = "No picture yet"
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(160, 100)
        self.set_pixmap(pixmap)

    def sizeHint(self) -> QSize:  # pylint: disable=invalid-name
        """Size without a layout that asks for another one."""
        return QSize(320, 200)

    def pixmap(self) -> QPixmap | None:
        """The shown picture."""
        return self._pixmap

    def set_pixmap(self, pixmap: QPixmap | None, placeholder: str = "No picture yet") -> None:
        """
        Show another picture.

        Args:
            pixmap(QPixmap | None): The picture.
            placeholder(str): The text to show without a picture.
        """
        self._pixmap = pixmap if pixmap is not None and not pixmap.isNull() else None
        self.placeholder = placeholder
        self.update()

    def paintEvent(self, _event) -> None:  # pylint: disable=invalid-name
        """Paint the picture or the text in a rounded frame."""
        colors = theme_colors()
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )
        frame = QRectF(self.rect())
        if self._pixmap is not None:
            size = self._pixmap.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
            frame = QRectF(0, 0, size.width(), size.height())
            frame.moveCenter(QRectF(self.rect()).center())
        frame.adjust(0.5, 0.5, -0.5, -0.5)
        outline = QPainterPath()
        outline.addRoundedRect(frame, self._RADIUS, self._RADIUS)
        if self._pixmap is not None:
            painter.setClipPath(outline)
            painter.drawPixmap(frame, self._pixmap, QRectF(self._pixmap.rect()))
            painter.setClipping(False)
        else:
            self._paint_placeholder(painter, frame, colors["muted"])
        painter.setPen(colors["border"])
        painter.drawPath(outline)
        painter.end()

    def _paint_placeholder(self, painter: QPainter, frame: QRectF, color) -> None:
        size = self._ICON_SIZE
        text_height = painter.fontMetrics().height()
        top = frame.center().y() - (size + 6 + text_height) / 2
        icon = crisp_pixmap("dashboard", size, color, widget=self)
        painter.drawPixmap(round(frame.center().x() - size / 2), round(top), icon)
        painter.setPen(color)
        text_rect = QRectF(frame.left(), top + size + 6, frame.width(), text_height)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, self.placeholder)
