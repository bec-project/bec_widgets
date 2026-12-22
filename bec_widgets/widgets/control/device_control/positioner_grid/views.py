"""
Views of the positioner grid.

One :class:`AdaptiveBox` per positioner picks its form from the space it gets (card, compact, line,
chip); :class:`GridBody` sizes several boxes together, reflows them and collapses them to lines and
chips (or keeps the form the user chose); :class:`GroupHeader` carries the positioner
combobox, the layout choice and "Stop all".
"""

from __future__ import annotations

import math
import sys
from typing import Callable

import shiboken6
from qtpy.QtCore import QPoint, QRect, QSize, Qt, QTimer, Signal
from qtpy.QtGui import QAction
from qtpy.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.widgets.control.device_control.positioner_grid.parts import (
    CONTROL_H,
    ArrowButton,
    Card,
    Cover,
    DimLabel,
    GoButton,
    MenuButton,
    NameLabel,
    NoWheelCombo,
    PositionBar,
    PositionerCombo,
    Readback,
    StatusDot,
    StepSpin,
    StopButton,
    TargetEdit,
    UnitsLabel,
)
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_model import (
    PositionerModel,
)

#: Layout choices of a grid: key, label, and the form every box is held in (None: automatic).
LAYOUTS = (
    ("auto", "Automatic", None),
    ("boxes", "Boxes", "card"),
    ("list", "List", "line"),
    ("chips", "Chips", "chip"),
)
_FORMS = {key: form for key, _, form in LAYOUTS}


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


class CardView(Card):
    """All controls below each other. They stretch with the card and the readback scales."""

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 8, 10, 12)
        lay.setSpacing(8)

        header = QHBoxLayout()
        header.setSpacing(6)
        self.dot = StatusDot(motor, self)
        header.addWidget(self.dot)
        self.name = NameLabel(motor, self)
        header.addWidget(self.name)
        self.units = UnitsLabel(motor, self)
        header.addWidget(self.units)
        self._finish_header(header)
        lay.addLayout(header)

        lay.addStretch(1)
        self.readback = Readback(motor, self, size=18)
        self.readback.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.readback)
        self.bar = self._make_bar(lay)
        lay.addStretch(1)

        self.target = TargetEdit(motor, self)
        lay.addWidget(self.target)
        self.step = StepSpin(motor, self)
        self._add_controls(lay)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def _finish_header(self, header: QHBoxLayout):
        """Fill the right end of the name row."""
        header.addStretch(1)
        self.menu = MenuButton(self.motor, self)
        header.addWidget(self.menu)

    def _make_bar(self, lay: QVBoxLayout) -> PositionBar:
        """The position bar below the readback."""
        bar = PositionBar(self.motor, self)
        lay.addWidget(bar)
        return bar

    def _add_controls(self, lay: QVBoxLayout):
        """The step size between its arrows, and Stop."""
        tweak = QHBoxLayout()
        tweak.setSpacing(4)
        tweak.addWidget(ArrowButton(self.motor, -1, self))
        tweak.addWidget(self.step, 1)
        tweak.addWidget(ArrowButton(self.motor, +1, self))
        lay.addLayout(tweak)
        lay.addWidget(StopButton(self.motor, self))

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        size = clamp(min(self.height() / 13, self.width() / 11), 13, 30)
        self.readback.set_point_size(size)
        self.bar.set_show_limits(self.height() >= 260)


