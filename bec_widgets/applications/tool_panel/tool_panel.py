"""
The tool panel of the main window: the scan queue, the BEC status, the beamline states and the
notifications next to every view. Pinned tools stay on screen, the others wait in a drawer that
folds to one strip of tabs. Every tool has a pill in the status bar that opens it here.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Callable

from bec_lib.logger import bec_logger
from bec_qthemes import crisp_icon, crisp_pixmap, css, theme_colors
from qtpy.QtCore import (
    QEvent,
    QPoint,
    QPointF,
    QRect,
    QSettings,
    QSize,
    Qt,
    QVariantAnimation,
    Signal,
)
from qtpy.QtGui import QAction, QColor, QFont, QFontMetrics, QPainter, QPen
from qtpy.QtWidgets import (
    QAbstractButton,
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.applications.tool_panel.panel_state import MIN_WIDTH, PanelState
from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.widgets.containers.main_window.addons.status_pill import (
    StatusPillItem,
    ToolIndicator,
    ToolSeverity,
)
from bec_widgets.widgets.progress.scan_progressbar.scan_ui import ElidedLabel
from bec_widgets.widgets.services.bec_queue.queue_ui import IconButton, MoreButton

logger = bec_logger.logger

SETTINGS_KEY = "tool_panel/state"
SIDE_BY_SIDE_WIDTH = 720  # from here on the pinned tools and the open drawer are next to each other
HEADER_HEIGHT = 36
MIN_TOOL_HEIGHT = 150
GAP = 8  # px around the cards, as between the docks of the dock area


def theme_color(name: str, fallback: str) -> QColor:
    """A colour of the theme by its token, for the few that theme_colors() does not have."""
    theme = getattr(QApplication.instance(), "theme", None)
    return theme.color(name, fallback) if theme is not None else QColor(fallback)


def dot_color(indicator: ToolIndicator) -> QColor | None:
    """The colour of the dot on a tab: only something that needs a look has one."""
    colors = theme_colors()
    return {ToolSeverity.WARNING: colors["warn"], ToolSeverity.CRITICAL: colors["bad"]}.get(
        ToolSeverity(indicator.severity)
    )


@dataclass(frozen=True, eq=False)
class PanelTool:
    """
    A tool of the panel.

    Args:
        name(str): Key of the tool in the saved layout.
        title(str): Title in its header.
        short(str): Label of its tab.
        icon(str): Material icon name.
        item(StatusPillItem): Its pill in the status bar. The indicator of the pill also feeds the
            header and the tab; its DOCK_WIDGET is what "Open in dock area" adds.
        create_content(Callable[[QWidget], QWidget]): Builds the full widget for a parent, the
            first time the tool is shown.
    """

    name: str
    title: str
    short: str
    icon: str
    item: StatusPillItem
    create_content: Callable[[QWidget], QWidget]

    @property
    def dock_widget(self) -> str | None:
        """Class name of the widget for the dock area; None if it only lives in the panel."""
        return self.item.DOCK_WIDGET


class PanelButton(IconButton):
    """An icon button of the panel whose icon follows a state."""

    def set_icon_name(self, icon: str, tooltip: str) -> None:
        """Show another icon and tooltip."""
        if tooltip != self.toolTip():
            self.setToolTip(tooltip)
            self.setAccessibleName(tooltip)
        if icon != self._icon_name:
            self._icon_name = icon
            self.refresh_style()


class ToolHeader(QFrame):
    """
    The header of a pinned tool. Dragging it moves the tool among the pinned ones, as Alt+Up and
    Alt+Down do while it has the keyboard focus.
    """

    dragged = Signal(QPoint)  # global position of the mouse
    move_requested = Signal(int)  # -1 up, 1 down
    fold_requested = Signal()
    menu_requested = Signal(QPoint)

    FLASH_MS = 700

    def __init__(self, tool: PanelTool, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("tool_header")
        self.setFixedHeight(HEADER_HEIGHT)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setAccessibleName(tool.title)
        self._tool = tool
        self._press: QPoint | None = None
        self._dragging = False
        self._folded = False
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 4, 0)
        layout.setSpacing(2)
        self._icon = QLabel(self)
        self._title = QLabel(tool.title, self)
        self._title.setStyleSheet("font-weight: 600;")
        # the content says the same in full: the summary is for the folded tool
        self.summary = ElidedLabel("", self)
        self.dock_button = PanelButton("dashboard_customize", "Open in dock area", parent=self)
        self.dock_button.setVisible(bool(tool.dock_widget))
        self.pin_button = PanelButton(
            "keep_off", "Unpin: move it into the drawer below", parent=self
        )
        self.fold_button = PanelButton("expand_less", "Fold", parent=self)
        self.close_button = PanelButton("close", "Remove from the panel", parent=self)
        layout.addWidget(self._icon)
        layout.addSpacing(4)
        layout.addWidget(self._title)
        layout.addSpacing(6)
        layout.addWidget(self.summary, 1)
        for button in (self.dock_button, self.pin_button, self.fold_button, self.close_button):
            layout.addWidget(button)
        self._flash = QVariantAnimation(self)
        self._flash.setDuration(self.FLASH_MS)
        self._flash.setStartValue(0.30)
        self._flash.setEndValue(0.0)
        self._flash.valueChanged.connect(lambda _value: self.update())
        self.refresh_style()

    @property
    def flashing(self) -> bool:
        """Whether the header lights up at the moment."""
        return self._flash.state() == QVariantAnimation.State.Running

    def flash(self) -> None:
        """Light up for a moment, to show where the tool is."""
        self._flash.stop()
        self._flash.start()

    def stop(self) -> None:
        """Stop the animation (before deletion)."""
        self._flash.stop()

    def set_folded(self, folded: bool) -> None:
        """Show the state of the tool while its content is folded away."""
        self._folded = folded
        self.fold_button.set_icon_name(
            "expand_more" if folded else "expand_less", "Unfold" if folded else "Fold"
        )
        self.set_indicator(self._tool.item.indicator)

    def set_indicator(self, indicator: ToolIndicator) -> None:
        """Follow the pill of the tool."""
        text = " · ".join(t for t in (indicator.summary, indicator.badge) if t)
        self.summary.setText(text if self._folded else "")
        color = dot_color(indicator) or theme_colors()["muted"]
        self.summary.setStyleSheet(f"color: {css(color)};")

    def refresh_style(self) -> None:
        """Re-read the theme colours."""
        self._icon.setPixmap(crisp_pixmap(self._tool.icon, 18, theme_colors()["fg"], widget=self))
        for button in (self.dock_button, self.pin_button, self.fold_button, self.close_button):
            button.refresh_style()
        self.set_indicator(self._tool.item.indicator)
        self.update()

    # pylint: disable=invalid-name
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._press = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._press is None:
            return
        pos = event.globalPosition().toPoint()
        distance = (pos - self._press).manhattanLength()
        if not self._dragging and distance >= QApplication.startDragDistance():
            self._dragging = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            self.update()
        if self._dragging:
            self.dragged.emit(pos)

    def mouseReleaseEvent(self, _event):
        self._press = None
        if self._dragging:
            self._dragging = False
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            self.update()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.fold_requested.emit()

    def contextMenuEvent(self, event):
        self.menu_requested.emit(event.globalPos())

    def keyPressEvent(self, event):
        step = {Qt.Key.Key_Up: -1, Qt.Key.Key_Down: 1}.get(event.key())
        if step is not None and event.modifiers() & Qt.KeyboardModifier.AltModifier:
            self.move_requested.emit(step)
            return
        super().keyPressEvent(event)

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.update()

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.update()

    def paintEvent(self, _event):
        colors = theme_colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        tint = self._flash.currentValue() if self.flashing else 0.12 if self._dragging else 0.0
        if tint:
            fill = QColor(colors["primary"])
            fill.setAlphaF(tint)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(fill)
            painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 7, 7)
        if self.hasFocus():
            painter.setPen(QPen(colors["primary"], 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(QRect(self.rect()).adjusted(1, 1, -2, -2), 7, 7)
        if not self._folded:
            painter.setPen(QPen(theme_color("CARD_EDGE", colors["border"].name()), 1))
            y = self.height() - 0.5
            painter.drawLine(QPointF(5, y), QPointF(self.width() - 5, y))
        painter.end()

    # pylint: enable=invalid-name


class ToolSection(QFrame):
    """A tool with its header. In the drawer only the content is shown: the tab is the header."""

    def __init__(self, tool: PanelTool, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("tool_section")
        self.tool = tool
        self.content: QWidget | None = None
        self.in_drawer = False
        self.folded = False
        self.header = ToolHeader(tool, self)
        self.body = QWidget(self)
        self._body_layout = QVBoxLayout(self.body)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 4)
        layout.setSpacing(0)
        layout.addWidget(self.header)
        layout.addWidget(self.body, 1)

    def build_content(self) -> None:
        """Create the full widget, once."""
        if self.content is None:
            self.content = self.tool.create_content(self.body)
            self._body_layout.addWidget(self.content)
            self.content.show()

    def drop_content(self) -> None:
        """Close the full widget, e.g. when the tool was taken out of the panel."""
        content, self.content = self.content, None
        if content is not None:
            content.close()
            content.setParent(None)
            content.deleteLater()

    def set_place(self, in_drawer: bool, folded: bool = False) -> None:
        """Dress the section for the drawer or as a pinned card, folded or not."""
        self.in_drawer = in_drawer
        self.folded = folded and not in_drawer
        self.header.setVisible(not in_drawer)
        self.header.set_folded(self.folded)
        self.body.setVisible(not self.folded)
        margins = (0, 0, 0, 0) if in_drawer else (1, 1, 1, 1 if self.folded else 4)
        self.layout().setContentsMargins(*margins)
        if self.folded:
            self.setFixedHeight(HEADER_HEIGHT + 2)
        else:
            # an own minimum, or a tool that wants more would push the window beyond the screen
            self.setMinimumHeight(0 if in_drawer else MIN_TOOL_HEIGHT)
            self.setMaximumHeight(16777215)


class DrawerTab(QAbstractButton):
    """A tab of the drawer: icon, label and a dot when the tool needs a look."""

    dragged = Signal(QPoint)
    menu_requested = Signal(QPoint)

    PAD = 8
    ICON = 18

    def __init__(self, tool: PanelTool, parent: QWidget | None = None):
        super().__init__(parent)
        self.tool = tool
        self.setText(tool.short)
        self.setAccessibleName(tool.title)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(HEADER_HEIGHT)
        self._active = False
        self._compact = False
        self._dot: QColor | None = None
        self._press: QPoint | None = None
        self._dragging = False
        self.set_indicator(tool.item.indicator)

    @property
    def active(self) -> bool:
        """Whether the drawer is open on this tool."""
        return self._active

    @property
    def dot(self) -> QColor | None:
        """The colour of the dot, or None without one."""
        return self._dot

    def set_active(self, active: bool) -> None:
        """Mark the tab as the open one."""
        self._active = active
        self.set_indicator(self.tool.item.indicator)
        self.update()

    def set_compact(self, compact: bool) -> None:
        """Leave out the label when the strip is too narrow."""
        if compact != self._compact:
            self._compact = compact
            self.updateGeometry()
            self.update()

    def set_indicator(self, indicator: ToolIndicator) -> None:
        """Follow the pill of the tool."""
        dot = dot_color(indicator)
        if (dot is None) != (self._dot is None):
            self.updateGeometry()
        self._dot = dot
        state = " · ".join(t for t in (indicator.summary, indicator.badge) if t)
        action = "Click to fold the drawer" if self._active else "Click to open"
        tooltip = f"{self.tool.title}: {state}\n{action}"
        if tooltip != self.toolTip():
            self.setToolTip(tooltip)
        self.update()

    def _font(self) -> QFont:
        font = QFont(self.font())
        font.setWeight(QFont.Weight.DemiBold)  # also for the width: opening a tab moves nothing
        return font

    def width_for(self, compact: bool) -> int:
        """The width of the tab with or without its label."""
        width = 2 * self.PAD + self.ICON
        if not compact:
            width += 5 + QFontMetrics(self._font()).horizontalAdvance(self.text())
        return width + (12 if self._dot is not None else 0)

    # pylint: disable=invalid-name
    def sizeHint(self) -> QSize:
        return QSize(self.width_for(self._compact), HEADER_HEIGHT)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._press = event.globalPosition().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._press is None:
            return
        pos = event.globalPosition().toPoint()
        distance = (pos - self._press).manhattanLength()
        if self._dragging or distance >= QApplication.startDragDistance():
            self._dragging = True
            self.setDown(False)  # the release after a drag is no click
            self.dragged.emit(pos)

    def mouseReleaseEvent(self, event):
        self._press = None
        if self._dragging:
            self._dragging = False
            self.setDown(False)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def contextMenuEvent(self, event):
        self.menu_requested.emit(event.globalPos())

    def paintEvent(self, _event):
        colors = theme_colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.underMouse() and not self._active:
            hover = QColor(colors["fg"])
            hover.setAlphaF(0.07)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(hover)
            painter.drawRoundedRect(self.rect().adjusted(1, 4, -1, -4), 6, 6)
        color = colors["fg"] if self._active else theme_color("MUTED_FG", colors["fg"].name())
        icon = crisp_pixmap(self.tool.icon, self.ICON, color, widget=self)
        top = (self.height() - self.ICON) / 2
        painter.drawPixmap(QPointF(self.PAD, top), icon)
        x = self.PAD + self.ICON + 5
        if not self._compact:
            font = self._font() if self._active else self.font()
            painter.setFont(font)
            painter.setPen(color)
            rect = QRect(x, 0, self.width() - x, self.height())
            painter.drawText(rect, int(Qt.AlignmentFlag.AlignVCenter), self.text())
        if self._dot is not None:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(self._dot)
            painter.drawEllipse(QPointF(self.width() - self.PAD - 3.5, self.height() / 2), 3.5, 3.5)
        if self._active:
            painter.setPen(QPen(colors["fg"], 2))
            y = self.height() - 1
            painter.drawLine(QPointF(2, y), QPointF(self.width() - 2, y))
        painter.end()

    # pylint: enable=invalid-name


class ToolDrawer(QFrame):
    """The drawer: a strip of tabs with the actions of the open tool, and its content."""

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("tool_drawer")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        self.strip = QWidget(self)
        self.strip.setFixedHeight(HEADER_HEIGHT)
        strip = QHBoxLayout(self.strip)
        strip.setContentsMargins(5, 0, 4, 0)
        strip.setSpacing(2)
        self.tabs_layout = QHBoxLayout()
        self.tabs_layout.setSpacing(2)
        strip.addLayout(self.tabs_layout)
        strip.addStretch(1)
        self.dock_button = PanelButton("dashboard_customize", "Open in dock area", parent=self)
        self.pin_button = PanelButton("keep", "Pin: keep it on screen", parent=self)
        self.fold_button = PanelButton("expand_less", "Open the drawer", parent=self)
        self.buttons = (self.dock_button, self.pin_button, self.fold_button)
        for button in self.buttons:
            strip.addWidget(button)
        layout.addWidget(self.strip)
        self.line = QFrame(self)
        self.line.setFixedHeight(1)
        layout.addWidget(self.line)
        self.pages = QStackedWidget(self)
        layout.addWidget(self.pages, 1)
        self.tabs: list[DrawerTab] = []

    def set_tabs(self, tabs: list[DrawerTab]) -> None:
        """Show these tabs, in this order."""
        for tab in self.tabs:
            if tab not in tabs:
                self.tabs_layout.removeWidget(tab)
                tab.hide()
        for index, tab in enumerate(tabs):
            if self.tabs_layout.indexOf(tab) != index:
                self.tabs_layout.removeWidget(tab)
                self.tabs_layout.insertWidget(index, tab)
            tab.show()
        self.tabs = list(tabs)
        self.fit_tabs()

    def set_open(self, tool: PanelTool | None) -> None:
        """Unfold the drawer on a tool, or fold it to the strip (None)."""
        is_open = tool is not None
        self.pages.setVisible(is_open)
        self.line.setVisible(is_open)
        self.pin_button.setVisible(is_open)
        self.dock_button.setVisible(is_open and bool(tool.dock_widget))
        self.fold_button.set_icon_name(
            "expand_more" if is_open else "expand_less",
            "Fold the drawer" if is_open else "Open the drawer",
        )
        for tab in self.tabs:
            tab.set_active(is_open and tab.tool is tool)
        if is_open:
            self.setMinimumHeight(MIN_TOOL_HEIGHT)
            self.setMaximumHeight(16777215)
        else:
            self.setFixedHeight(HEADER_HEIGHT + 2)
        self.fit_tabs()

    def fit_tabs(self) -> None:
        """Drop the labels of the closed tabs when they do not all fit next to the buttons."""
        shown = [button for button in self.buttons if not button.isHidden()]
        room = self.width() - 14 - sum(button.width() + 2 for button in shown)
        compact = sum(tab.width_for(False) + 2 for tab in self.tabs) > room
        for tab in self.tabs:
            tab.set_compact(compact and not tab.active)

    def resizeEvent(self, event):  # pylint: disable=invalid-name
        super().resizeEvent(event)
        self.fit_tabs()

    def refresh_style(self) -> None:
        """Re-read the theme colours."""
        edge = theme_color("CARD_EDGE", theme_colors()["border"].name())
        self.line.setStyleSheet(f"background: {css(edge)}; border: none; margin: 0px 4px;")
        for button in self.buttons:
            button.refresh_style()
        for tab in self.tabs:
            tab.set_indicator(tab.tool.item.indicator)


class ToolPanel(BECWidget, QWidget):
    """
    The panel at the right edge of the main window with the tools that belong to every view.

    Pinned tools share the height, one under the other. The other tools are tabs of the drawer
    below them: a click on a tab, or on the pill of the tool in the status bar, opens the drawer
    on it and a second click folds it again. From SIDE_BY_SIDE_WIDTH on the open drawer sits
    next to the pinned tools. The layout is saved per user.

    Signals:
        open_changed(bool): The panel was opened or closed.
        dock_requested(str): "Open in dock area" was clicked; the class name of the widget.
        layout_changed(): Another set of tools is on screen, or the panel has a new width.
    """

    RPC = False
    PLUGIN = False

    open_changed = Signal(bool)
    dock_requested = Signal(str)
    layout_changed = Signal()

    PILL_HINT = "Click to show it in the tool panel"

    def __init__(
        self,
        tools: list[PanelTool],
        pinned: list[str],
        parent: QWidget | None = None,
        settings: Callable[[], QSettings] | None = None,
        **kwargs,
    ):
        super().__init__(parent=parent, **kwargs)
        self.setObjectName("tool_panel")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setMinimumWidth(MIN_WIDTH)
        self.tools = {tool.name: tool for tool in tools}
        self._default_pinned = list(pinned)
        self._settings_factory = settings
        self.state = self._load_state()
        self._before_click: PanelState | None = None
        self._was_open = self.state.is_open

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self._build_header()
        layout.addWidget(self.header)

        self.canvas = QWidget(self)
        self.canvas.setObjectName("tool_canvas")
        canvas = QVBoxLayout(self.canvas)
        canvas.setContentsMargins(GAP, GAP, GAP, GAP)
        self.splitter = QSplitter(Qt.Orientation.Vertical, self.canvas)
        self.splitter.setObjectName("tool_splitter")
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(GAP)
        self.upper = QWidget(self.splitter)
        upper = QVBoxLayout(self.upper)
        upper.setContentsMargins(0, 0, 0, 0)
        upper.setSpacing(0)
        self.pins = QSplitter(Qt.Orientation.Vertical, self.upper)
        self.pins.setObjectName("tool_splitter")
        self.pins.setChildrenCollapsible(False)
        self.pins.setHandleWidth(GAP)
        upper.addWidget(self.pins, 1)
        self.placeholder = QLabel(self.upper)
        self.placeholder.setWordWrap(True)
        self.placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        upper.addWidget(self.placeholder, 1)
        self.drawer = ToolDrawer(self.splitter)
        self.splitter.addWidget(self.upper)
        self.splitter.addWidget(self.drawer)
        canvas.addWidget(self.splitter)
        layout.addWidget(self.canvas, 1)

        self.sections: dict[str, ToolSection] = {}
        self.tabs: dict[str, DrawerTab] = {}
        for tool in tools:
            self._add_tool(tool)
        self.splitter.splitterMoved.connect(self._on_drawer_moved)
        self.pins.splitterMoved.connect(self._on_pins_moved)
        self.drawer.fold_button.clicked.connect(self._on_drawer_fold)
        self.drawer.pin_button.clicked.connect(lambda: self.pin(self.state.active))
        self.drawer.dock_button.clicked.connect(lambda: self._request_dock(self.state.active))
        self.apply_theme("")
        self._render()

    ################################################################################
    # Building
    ################################################################################

    def _build_header(self) -> None:
        self.header = QFrame(self)
        self.header.setObjectName("tool_panel_header")
        self.header.setFixedHeight(44)
        layout = QHBoxLayout(self.header)
        layout.setContentsMargins(GAP + 10, 0, GAP + 4, 0)
        layout.setSpacing(4)
        title = QLabel("Tools", self.header)
        title.setStyleSheet("font-weight: 600;")
        layout.addWidget(title)
        layout.addStretch(1)
        self.menu_button = MoreButton("Choose the tools of the panel", self.header)
        self.menu = QMenu(self.menu_button)
        self.menu.aboutToShow.connect(self._fill_menu)
        self.menu_button.setMenu(self.menu)
        layout.addWidget(self.menu_button)
        self.close_button = PanelButton(
            "right_panel_close", "Hide the tool panel (Ctrl+Shift+D)", parent=self.header
        )
        self.close_button.clicked.connect(lambda: self.set_open(False))
        layout.addWidget(self.close_button)

    def _add_tool(self, tool: PanelTool) -> None:
        name = tool.name
        section = ToolSection(tool, self.upper)
        section.hide()
        header = section.header
        header.dock_button.clicked.connect(lambda: self._request_dock(name))
        header.pin_button.clicked.connect(lambda: self.unpin(name))
        header.fold_button.clicked.connect(lambda: self.toggle_fold(name))
        header.fold_requested.connect(lambda: self.toggle_fold(name))
        header.close_button.clicked.connect(lambda: self.remove_tool(name))
        header.dragged.connect(lambda pos: self._drag_pinned(name, pos))
        header.move_requested.connect(lambda step: self._move_by(name, step))
        header.menu_requested.connect(lambda pos: self._show_tool_menu(name, pos))
        tab = DrawerTab(tool, self.drawer.strip)
        tab.hide()
        tab.clicked.connect(lambda: self.toggle_tab(name))
        tab.dragged.connect(lambda pos: self._drag_tab(name, pos))
        tab.menu_requested.connect(lambda pos: self._show_tool_menu(name, pos))
        self.sections[name] = section
        self.tabs[name] = tab
        tool.item.indicator_changed.connect(header.set_indicator)
        tool.item.indicator_changed.connect(tab.set_indicator)
        tool.item.indicator_changed.connect(self._on_indicator_changed)
        tool.item.set_click_handler(lambda: self.click_tool(name), self.PILL_HINT)
        # a double-click docks the widget: its first click must not change the panel
        tool.item.dock_requested.connect(self._undo_click)

    @SafeSlot(object)
    def _on_indicator_changed(self, _indicator: ToolIndicator) -> None:
        self.drawer.fit_tabs()  # a dot needs room

    @SafeSlot()
    def _fill_menu(self, *_args) -> None:
        self.menu.clear()
        for name, tool in self.tools.items():
            action = QAction(crisp_icon(tool.icon, 18, theme_colors()["fg"]), tool.title, self.menu)
            action.setCheckable(True)
            action.setChecked(name not in self.state.removed)
            action.triggered.connect(
                lambda checked, n=name: self.show_tool(n) if checked else self.remove_tool(n)
            )
            self.menu.addAction(action)
        self.menu.addSeparator()
        self.menu.addAction("Reset layout").triggered.connect(self.reset_layout)

    def tool_menu(self, name: str) -> QMenu:
        """The right-click menu of a header or a tab."""
        menu = QMenu(self)
        pinned = name in self.state.pinned
        tools = self.state.pinned if pinned else self.state.tabs
        index = tools.index(name)
        if pinned:
            menu.addAction("Unpin").triggered.connect(lambda: self.unpin(name))
        else:
            menu.addAction("Pin").triggered.connect(lambda: self.pin(name))
        for text, step in (
            (("Move up", -1), ("Move down", 1))
            if pinned
            else (("Move left", -1), ("Move right", 1))
        ):
            action = menu.addAction(text)
            action.setEnabled(0 <= index + step < len(tools))
            action.triggered.connect(lambda _checked=False, s=step: self._move_by(name, s))
        menu.addSeparator()
        if self.tools[name].dock_widget:
            menu.addAction("Open in dock area").triggered.connect(lambda: self._request_dock(name))
        menu.addAction("Remove from the panel").triggered.connect(lambda: self.remove_tool(name))
        return menu

    def _show_tool_menu(self, name: str, pos: QPoint) -> None:
        menu = self.tool_menu(name)
        menu.exec(pos)
        menu.deleteLater()

    ################################################################################
    # Settings
    ################################################################################

    def _settings(self) -> QSettings:
        if self._settings_factory is not None:
            return self._settings_factory()
        # pylint: disable=import-outside-toplevel
        from bec_widgets.widgets.containers.dock_area.profile_utils import _app_settings

        return _app_settings()

    def _load_state(self) -> PanelState:
        text = ""
        try:
            text = self._settings().value(SETTINGS_KEY, "", type=str)
        except Exception:  # pylint: disable=broad-except
            logger.debug("Could not read the layout of the tool panel")
        names = list(self.tools)
        if not text:
            return PanelState.default(names, self._default_pinned)
        return PanelState.from_json(text, names, self._default_pinned)

    def _save_state(self) -> None:
        try:
            settings = self._settings()
            settings.setValue(SETTINGS_KEY, self.state.to_json())
            settings.sync()
        except Exception:  # pylint: disable=broad-except
            logger.debug("Could not save the layout of the tool panel")

    ################################################################################
    # What the user can do
    ################################################################################

    def click_tool(self, name: str) -> None:
        """What a click on the pill of a tool does: show it, or fold the drawer it is open in."""
        self._before_click = copy.deepcopy(self.state)
        shown = self.state.on_screen(name)
        self.state.click(name)
        self._changed()
        if shown and name in self.state.pinned:
            self.sections[name].header.flash()  # it stays where it is: show where

    @SafeSlot()
    def _undo_click(self, *_args) -> None:
        state, self._before_click = self._before_click, None
        if state is not None:
            self.state = state
            self._changed()

    def show_tool(self, name: str) -> None:
        """Open the panel on a tool; one that was removed comes back into the drawer."""
        if not self.state.on_screen(name):
            self.state.click(name)
        self._changed()

    def toggle_tab(self, name: str) -> None:
        """Open a tool in the drawer, or fold the drawer if it is open on it."""
        self.state.toggle_tab(name)
        self._changed()

    def pin(self, name: str) -> None:
        """Keep a tool on screen, below the pinned ones."""
        self.state.pin(name)
        self._changed()
        self.sections[name].header.flash()

    def unpin(self, name: str) -> None:
        """Move a pinned tool into the drawer."""
        self.state.unpin(name)
        self._changed()

    def toggle_fold(self, name: str) -> None:
        """Fold a pinned tool to its header, or unfold it."""
        self.state.toggle_fold(name)
        self._changed()

    def remove_tool(self, name: str) -> None:
        """Take a tool out of the panel; its pill brings it back."""
        self.state.remove(name)
        self._changed()

    def reset_layout(self) -> None:
        """Back to the layout of a new user; the width stays."""
        width = self.state.width
        self.state = PanelState.default(list(self.tools), self._default_pinned)
        self.state.width = width
        self._changed()

    @SafeSlot(bool)
    def set_open(self, is_open: bool) -> None:
        """Show or hide the panel."""
        if is_open != self.state.is_open:
            self.state.is_open = is_open
            self._changed()

    def _request_dock(self, name: str | None) -> None:
        tool = self.tools.get(name)
        if tool is not None and tool.dock_widget:
            self.dock_requested.emit(tool.dock_widget)

    def _on_drawer_fold(self) -> None:
        self.toggle_tab(self.state.active)

    ################################################################################
    # Moving tools
    ################################################################################

    def _move_by(self, name: str, step: int) -> None:
        tools = self.state.pinned if name in self.state.pinned else self.state.tabs
        self._move_to(name, tools.index(name) + step)

    def _move_to(self, name: str, index: int) -> None:
        if self.state.move(name, index):
            self._changed()

    def _drag_pinned(self, name: str, pos: QPoint) -> None:
        y = self.pins.mapFromGlobal(pos).y()
        others = [self.sections[n] for n in self.state.pinned if n != name]
        self._move_to(name, sum(y > s.y() + s.height() / 2 for s in others))

    def _drag_tab(self, name: str, pos: QPoint) -> None:
        x = self.drawer.strip.mapFromGlobal(pos).x()
        others = [self.tabs[n] for n in self.state.tabs if n != name]
        self._move_to(name, sum(x > t.x() + t.width() / 2 for t in others))

    ################################################################################
    # Drawing the state
    ################################################################################

    @property
    def side_by_side(self) -> bool:
        """Whether the panel is wide enough for the open drawer next to the pinned tools."""
        state = self.state
        return bool(self.width() >= SIDE_BY_SIDE_WIDTH and state.pinned and state.drawer_open)

    def _changed(self) -> None:
        self._save_state()
        self._render()
        if self.state.is_open != self._was_open:
            self._was_open = self.state.is_open
            self.open_changed.emit(self.state.is_open)
        self.layout_changed.emit()

    def _render(self) -> None:
        """Bring the widgets in line with the state."""
        state = self.state
        self.setUpdatesEnabled(False)
        try:
            for name in state.removed:
                section = self.sections[name]
                section.hide()
                section.setParent(self.upper)
                section.drop_content()
            for name in state.tabs:
                section = self.sections[name]
                section.set_place(in_drawer=True)
                if self.drawer.pages.indexOf(section) < 0:
                    self.drawer.pages.addWidget(section)
            for index, name in enumerate(state.pinned):
                section = self.sections[name]
                section.set_place(in_drawer=False, folded=name in state.folded)
                if self.pins.indexOf(section) != index:
                    self.pins.insertWidget(index, section)
                section.show()
            self.drawer.set_tabs([self.tabs[name] for name in state.tabs])
            active = self.tools.get(state.active) if state.drawer_open else None
            if active is not None:
                self.drawer.pages.setCurrentWidget(self.sections[active.name])
            self.drawer.set_open(active)
            self.drawer.setVisible(bool(state.tabs))
            self._render_placeholder()
            self.setVisible(state.is_open)
            self._build_shown()
            self._arrange()
        finally:
            self.setUpdatesEnabled(True)
        for name, tool in self.tools.items():
            tool.item.pill.set_on_screen(state.on_screen(name))

    def _render_placeholder(self) -> None:
        state = self.state
        text = ""
        if not state.pinned and not state.tabs:
            text = "No tools here. Click a pill in the status bar to bring one back."
        elif not state.open_pins and not state.drawer_open:
            what = "The pinned tools are folded." if state.pinned else "Nothing is pinned."
            text = f"{what} Click a tab below to open a tool."
        self.placeholder.setText(text)
        self.placeholder.setVisible(bool(text))
        self.pins.setVisible(bool(state.pinned))
        only_headers = bool(state.pinned) and not state.open_pins
        height = len(state.pinned) * (HEADER_HEIGHT + 2 + GAP) - GAP
        self.pins.setMaximumHeight(height if only_headers else 16777215)
        # folded pins above an open drawer take only their headers
        squeeze = only_headers and state.drawer_open and not self.side_by_side
        self.upper.setMaximumHeight(height if squeeze else 16777215)
        self.upper.setVisible(bool(state.pinned) or not state.drawer_open)

    def _build_shown(self) -> None:
        """Create the content of the tools on screen; not before the window is shown."""
        if not self.isVisible():
            return
        for name in self.tools:
            if self.state.on_screen(name):
                self.sections[name].build_content()

    def _arrange(self) -> None:
        """Set the direction of the splitter and the saved shares of the space."""
        state = self.state
        wide = self.side_by_side
        self.splitter.setOrientation(Qt.Orientation.Horizontal if wide else Qt.Orientation.Vertical)
        pins = 1 if wide else max(1, state.open_pins)
        self.splitter.setSizes([1000 * pins, int(1000 * state.drawer_weight)])
        if state.pinned:
            weights = [state.weights.get(name, 1.0) for name in state.pinned]
            self.pins.setSizes([int(1000 * weight) for weight in weights])

    @SafeSlot(int, int)
    def _on_drawer_moved(self, _pos: int, _index: int) -> None:
        upper, drawer = self.splitter.sizes()
        pins = min(1, self.state.open_pins) if self.side_by_side else self.state.open_pins
        if self.state.drawer_open and pins and upper:
            self.state.drawer_weight = round(max(0.05, drawer / upper * pins), 3)
            self._save_state()

    @SafeSlot(int, int)
    def _on_pins_moved(self, _pos: int, _index: int) -> None:
        sizes = dict(zip(self.state.pinned, self.pins.sizes()))
        opened = {name: size for name, size in sizes.items() if name not in self.state.folded}
        total = sum(opened.values())
        if total:
            for name, size in opened.items():
                self.state.weights[name] = round(size / total * len(opened), 3)
            self._save_state()

    def set_width(self, width: int) -> None:
        """Remember the width the user gave the panel."""
        if width != self.state.width and width >= MIN_WIDTH:
            self.state.width = width
            self._save_state()

    # pylint: disable=invalid-name
    def showEvent(self, event):
        super().showEvent(event)
        self._call_later(0, self._build_shown)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        horizontal = self.splitter.orientation() == Qt.Orientation.Horizontal
        if horizontal != self.side_by_side:
            self._render_placeholder()
            self._arrange()
        self.layout_changed.emit()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.FontChange and hasattr(self, "drawer"):
            self.drawer.fit_tabs()

    # pylint: enable=invalid-name

    def apply_theme(self, theme: str):
        """Restyle after a theme change; the tools restyle themselves."""
        colors = theme_colors()
        border = colors["border"].name()
        canvas = theme_color("CANVAS", colors["bg"].name())
        surface = theme_color("CARD_SURFACE", colors["card"].name())
        edge = theme_color("CARD_EDGE", border)
        bar = theme_color("TOOL_BG", colors["bg"].name())
        frame = theme_color("FRAME_EDGE", border)
        accent = QColor(colors["primary"])
        self.setStyleSheet(
            f"#tool_panel_header {{ background: {css(bar)};"
            f" border: none; border-bottom: 1px solid {css(frame)}; }}"
            f"#tool_canvas {{ background: {css(canvas)}; }}"
            f"#tool_section, #tool_drawer {{ background: {css(surface)};"
            f" border: 1px solid {css(edge)}; border-radius: 8px; }}"
            "#tool_drawer #tool_section { background: transparent; border: none; }"
            "#tool_splitter::handle { background: transparent; }"
            "#tool_splitter::handle:vertical:hover, #tool_splitter::handle:vertical:pressed"
            " { margin: 2px 0px; border-radius: 2px; }"
            "#tool_splitter::handle:horizontal:hover, #tool_splitter::handle:horizontal:pressed"
            " { margin: 0px 2px; border-radius: 2px; }"
            f"#tool_splitter::handle:hover {{ background: {css(accent, 0.45)}; }}"
            f"#tool_splitter::handle:pressed {{ background: {css(accent)}; }}"
        )
        self.placeholder.setStyleSheet(f"color: {css(colors['muted'])}; padding: 24px;")
        self.menu_button.refresh_style()
        self.close_button.refresh_style()
        for section in self.sections.values():
            section.header.refresh_style()
        self.drawer.refresh_style()

    def cleanup(self):
        """Give the pills back to the status bar and close the tools."""
        for tool in self.tools.values():
            tool.item.set_click_handler(None)
        for section in self.sections.values():
            section.header.stop()
            section.drop_content()
        super().cleanup()
