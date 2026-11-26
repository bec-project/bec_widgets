"""A QGroupBox that folds down to its title row.

The panel keeps the theme's group box look; a chevron at the right end of the title row and a
click anywhere on the title row fold it. Folding animates the height and then hides the content,
so tab order and focus skip it.

Put the content into :attr:`CollapsibleGroupBox.body` (a plain widget) instead of the group box
itself::

    box = CollapsibleGroupBox("Scan Metadata", state_key="scan_control/Scan Metadata")
    layout = QVBoxLayout(box.body)
    layout.addWidget(form)
"""

from __future__ import annotations

from bec_material_icons import material_icon
from qtpy.QtCore import QEasingCurve, QPropertyAnimation, QRect, QSize, Qt, Signal
from qtpy.QtWidgets import (
    QGroupBox,
    QStyle,
    QStyleOptionGroupBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from bec_widgets.utils.error_popups import SafeProperty, SafeSlot

QWIDGETSIZE_MAX = (1 << 24) - 1


class CollapsibleGroupBox(QGroupBox):
    """
    Group box whose title row folds the panel down to that row.

    Args:
        title(str): The group box title.
        parent(QWidget | None): Parent widget.
        collapsed(bool): Start folded. Ignored when ``state_key`` has a state from this run.
        state_key(str | None): Key under which the folded state is kept while the application
            runs, so a rebuilt box with the same key comes back folded or open as before.

    Signals:
        collapsed_changed(bool): Emitted with the new state when the box folds or opens.
    """

    collapsed_changed = Signal(bool)

    ANIMATION_MS = 150
    TOGGLE_SIZE = 22
    ICON_SIZE = 18
    TOGGLE_MARGIN = 8

    # Folded state per state_key, kept for the lifetime of the application (not saved)
    _session_state: dict[str, bool] = {}

    def __init__(
        self,
        title: str = "",
        parent: QWidget | None = None,
        *,
        collapsed: bool = False,
        state_key: str | None = None,
    ):
        super().__init__(title, parent)
        # Plain attributes first: the "collapsed" Qt property below reads and writes them
        self._collapsed = False
        self._state_key: str | None = None
        self.setProperty("collapsible", True)

        self._body = QWidget(self)
        self._body.setObjectName("CollapsibleGroupBoxBody")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._body)

        self._toggle = QToolButton(self)
        self._toggle.setObjectName("CollapsibleGroupBoxToggle")
        self._toggle.setAutoRaise(True)
        self._toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self._toggle.setFixedSize(self.TOGGLE_SIZE, self.TOGGLE_SIZE)
        self._toggle.setIconSize(QSize(self.ICON_SIZE, self.ICON_SIZE))
        self._toggle.clicked.connect(self.toggle)

        self._anim = QPropertyAnimation(self, b"maximumHeight", self)
        self._anim.setDuration(self.ANIMATION_MS)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.finished.connect(self._on_animation_finished)

        self.setMouseTracking(True)
        self._update_toggle()
        if state_key is not None:
            collapsed = self._session_state.get(state_key, collapsed)
        self._state_key = state_key
        if collapsed:
            self.set_collapsed(True, animate=False)

    # ------------------------------------------------------------------ API

    @property
    def body(self) -> QWidget:
        """The widget that holds the content; give it the layout."""
        return self._body

    @property
    def toggle_button(self) -> QToolButton:
        """The chevron button at the right end of the title row."""
        return self._toggle

    @SafeProperty(bool)
    def collapsed(self) -> bool:
        """Whether the box is folded down to its title row."""
        return self._collapsed

    @collapsed.setter
    def collapsed(self, value: bool) -> None:
        self.set_collapsed(value)

    @property
    def state_key(self) -> str | None:
        """Key the folded state is kept under for this run, or None."""
        return self._state_key

    def set_state_key(self, key: str | None, default: bool = False) -> None:
        """
        Set the key the folded state is kept under and apply the state kept for it.

        Args:
            key(str | None): The key, or None to stop keeping the state.
            default(bool): State to use when nothing is kept for ``key`` yet.
        """
        self._state_key = key
        if key is not None:
            self.set_collapsed(self._session_state.get(key, default), animate=False)

    def set_collapsed(self, collapsed: bool, animate: bool = True) -> None:
        """
        Fold or open the box.

        Args:
            collapsed(bool): True to fold down to the title row.
            animate(bool): Animate the height; ignored while the box is not visible.
        """
        collapsed = bool(collapsed)
        if self._state_key is not None:
            self._session_state[self._state_key] = collapsed
        if collapsed == self._collapsed:
            return
        self._collapsed = collapsed
        # Re-evaluate [collapsed="true"] style rules
        self.style().unpolish(self)
        self.style().polish(self)
        self._update_toggle()

        self._anim.stop()
        animate = animate and self.isVisible()
        if collapsed:
            if self._body.isAncestorOf(self.focusWidget() or self):
                self._toggle.setFocus(Qt.FocusReason.OtherFocusReason)
            if animate:
                self._animate_height(self.height(), self.collapsed_height())
            else:
                self._finish_collapse()
        else:
            self._body.setVisible(True)
            if animate:
                self._animate_height(self.height(), self._expanded_height())
            else:
                self.setMaximumHeight(QWIDGETSIZE_MAX)
        self.collapsed_changed.emit(collapsed)

    @SafeSlot()
    def toggle(self) -> None:
        """Fold the box when it is open, open it when it is folded."""
        self.set_collapsed(not self._collapsed)

    def collapsed_height(self) -> int:
        """Height of the folded box: the title row, with the title's top inset below it too."""
        label = self._label_rect()
        if label.isEmpty():
            return self.fontMetrics().height() + 2 * self.TOGGLE_MARGIN
        return label.bottom() + 1 + max(label.top(), 0)

    # ------------------------------------------------------------------ internals

    def _label_rect(self) -> QRect:
        option = QStyleOptionGroupBox()
        self.initStyleOption(option)
        return self.style().subControlRect(
            QStyle.ComplexControl.CC_GroupBox, option, QStyle.SubControl.SC_GroupBoxLabel, self
        )

    def _title_row_contains(self, pos) -> bool:
        return 0 <= pos.y() < self.collapsed_height()

    def _expanded_height(self) -> int:
        if self.hasHeightForWidth():
            return max(self.heightForWidth(self.width()), self.collapsed_height())
        return max(self.sizeHint().height(), self.collapsed_height())

    def _animate_height(self, start: int, end: int) -> None:
        self.setMaximumHeight(start)
        self._anim.setStartValue(start)
        self._anim.setEndValue(end)
        self._anim.start()

    def _on_animation_finished(self) -> None:
        if self._collapsed:
            self._finish_collapse()
        else:
            self.setMaximumHeight(QWIDGETSIZE_MAX)

    def _finish_collapse(self) -> None:
        self._body.setVisible(False)
        self.setMaximumHeight(self.collapsed_height())

    def _update_toggle(self) -> None:
        name = "chevron_right" if self._collapsed else "expand_more"
        self._toggle.setIcon(
            material_icon(name, size=(self.ICON_SIZE, self.ICON_SIZE), convert_to_pixmap=False)
        )
        verb = "Expand" if self._collapsed else "Collapse"
        title = self.title() or "section"
        self._toggle.setToolTip(verb)
        self._toggle.setAccessibleName(f"{verb} {title}")

    def _place_toggle(self) -> None:
        label = self._label_rect()
        center_y = label.center().y() if not label.isEmpty() else self.collapsed_height() // 2
        margin = 0 if self.isFlat() else self.TOGGLE_MARGIN
        x = self.width() - margin - self.TOGGLE_SIZE
        self._toggle.move(x, center_y - self.TOGGLE_SIZE // 2)
        self._toggle.raise_()

    # ------------------------------------------------------------------ Qt events

    def setFlat(self, flat: bool) -> None:  # noqa: N802
        super().setFlat(flat)
        # Re-evaluate [flat="true"] style rules (the flat section inside a form)
        self.style().unpolish(self)
        self.style().polish(self)
        self._place_toggle()

    def setTitle(self, title: str) -> None:  # noqa: N802
        super().setTitle(title)
        self._update_toggle()
        self._place_toggle()

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._place_toggle()

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._place_toggle()
        if self._collapsed and self._anim.state() != QPropertyAnimation.State.Running:
            self.setMaximumHeight(self.collapsed_height())

    def mousePressEvent(self, event):  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self._title_row_contains(
            event.position().toPoint()
        ):
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and self._title_row_contains(
            event.position().toPoint()
        ):
            event.accept()
            self.toggle()
            return
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):  # noqa: N802
        if self._title_row_contains(event.position().toPoint()):
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        else:
            self.unsetCursor()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):  # noqa: N802
        self.unsetCursor()
        super().leaveEvent(event)