class LineView(Card):
    """Everything in one row; lower-priority controls drop out as the row narrows."""

    HEIGHT = 40

    def __init__(
        self, motor: PositionerModel, parent=None, menu: bool = True, ask_before_go: bool = False
    ):
        """
        Args:
            motor (PositionerModel): The positioner shown.
            parent (QWidget | None): Parent widget.
            menu (bool): Offer the "⋯" menu with the device actions.
            ask_before_go (bool): A typed position is only a setpoint; a green Go button moves.
        """
        super().__init__(parent, radius=6)
        self.motor = motor
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 4, 6, 4)
        lay.setSpacing(8)
        lay.addWidget(StatusDot(motor, self))
        self.name = NameLabel(motor, self)
        lay.addWidget(self.name)
        # set by the grid to line up with other rows
        self._columns: tuple[int, int, int] | None = None
        # with ask before go the row holds two positions: the live one and the one to go to
        captions = ("Position", "Setpoint") if ask_before_go else None
        if captions:
            lay.addWidget(DimLabel(captions[0], self))
        self.readback = Readback(motor, self)
        self.readback.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lay.addWidget(self.readback)
        self.units = UnitsLabel(motor, self)
        lay.addWidget(self.units)
        self.bar = PositionBar(motor, self, thin=True)
        lay.addWidget(self.bar, 1)
        self.spacer = QWidget(self)
        self.spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        lay.addWidget(self.spacer, 1)
        if captions:
            lay.addWidget(DimLabel(captions[1], self))
        self.target = TargetEdit(motor, self, ask_before_go=ask_before_go)
        self.target.setFixedWidth(84)
        lay.addWidget(self.target)
        self.go = GoButton(self.target, self) if ask_before_go else None
        if self.go is not None:
            self.go.setFixedWidth(48)
            lay.addWidget(self.go)
        self.step = StepSpin(motor, self)
        self.step.setFixedWidth(62)
        self.left = ArrowButton(motor, -1, self)
        self.right = ArrowButton(motor, +1, self)
        lay.addWidget(self.left)
        lay.addWidget(self.step)
        lay.addWidget(self.right)
        self.stop = StopButton(motor, self)
        self.stop.setFixedWidth(76)
        lay.addWidget(self.stop)
        if menu:
            lay.addWidget(MenuButton(motor, self))
        self.setFixedHeight(self.HEIGHT)
        motor.device_changed.connect(self._bind)
        motor.config_changed.connect(self._bind)
        self._bind()

    def _bind(self):
        self._apply_columns()
        self._fit(self.width())

    def natural_columns(self) -> tuple[int, int, int]:
        """Widths the name, the readback and the units need for this device alone."""
        units = self.motor.units
        units_w = self.units.fontMetrics().horizontalAdvance(units) + 2 if units else 0
        return self.name.sizeHint().width(), self.readback.digits_width(), units_w

    def set_columns(self, columns: tuple[int, int, int] | None):
        """
        Give the name, readback and units these widths, so that rows of several devices line up.

        Args:
            columns (tuple[int, int, int] | None): Name, readback and units width; None for this
                row's own.
        """
        self._columns = columns
        self._apply_columns()
        self._fit(self.width())

    def _apply_columns(self):
        name_w, value_w, units_w = self._columns or self.natural_columns()
        self.name.setFixedWidth(name_w)
        self.readback.setFixedWidth(value_w)
        self.units.setFixedWidth(units_w)

    #: The position bar takes what the other parts leave free, if that is at least this wide.
    BAR_MIN_W = 60

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._fit(self.width())

    def minimumSizeHint(self):  # noqa: N802
        # what is left once every optional part is dropped (see _fit)
        return QSize(AdaptiveBox.LINE_MIN_W, self.HEIGHT)

    def _fit(self, w: int):
        """Show the optional parts that fit, dropping the least important first."""
        compact = w < 640
        self.stop.set_compact(compact)
        self.stop.setFixedWidth(CONTROL_H if compact else 76)
        self.target.setFixedWidth(84 if w >= 360 else 68)
        optional = [[self.left, self.step, self.right], [self.units]]  # dropped first
        for group in optional:
            for widget in group:
                # the units keep their column while another row of the list has some
                widget.setVisible(widget is not self.units or self.units.maximumWidth() > 0)
        # measured with the spacer: it or the bar is always in the row, with the spacing around it
        self.bar.setVisible(False)
        self.spacer.setVisible(True)
        lay = self.layout()
        for group in optional:
            lay.invalidate()
            if lay.minimumSize().width() <= w:
                break
            for widget in group:
                widget.setVisible(False)
        lay.invalidate()
        free = w - lay.minimumSize().width()
        self.bar.setVisible(free >= self.BAR_MIN_W)
        self.spacer.setVisible(free < self.BAR_MIN_W)


class ChipPopup(QFrame):
    """The full box of a chip, opened next to it. Deleted when it closes."""

    SIZE = QSize(240, 250)
    GAP = 4

    def __init__(self, chip: ChipView):
        super().__init__(chip, Qt.WindowType.Popup)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.box = CardView(chip.motor, self)
        lay.addWidget(self.box)
        if sys.platform == "darwin":
            # see-through like menus and combobox lists, so the round corners of the box show
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        else:
            self.box.radius = 0  # no see-through windows to count on: the box fills the window
        self.resize(self.SIZE)
        self.move(self.position(chip))

    def position(self, chip: ChipView) -> QPoint:
        """Below the chip, or above it where the screen ends; never off the screen's sides."""
        screen = chip.screen().availableGeometry()
        below = chip.mapToGlobal(QPoint(0, chip.height() + self.GAP))
        x = clamp(below.x(), screen.left(), screen.right() + 1 - self.width())
        y = below.y()
        if y + self.height() > screen.bottom() + 1:
            y = chip.mapToGlobal(QPoint(0, 0)).y() - self.GAP - self.height()
        return QPoint(x, max(y, screen.top()))


class ChipView(Card):
    """Smallest form: name, readback, stop. Double-click opens the full box as a popup."""

    #: A name longer than its place ends in "…" and gives way to the readback down to this width.
    NAME_MIN_W = 24
    HEIGHT = 56
    MAX_H = 64

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent, radius=6)
        self.motor = motor
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 4, 4, 4)
        lay.setSpacing(2)
        row = QHBoxLayout()
        row.setSpacing(6)
        row.addWidget(StatusDot(motor, self))
        self.name = NameLabel(motor, self)
        self.name.setMinimumWidth(self.NAME_MIN_W)
        row.addWidget(self.name)
        row.addStretch(1)
        self.readback = Readback(motor, self)
        self.readback.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(self.readback)
        self.units = UnitsLabel(motor, self)
        row.addWidget(self.units)
        self.stop = StopButton(motor, self, compact=True)
        row.addWidget(self.stop)
        lay.addLayout(row)
        self._row = row
        self.bar = PositionBar(motor, self, thin=True)
        lay.addWidget(self.bar)
        motor.device_changed.connect(self._fit)
        motor.config_changed.connect(self._fit)
        self._fit()
        self.setToolTip("Double-click for all controls")
        self._popup: ChipPopup | None = None

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self.bar.setVisible(self.height() >= 54)
        self._fit()

    def natural_width(self) -> int:
        """Width that shows the whole name and the widest readback; the units may drop out."""
        margins = self.layout().contentsMargins()
        parts = (
            self._row.itemAt(0).sizeHint().width(),
            self.name.sizeHint().width(),
            self.readback.digits_width(),
            self.stop.sizeHint().width(),
        )
        # the stretch between name and readback is an item too, so it has its spacing
        spacing = self._row.spacing() * len(parts)
        return margins.left() + sum(parts) + spacing + margins.right()

    def _fit(self):
        """Keep the readback as wide as its widest value and show the units where they fit."""
        self.readback.setFixedWidth(self.readback.digits_width())
        units = self.units.sizeHint().width() + self._row.spacing()
        self.units.setVisible(
            bool(self.motor.units) and self.width() >= self.natural_width() + units
        )

    def mouseDoubleClickEvent(self, event):  # noqa: N802
        self.open_popup()

    def open_popup(self):
        """Show the full box next to the chip."""
        self.close_popup()
        self._popup = ChipPopup(self)
        self._popup.show()

    def close_popup(self):
        """Close the popup with the full box, if it is open."""
        popup, self._popup = self._popup, None
        if popup is not None and shiboken6.isValid(popup):
            popup.close()


class CompactView(Card):
    """Name and readback, the position bar, and target, step size and Stop in one row."""

    MAX_H = 150

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 6, 8, 8)
        lay.setSpacing(4)
        top = QHBoxLayout()
        top.setSpacing(6)
        top.addWidget(StatusDot(motor, self))
        name = NameLabel(motor, self)
        name.setMinimumWidth(ChipView.NAME_MIN_W)  # a long name gives way to the readback
        top.addWidget(name)
        top.addWidget(UnitsLabel(motor, self))
        top.addStretch(1)
        self.readback = Readback(motor, self, size=16)
        top.addWidget(self.readback)
        top.addWidget(MenuButton(motor, self))
        lay.addLayout(top)
        lay.addWidget(PositionBar(motor, self))
        lay.addStretch(1)
        row = QHBoxLayout()
        row.setSpacing(4)
        self.step = StepSpin(motor, self)
        self.step.setFixedWidth(58)
        self.target = TargetEdit(motor, self)
        self.target.setMinimumWidth(60)
        self.left = ArrowButton(motor, -1, self)
        self.right = ArrowButton(motor, +1, self)
        row.addWidget(self.target, 1)
        row.addWidget(self.left)
        row.addWidget(self.step)
        row.addWidget(self.right)
        row.addWidget(StopButton(motor, self, compact=True))
        lay.addLayout(row)

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        show = self.width() >= 250
        for widget in (self.left, self.step, self.right):
            widget.setVisible(show)


class AdaptiveBox(QWidget):
    """One positioner as a card, compact, line or chip, whichever suits the space it gets."""

    MIN_SIZE = QSize(150, 36)
    LINE_MIN_W = 310
    COMPACT_MIN = QSize(210, 96)

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        self.card = CardView(motor, self)
        self.compact = CompactView(motor, self)
        self.line = LineView(motor, self)
        self.chip = ChipView(motor, self)
        self._mode = ""
        self.forced: str | None = None  # a form chosen by the user instead of the automatic one
        self._editor: PositionerCombo | None = None
        self._editor_cover: Cover | None = None
        self.group: GridBody | None = None  # set by the grid body that holds the box
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._apply(self.size())

    # device actions, reached from the '⋯' menu of whichever view is showing
    def can_change_device(self) -> bool:
        return self.group is not None and bool(self.group.candidates())

    def can_remove(self) -> bool:
        # without the toolbar an empty grid would offer no way to add a positioner again
        return self.group is not None and (self.group.toolbar or len(self.group.boxes) > 1)

    def request_change_device(self):
        """Swap the device in place: a positioner combobox opens over the top of the box."""
        group = self.group
        self._open_editor(
            f"Replace {self.motor.name} with…", lambda name: group.replace(self, name)
        )

    def request_remove(self):
        self.group.remove(self)

    def can_add(self) -> bool:
        """Offered while the group header is hidden (toolbar off, or a lone box in a short slot)."""
        return self.group is not None and self.group.header_hidden and bool(self.group.candidates())

    def request_add(self):
        self._open_editor("Add positioner…", self.group.add)

    def can_set_layout(self) -> bool:
        """The layout choice moves to the ⋯ menu while the group header is hidden."""
        return self.group is not None and self.group.header_hidden

    def layout_choices(self) -> list[tuple[str, str, bool]]:
        return [(key, label, key == self.group.layout_mode) for key, label, _ in LAYOUTS]

    def request_layout(self, key: str):
        self.group.layout_requested.emit(key)

    def build_menu(self) -> QMenu:
        """The "⋯" menu; a chip, which has no such button, also offers its full box."""
        menu = self.card.menu.build_menu()
        if self.mode == "chip":
            controls = QAction("All controls…", menu)
            controls.triggered.connect(lambda: QTimer.singleShot(0, self.chip.open_popup))
            menu.insertAction(menu.actions()[0], controls)
        return menu

    def contextMenuEvent(self, event):  # noqa: N802
        self.build_menu().popup(event.globalPos())

    def _open_editor(self, placeholder: str, on_pick: Callable[[str], object]):
        self._close_editor()
        row = {"line": self.line, "chip": self.chip}.get(self.mode)
        if row is None:
            # a card: over its name row
            editor = PositionerCombo(placeholder, self, self.group.describe)
            editor.setGeometry(6, 6, max(120, self.width() - 12), editor.sizeHint().height())
            shown = editor
        else:
            # a line or chip: in place of all that is left of its Stop, which stays in reach
            stop = row.stop.geometry()
            bottom = stop.bottom() + 1 if row is self.chip else row.height() - 3
            cover = Cover(self)
            cover.setGeometry(QRect(QPoint(2, 2), QPoint(stop.left() - 4, bottom)))
            lay = QHBoxLayout(cover)
            lay.setContentsMargins(4, 0, 0, 0)
            editor = PositionerCombo(placeholder, cover, self.group.describe)
            editor.setMinimumWidth(0)
            editor.setFixedHeight(min(editor.sizeHint().height(), cover.height()))
            lay.addWidget(editor)
            self._editor_cover = shown = cover
        editor.set_entries(self.group.candidates())
        editor.picked.connect(on_pick)
        editor.picked.connect(self._close_editor)
        editor.cancelled.connect(self._close_editor)
        shown.show()
        shown.raise_()
        editor.setFocus(Qt.FocusReason.PopupFocusReason)  # type to filter, arrows open the list
        self._editor = editor

    def _close_editor(self, *_):
        if self._editor is not None:
            editor, self._editor = self._editor, None
            cover, self._editor_cover = self._editor_cover, None
            for widget in (editor, cover):
                if widget is not None:
                    widget.hide()
                    widget.deleteLater()

    def set_forced(self, form: str | None):
        """Hold the box in ``form`` (card, line, chip), or None for the automatic choice."""
        if form != self.forced:
            self.forced = form
            self._apply(self.size())

    @property
    def mode(self) -> str:
        return self._mode

    def card_min(self) -> QSize:
        return self.card.minimumSizeHint()

    def sizeHint(self):  # noqa: N802
        return QSize(240, 240)

    def minimumSizeHint(self):  # noqa: N802
        return self.MIN_SIZE

    def choose(self, size: QSize) -> str:
        if self.forced is not None:
            return self.forced
        w, h = size.width(), size.height()
        cmin = self.card_min()
        card_ok = w >= cmin.width() and h >= cmin.height()
        line_ok = w >= self.LINE_MIN_W and h >= 32
        if card_ok and not (line_ok and w > 3 * h):
            return "card"
        if line_ok and h < self.COMPACT_MIN.height():
            return "line"
        if w >= self.COMPACT_MIN.width() and h >= self.COMPACT_MIN.height() and w <= 4 * h:
            return "compact"
        if line_ok:
            return "line"
        return "chip"

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._close_editor()  # placed for the old size
        self._apply(event.size())

    def _apply(self, size: QSize):
        mode = self.choose(size)
        w, h = size.width(), size.height()
        views = {"card": self.card, "compact": self.compact, "line": self.line, "chip": self.chip}
        for key, view in views.items():
            view.setVisible(key == mode)
        if mode == "card":
            self.card.setGeometry(0, 0, w, h)
        elif mode == "compact":
            self.compact.setGeometry(0, 0, w, min(h, CompactView.MAX_H))
        elif mode == "line":
            self.line.setGeometry(0, 0, w, min(h, LineView.HEIGHT))
        else:
            self.chip.setGeometry(0, 0, w, min(h, ChipView.MAX_H))
        self._mode = mode


class GroupHeader(QWidget):
    """'[Add positioner… v]  [Automatic v] ...... [Stop all]', with a title in front if it has one."""

    #: Below these widths the header drops the title, then the stop text.
    TITLE_W = 560
    STOP_TEXT_W = 400
    #: What a combobox of the theme needs besides its text: padding, frame and arrow.
    COMBO_EXTRA_W = 72

    def __init__(
        self,
        on_add: Callable[[str], object],
        on_stop: Callable[[], None],
        on_layout: Callable[[str], object],
        describe: Callable[[str], str],
        title: str = "",
        parent=None,
    ):
        """
        Args:
            on_add (Callable[[str], object]): Called with the device name picked in the combobox.
            on_stop (Callable[[], None]): Stop all.
            on_layout (Callable[[str], object]): Called with the layout key chosen.
            describe (Callable[[str], str]): Tooltip of a device name offered in the combobox.
            title (str): Header title.
            parent (QWidget | None): Parent widget.
        """
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 0, 0, 0)
        lay.setSpacing(6)
        t = QLabel(title, self)
        f = t.font()
        f.setBold(True)
        t.setFont(f)
        lay.addWidget(t)
        self.title = t
        self.add = PositionerCombo("Add positioner…", self, describe)
        self.add.setObjectName("add_positioner")
        # the placeholder stays readable; the title gives way first
        self.add.setMinimumWidth(
            self.add.fontMetrics().horizontalAdvance(self.add.lineEdit().placeholderText())
            + self.COMBO_EXTRA_W
        )
        self.add.setMaximumWidth(240)
        self.add.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.add.picked.connect(on_add)
        lay.addWidget(self.add, 1)
        self.layout_choice = NoWheelCombo(self)
        self.layout_choice.setObjectName("layout_mode")
        self.layout_choice.setToolTip("Layout")
        self.layout_choice.setAccessibleName("Layout")
        for key, label, _ in LAYOUTS:
            self.layout_choice.addItem(label, key)
        self.layout_choice.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.layout_choice.activated.connect(
            lambda index: on_layout(self.layout_choice.itemData(index))
        )
        lay.addWidget(self.layout_choice)
        lay.addStretch(0)
        stop = StopButton(None, self, text="Stop all")
        stop.setObjectName("stop_all")
        stop.setFixedWidth(96)
        self.stop = stop
        stop.clicked.connect(on_stop)
        lay.addWidget(stop)

    def set_layout_mode(self, key: str):
        index = self.layout_choice.findData(key)
        if index >= 0 and index != self.layout_choice.currentIndex():
            self.layout_choice.setCurrentIndex(index)

    def resizeEvent(self, event):  # noqa: N802
        # narrow: drop the title, then Stop all becomes the icon-only stop
        w = event.size().width()
        self.title.setVisible(bool(self.title.text()) and w >= self.TITLE_W)
        narrow = w < self.STOP_TEXT_W
        self.stop.set_compact(narrow)
        self.stop.setFixedWidth(CONTROL_H if narrow else 96)
        super().resizeEvent(event)

    def minimumSizeHint(self):  # noqa: N802
        width = 4 + self.add.minimumWidth() + self.layout_choice.sizeHint().width()
        return QSize(width + CONTROL_H + 2 * 6, CONTROL_H)


class GridBody(QWidget):
    """The boxes of a positioner grid and how they are laid out in the space they get."""

    GAP = 8
    CARD_MAX = QSize(340, 300)
    CHIP_MAX_W = AdaptiveBox.LINE_MIN_W
    LINE_GAP = 4
    #: Least width of a row where the rows stand in several columns.
    LINE_COLUMN_MIN_W = 340

    #: Emitted when a box was added, removed or replaced.
    changed = Signal()
    #: Emitted with the layout key chosen in the menu of a box.
    layout_requested = Signal(str)

    def __init__(
        self,
        make_model: Callable[[str], PositionerModel],
        list_positioners: Callable[[], list[str]],
        describe: Callable[[str], str],
        parent=None,
    ):
        """
        Args:
            make_model (Callable[[str], PositionerModel]): Model for a device name.
            list_positioners (Callable[[], list[str]]): Name of every positioner that can be
                shown. Called often (menus, tooltips), so it must not read from Redis.
            describe (Callable[[str], str]): Detail of one positioner (limits and units), shown
                as the tooltip of its entry in a combobox.
            parent (QWidget | None): Parent widget.
        """
        super().__init__(parent)
        self.make_model = make_model
        self.list_positioners = list_positioners
        self.describe = describe
        self.toolbar = True  # set by the grid: False when its header is switched off
        self.header_hidden = False
        self.layout_mode = "auto"
        self.boxes: list[AdaptiveBox] = []
        self.empty = DimLabel("No positioners", self)
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def names(self) -> list[str]:
        """Device names in display order."""
        return [b.motor.name for b in self.boxes]

    def set_names(self, names: list[str]):
        """Show exactly ``names``; boxes of devices that stay are kept."""
        keep = {b.motor.name: b for b in self.boxes}
        boxes = []
        for name in dict.fromkeys(names):
            boxes.append(keep.pop(name) if name in keep else self._make(name))
        for box in keep.values():
            self._drop(box)
        self.boxes = boxes
        self.changed.emit()

    def _make(self, name: str) -> AdaptiveBox:
        box = AdaptiveBox(self.make_model(name), self)
        box.group = self
        box.hide()  # shown by relayout once it has its final size (no flash at 0x0)
        return box

    def candidates(self) -> list[str]:
        """Names of the positioners not shown yet."""
        shown = set(self.names())
        return [name for name in self.list_positioners() if name not in shown]

    def add(self, name: str):
        if name in self.names():
            return
        self.boxes.append(self._make(name))
        self.changed.emit()

    def replace(self, box: AdaptiveBox, name: str):
        if box not in self.boxes or name in self.names():
            return
        i = self.boxes.index(box)
        self.boxes[i] = self._make(name)
        self._drop(box)
        self.changed.emit()

    def remove(self, box: AdaptiveBox):
        if box not in self.boxes:
            return
        self.boxes.remove(box)
        self._drop(box)
        self.changed.emit()

    @staticmethod
    def _drop(box: AdaptiveBox):
        box.motor.close()
        box.hide()
        box.deleteLater()
        box.motor.deleteLater()  # the model belongs to the grid, not to the box

    def close_all(self):
        """Close every subscription (widget cleanup)."""
        for box in self.boxes:
            box.motor.close()

    def relayout(self, vw: int, vh: int):
        n = len(self.boxes)
        forced = _FORMS.get(self.layout_mode)
        for box in self.boxes:
            box.set_forced(forced)
        self.empty.setVisible(n == 0)
        if n == 0:
            self.empty.setGeometry(0, 0, vw, max(vh, 60))
            self.setMinimumHeight(0)
            return
        # the rows of the list line up: every name, readback and units as wide as the widest
        natural = [box.line.natural_columns() for box in self.boxes]
        columns = tuple(max(widths) for widths in zip(*natural))
        for box in self.boxes:
            box.line.set_columns(columns)
        if n == 1 and forced is None:
            # a lone box takes the whole area, however large, and picks its own form
            box = self.boxes[0]
            hint = box.minimumSizeHint()
            box.setGeometry(0, 0, vw, max(vh, hint.height()))
            if box.isHidden():
                box.show()
            self.setMinimumHeight(hint.height())
            return
        cards = self._card_plan(vw, vh, n, fit=forced is None) if forced in (None, "card") else None
        if cards is not None:
            rects, total_h = cards
        elif forced == "line" or (forced is None and vw >= AdaptiveBox.LINE_MIN_W):
            rects, total_h = self._line_plan(vw, vh, n)
        else:
            rects, total_h = self._chip_plan(vw, n)
        self.setMinimumHeight(int(total_h))
        for box, rect in zip(self.boxes, rects):
            box.setGeometry(rect)
            if box.isHidden():
                box.show()

    def _card_plan(self, vw: int, vh: int, n: int, fit: bool):
        """Equal cards; ``fit``: only when all fit the height (automatic), else they scroll."""
        gap = self.GAP
        # equal cards: each as large as the one that needs the most (the longest name)
        cmin = QSize(0, 0)
        for box in self.boxes:
            cmin = cmin.expandedTo(box.card_min())
        max_cols = max(1, min(n, (vw + gap) // (cmin.width() + gap)))
        if fit:
            feasible = []
            for c in range(max_cols, 0, -1):
                r = math.ceil(n / c)
                ch = (vh - gap * (r - 1)) / r
                if ch >= cmin.height():
                    feasible.append((r * c - n, -c, (c, r, ch)))  # fewest empty slots, widest
            if not feasible:
                return None
            c, r, ch = min(feasible)[2]
        else:
            c = max_cols
            r = math.ceil(n / c)
            ch = max(cmin.height(), (vh - gap * (r - 1)) / r)
        cw = min((vw - gap * (c - 1)) / c, self.CARD_MAX.width())
        ch = min(ch, self.CARD_MAX.height())
        rects = []
        for i in range(n):
            row, col = divmod(i, c)
            rects.append(QRect(round(col * (cw + gap)), round(row * (ch + gap)), int(cw), int(ch)))
        return rects, (vh if fit else r * ch + gap * (r - 1))

    def _line_plan(self, vw: int, vh: int, n: int):
        gap = self.GAP
        lh = LineView.HEIGHT
        # as few line columns as fit the height, as many as the width allows
        max_c = max(1, min(n, (vw + gap) // (self.LINE_COLUMN_MIN_W + gap)))
        c = next(
            (k for k in range(1, max_c + 1) if math.ceil(n / k) * (lh + self.LINE_GAP) <= vh), max_c
        )
        cw = (vw - gap * (c - 1)) / c
        rects = []
        for i in range(n):
            row, col = divmod(i, c)
            rects.append(QRect(round(col * (cw + gap)), row * (lh + self.LINE_GAP), int(cw), lh))
        return rects, math.ceil(n / c) * (lh + self.LINE_GAP)

    def _chip_plan(self, vw: int, n: int):
        gap = self.GAP
        # equal chips: as many columns as show every name and readback whole, no empty ones
        need = max(box.chip.natural_width() for box in self.boxes)
        c = max(1, min(n, (vw + gap) // (need + gap)))
        cw = min((vw - gap * (c - 1)) / c, self.CHIP_MAX_W)
        lh = ChipView.HEIGHT
        rects = []
        for i in range(n):
            row, col = divmod(i, c)
            rects.append(QRect(round(col * (cw + gap)), row * (lh + gap), int(cw), lh))
        return rects, math.ceil(n / c) * (lh + gap)
