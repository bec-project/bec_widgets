"""
Themed building blocks of the positioner grid views.

Everything is painted with the colours of the current theme, so the parts follow light/dark switches
without stylesheets. Each part reads a :class:`PositionerModel` and follows it to another device.
"""

from __future__ import annotations

import re
from typing import Callable

import shiboken6
from bec_qthemes import theme_colors, theme_icon
from qtpy.QtCore import QEvent, QLocale, QPoint, QPointF, QRectF, QSize, Qt, QTimer, Signal
from qtpy.QtGui import (
    QColor,
    QDoubleValidator,
    QFont,
    QFontMetricsF,
    QPainter,
    QPalette,
    QPen,
    QStandardItemModel,
)
from qtpy.QtWidgets import (
    QAbstractButton,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QCompleter,
    QDoubleSpinBox,
    QFrame,
    QLabel,
    QLineEdit,
    QMenu,
    QPushButton,
    QSizePolicy,
    QToolButton,
    QToolTip,
    QWidget,
)

from bec_widgets.utils.completer_popup import style_completer_popup
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_model import (
    PositionerModel,
)

#: Height of the fields and buttons of a box: the least the theme gives a line edit.
CONTROL_H = 32


def number_font(point_size: float | None = None, bold: bool = False) -> QFont:
    """App font with tabular figures, so digits do not jump while a motor moves."""
    font = QFont(QApplication.instance().font())
    if point_size:
        font.setPointSizeF(point_size)
    font.setBold(bold)
    font.setFeature(QFont.Tag("tnum"), 1)
    return font


class DimLabel(QLabel):
    """Secondary text, coloured at paint time so it follows live theme switches."""

    def paintEvent(self, event):  # noqa: N802
        p = QPainter(self)
        p.setFont(self.font())
        p.setPen(theme_colors()["muted"])
        p.drawText(self.contentsRect(), int(self.alignment()), self.text())


# --- painted parts ------------------------------------------------------------------------
class Card(QFrame):
    """Rounded surface in the card colour of the theme."""

    def __init__(self, parent=None, radius: int = 8):
        super().__init__(parent)
        self.radius = radius

    def paintEvent(self, event):  # noqa: N802
        colors = theme_colors()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(colors["border"], 1))
        p.setBrush(colors["card"])
        p.drawRoundedRect(
            QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), self.radius, self.radius
        )


class Cover(QWidget):
    """Plain patch in the card colour: hides the part of a box that an editor replaces."""

    def paintEvent(self, event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme_colors()["card"])
        p.drawRoundedRect(QRectF(self.rect()), 4, 4)


class StatusDot(QWidget):
    """Idle = green, moving = pulsing, at a limit = warning, no device = grey."""

    def __init__(self, motor: PositionerModel, parent=None, size: int = 10):
        super().__init__(parent)
        self.motor = motor
        self._size = size
        self._phase = 0
        self._timer = QTimer(self)
        self._timer.setInterval(60)
        self._timer.timeout.connect(self._pulse)
        self.setFixedSize(size + 4, size + 4)
        motor.changed.connect(self._on_change)
        motor.config_changed.connect(self._on_change)
        self._on_change()

    def _state(self) -> tuple[str, str]:
        """The theme colour and the words for what the motor does."""
        motor = self.motor
        if motor.unavailable:
            return "border", motor.unavailable
        if motor.moving:
            return "run", "Moving"
        if motor.at_limit:
            return "warn", "At a limit"
        return "ok", "Idle"

    def _on_change(self):
        if not self.motor.moving:
            self._timer.stop()
        elif not self._timer.isActive():
            self._timer.start()
        self.setToolTip(self._state()[1])
        self.update()

    def _pulse(self):
        self._phase = (self._phase + 1) % 20
        self.update()

    def paintEvent(self, event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(theme_colors()[self._state()[0]])
        if self.motor.moving:
            p.setOpacity((40 + abs(10 - self._phase) * 8) / 255)
            p.drawEllipse(QRectF(self.rect()))
            p.setOpacity(1)
        r = self._size * 0.3 + 0.5
        p.drawEllipse(QPointF(self.width() / 2, self.height() / 2), r, r)


class PositionBar(QWidget):
    """Track between the limits with the readback marker and, while moving, the target."""

    def __init__(
        self,
        motor: PositionerModel,
        parent=None,
        show_limits: bool = False,
        thin: bool = False,
        vertical: bool = False,
    ):
        """
        Args:
            motor (PositionerModel): The positioner shown.
            parent (QWidget | None): Parent widget.
            show_limits (bool): Write the limits below the track (horizontal bars only).
            thin (bool): A thinner track.
            vertical (bool): Run from the bottom (low limit) to the top.
        """
        super().__init__(parent)
        self.motor = motor
        self.show_limits = show_limits
        self.thin = thin
        self.vertical = vertical
        along, across = QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        self.setSizePolicy(*((across, along) if vertical else (along, across)))
        motor.changed.connect(self.update)
        motor.device_changed.connect(self._bind)
        motor.config_changed.connect(self._bind)
        self._update_thickness()
        self._bind()

    def _bind(self):
        self.setToolTip(self.motor.limits_text())

    def set_show_limits(self, show: bool):
        if show != self.show_limits:
            self.show_limits = show
            self._update_thickness()
            self.update()

    def _track(self) -> int:
        return 4 if self.thin else 8

    def _update_thickness(self):
        text = self.fontMetrics().height() + 2 if self.show_limits else 0
        if self.vertical:
            self.setFixedWidth(self._track() + 8)
        else:
            self.setFixedHeight(self._track() + 8 + text)

    def sizeHint(self):  # noqa: N802
        return QSize(self.width(), 120) if self.vertical else QSize(120, self.height())

    def minimumSizeHint(self):  # noqa: N802
        return QSize(self.width(), 40) if self.vertical else QSize(40, self.height())

    def paintEvent(self, event):  # noqa: N802
        colors = theme_colors()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        length = self.width()
        if self.vertical:  # the same bar, turned so that it runs upwards
            length = self.height()
            p.translate(0, length)
            p.rotate(-90)
        m = self.motor
        track_h = self._track()
        x0, x1 = 4.0, length - 4.0
        y = 4.0
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(colors["border"])
        p.drawRoundedRect(QRectF(x0, y, x1 - x0, track_h), track_h / 2, track_h / 2)

        def xpos(frac):
            return x0 + frac * (x1 - x0)

        if not m.has_limits or m.value is None:
            return  # nothing to place on the track

        # travel span while moving
        if m.target is not None:
            a, b = sorted((xpos(m.fraction()), xpos(m.fraction(m.target))))
            p.setBrush(colors["run"])
            p.setOpacity(0.3)
            p.drawRoundedRect(QRectF(a, y, max(b - a, 2), track_h), track_h / 2, track_h / 2)
            p.setOpacity(1)
            # target marker: hollow
            tx = xpos(m.fraction(m.target))
            p.setPen(QPen(colors["run"], 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(tx - 2.5, y - 3, 5, track_h + 6), 2, 2)

        cx = xpos(m.fraction())
        p.setPen(Qt.PenStyle.NoPen)
        state = "run" if m.moving else "warn" if m.at_limit else "ok"
        p.setBrush(colors["muted" if m.unavailable else state])
        p.drawRoundedRect(QRectF(cx - 2.5, y - 3, 5, track_h + 6), 2, 2)

        if self.show_limits and not self.vertical:
            p.setPen(colors["muted"])
            font = QFont(self.font())
            font.setPointSizeF(max(7.0, font.pointSizeF() - 2))
            p.setFont(font)
            ty = y + track_h + 4
            h = self.height() - ty
            p.drawText(
                QRectF(x0, ty, 100, h),
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                m.fmt(m.low),
            )
            p.drawText(
                QRectF(x1 - 100, ty, 100, h),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop,
                m.fmt(m.high),
            )


class StopButton(QAbstractButton):
    """Stop button in the look of the scan Stop: icon only, or icon + text."""

    def __init__(
        self, motor: PositionerModel | None = None, parent=None, text: str = "Stop", compact=False
    ):
        super().__init__(parent)
        self.compact = compact
        self._label = text
        self.setText("" if compact else text)
        self.setToolTip(text if compact else "")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(text)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.motor = motor
        if motor is not None:
            self.clicked.connect(motor.stop)
            motor.device_changed.connect(self._bind)
            self._bind()
        self.setSizePolicy(
            QSizePolicy.Policy.Fixed if compact else QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

    def _bind(self):
        self.setEnabled(self.motor.device is not None)
        self.setAccessibleName(f"Stop {self.motor.name}".rstrip())

    def set_compact(self, compact: bool):
        if compact != self.compact:
            self.compact = compact
            self.setText("" if compact else self._label)
            self.setToolTip(self._label if compact else "")
            self.setSizePolicy(
                QSizePolicy.Policy.Fixed if compact else QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )
            self.updateGeometry()
            self.update()

    def sizeHint(self):  # noqa: N802
        h = CONTROL_H
        if self.compact:
            return QSize(h, h)
        return QSize(self.fontMetrics().horizontalAdvance(self._label) + 40, h)

    def minimumSizeHint(self):  # noqa: N802
        return self.sizeHint() if self.compact else QSize(60, CONTROL_H)

    def paintEvent(self, event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = theme_colors()
        bad = colors["bad"]
        fill, outline, text = QColor(bad), QColor(bad), bad
        if not self.isEnabled():
            fill, outline, text = QColor(0, 0, 0, 0), colors["border"], colors["muted"]
        elif self.isDown():
            fill, text = bad.darker(115), colors["on_primary"]
        elif self.underMouse():
            text = colors["on_primary"]
        else:
            fill.setAlphaF(0.12)
            outline.setAlphaF(0.8)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(outline, 1))
        p.setBrush(fill)
        p.drawRoundedRect(r, 4, 4)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(text)
        sq = 9.0
        if self.compact:
            p.drawRoundedRect(
                QRectF(r.center().x() - sq / 2, r.center().y() - sq / 2, sq, sq), 1.5, 1.5
            )
            return
        font = QFont(self.font())
        font.setBold(True)
        p.setFont(font)
        tw = self.fontMetrics().horizontalAdvance(self.text())
        total = sq + 6 + tw
        x = r.center().x() - total / 2
        p.drawRoundedRect(QRectF(x, r.center().y() - sq / 2, sq, sq), 1.5, 1.5)
        p.setPen(text)
        p.drawText(
            QRectF(x + sq + 6, r.top(), tw + 4, r.height()),
            Qt.AlignmentFlag.AlignVCenter,
            self.text(),
        )


class ArrowButton(QToolButton):
    """Moves by one step. Off while the next step would leave the limits."""

    def __init__(self, motor: PositionerModel, sign: int, parent=None):
        """
        Args:
            motor (PositionerModel): The positioner moved.
            sign (int): -1 for the arrow to the left, 1 for the one to the right.
            parent (QWidget | None): Parent widget.
        """
        super().__init__(parent)
        self.motor = motor
        self.sign = sign
        self.setIcon(theme_icon("keyboard_arrow_left" if sign < 0 else "keyboard_arrow_right"))
        self.setIconSize(QSize(20, 20))
        self.setAutoRaise(True)
        self.setAccessibleName("Step down" if sign < 0 else "Step up")
        self.setFixedSize(28, CONTROL_H)
        self.clicked.connect(lambda: motor.tweak(sign))
        for signal in (motor.changed, motor.device_changed, motor.config_changed):
            signal.connect(self._sync)
        motor.step_changed.connect(self._sync)
        self._sync()

    def _sync(self):
        distance = self.sign * self.motor.step
        self.setEnabled(self.motor.can_move_by(distance))
        self.setToolTip(self.motor.step_text(distance))


class StepSpin(QDoubleSpinBox):
    """The step size of the arrows, the same in every view of the device."""

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        self.setLocale(QLocale.c())
        self.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.setStepType(QAbstractSpinBox.StepType.AdaptiveDecimalStepType)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFont(number_font())
        self.setMinimumWidth(56)
        self.setFixedHeight(CONTROL_H)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)  # not by the wheel
        motor.device_changed.connect(self._bind)
        motor.config_changed.connect(self._bind)
        motor.step_changed.connect(self._show_step)
        self._bind()
        self.valueChanged.connect(lambda v: setattr(motor, "step", v))

    def wheelEvent(self, event):  # noqa: N802
        if self.hasFocus():
            super().wheelEvent(event)
        else:
            event.ignore()  # the pointer passes over the field while the boxes are scrolled

    def _show_step(self, step: float):
        blocked = self.blockSignals(True)  # showing the step of the model must not write to it
        self.setValue(step)
        self.blockSignals(blocked)

    def _bind(self):
        motor = self.motor
        blocked = self.blockSignals(True)
        self.setDecimals(motor.precision)
        self.setRange(0, (motor.high - motor.low) if motor.has_limits else 1e9)
        self.blockSignals(blocked)
        self._show_step(motor.step)
        motor.step = self.value()  # the range may not allow the step of the model
        self.setEnabled(not motor.unavailable)
        self.setToolTip("Step size")
        self.setAccessibleName(f"Step size for {motor.name}" if motor.name else "Step size")


class PositionValidator(QDoubleValidator):
    """
    Positions in plain decimal notation, within the limits of the device if it has any.

    A number outside the limits can be typed but not sent. Refusing its last digit instead would
    leave another position in the field: 25 for a typed 250.

    A comma is the decimal point of many keyboards, so it is read as one and shown as a point;
    it is never a group separator, which would silently turn "1,5" into 15.
    """

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self._motor = motor
        locale = QLocale.c()
        locale.setNumberOptions(QLocale.NumberOption.RejectGroupSeparator)
        self.setLocale(locale)
        self.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.setDecimals(motor.precision)

    def validate(self, text: str, pos: int):
        text = text.replace(",", ".")
        state, _, pos = super().validate(text, pos)
        if state == self.State.Acceptable and not self._motor.within_limits(float(text)):
            state = self.State.Intermediate
        return state, text, pos

    def fixup(self, text: str) -> str:
        return text.replace(",", ".")


class TargetEdit(QLineEdit):
    """
    Type a position, Enter moves. Shows the running target as placeholder.

    With ``ask_before_go`` the typed position is only a setpoint: Enter does nothing and the move
    waits for an explicit :meth:`go`, e.g. from a :class:`GoButton`.
    """

    def __init__(
        self,
        motor: PositionerModel,
        parent=None,
        placeholder: str = "Go to…",
        ask_before_go: bool = False,
    ):
        super().__init__(parent)
        self.motor = motor
        self._placeholder = placeholder
        self.ask_before_go = ask_before_go
        self.setFont(number_font())
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedHeight(CONTROL_H)
        self.setClearButtonEnabled(False)
        self.returnPressed.connect(self._on_return)
        self.textChanged.connect(self._show_error)
        motor.changed.connect(self._sync)
        motor.device_changed.connect(self._bind)
        motor.config_changed.connect(self._bind_validator)
        motor.config_changed.connect(self._show_error)
        self._bind()
        self._sync()

    def event(self, event):  # noqa: N802
        handled = super().event(event)
        if event.type() in (QEvent.Type.Polish, QEvent.Type.StyleChange):
            self._color_placeholder()  # the theme has just set its own colours
        return handled

    def _color_placeholder(self):
        """Keep the word in a field that is off ("Disabled") readable: it is the reason why."""
        palette = self.palette()
        group, role = QPalette.ColorGroup, QPalette.ColorRole.PlaceholderText
        palette.setColor(group.Disabled, role, palette.color(group.Active, role))
        self.setPalette(palette)

    def _bind_validator(self):
        old = self.validator()
        self.setValidator(PositionValidator(self.motor, self))
        if old is not None:
            old.deleteLater()  # one validator per device shown, not one more with each change
        self.setEnabled(not self.motor.unavailable)

    def _bind(self):
        motor = self.motor
        self._bind_validator()
        self.clear()
        self.setAccessibleName(f"Target for {motor.name}" if motor.name else "Target")
        self._show_error()

    def error(self) -> str:
        """Why the motor cannot go to the typed position; empty if it can or none is typed."""
        try:
            position = float(self.text().replace(",", "."))
        except ValueError:
            return ""
        if self.motor.within_limits(position):
            return ""
        return f"Outside the limits {self.motor.limits_text()}"

    def _show_error(self):
        self.setToolTip(self.error() or self.motor.limits_text())
        self.update()

    def paintEvent(self, event):  # noqa: N802
        super().paintEvent(event)
        if self.error():
            p = QPainter(self)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(QPen(theme_colors()["bad"], 2))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 4, 4)

    def keyPressEvent(self, event):  # noqa: N802
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.error():
            QToolTip.showText(self.mapToGlobal(self.rect().bottomLeft()), self.error(), self)
        elif event.key() == Qt.Key.Key_Escape and self.text():
            self.clear()  # a second Escape is for whatever the field is in, e.g. a popup
            return
        super().keyPressEvent(event)

    def setpoint(self) -> float | None:
        """The typed position, or None while the field holds no valid number."""
        if not self.hasAcceptableInput():
            return None
        return float(self.text().replace(",", "."))

    def go(self):
        """Move to the typed position and empty the field."""
        value = self.setpoint()
        if value is None:
            return
        self.motor.move_to(value)
        self.clear()

    def _on_return(self):
        if not self.ask_before_go:
            self.go()

    def _sync(self):
        if self.motor.name and self.motor.unavailable:
            self.setPlaceholderText(self.motor.unavailable)
        elif self.motor.target is not None:
            self.setPlaceholderText(f"→ {self.motor.fmt(self.motor.target)}")
        else:
            self.setPlaceholderText(self._placeholder)


class GoButton(QPushButton):
    """Green confirm button: moves to the setpoint of a ``TargetEdit`` in ask-before-go mode."""

    def __init__(self, target: TargetEdit, parent=None):
        super().__init__("Go", parent)
        self.target = target
        self.setProperty("variant", "success")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(CONTROL_H)
        self.clicked.connect(target.go)
        target.textChanged.connect(self._sync)
        target.motor.device_changed.connect(self._sync)
        target.motor.config_changed.connect(self._sync)
        self._sync()

    def _sync(self):
        value = self.target.setpoint()
        motor = self.target.motor
        self.setEnabled(not motor.unavailable and value is not None)


class Readback(QLabel):
    """The position in bold, with the precision of the device."""

    def __init__(
        self, motor: PositionerModel, parent=None, units: bool = False, size: float | None = None
    ):
        super().__init__(parent)
        self.motor = motor
        self.with_units = units
        self.setFont(number_font(size, bold=True))
        motor.changed.connect(self._sync)
        self._sync()

    def fit_point_size(self, width: float, height: float, low: float, high: float) -> float:
        """
        The largest point size at which the widest value fits ``width`` and a line ``height``.

        Args:
            width (float): Room for the text, in pixels.
            height (float): Room for one line, in pixels.
            low (float): Smallest point size returned.
            high (float): Largest point size returned.
        """
        font = QFont(self.font())
        font.setPointSizeF(10)
        metrics = QFontMetricsF(font)
        widest = re.sub(r"\d", "8", self.motor.widest_text())
        by_width = 10 * width / max(metrics.horizontalAdvance(widest), 1)
        by_height = 10 * height / max(metrics.height(), 1)
        return min(max(min(by_width, by_height), low), high)

    def set_point_size(self, size: float):
        font = self.font()
        if abs(font.pointSizeF() - size) > 0.4:
            font.setPointSizeF(size)
            self.setFont(font)

    def _sync(self):
        text = self.motor.fmt()
        self.setEnabled(not self.motor.unavailable)
        if self.with_units:
            text += f" {self.motor.units}"
        self.setText(text)

    def digits_width(self) -> int:
        """Width of the widest value this motor can show, so columns do not jump."""
        widest = re.sub(r"\d", "8", self.motor.widest_text())
        return self.fontMetrics().horizontalAdvance(widest) + 2


def device_owner(widget: QWidget, within_window: bool = False) -> QWidget | None:
    """
    The nearest ancestor that offers the device actions (``request_change_device`` & co.).

    Args:
        widget (QWidget): Where to start looking.
        within_window (bool): Stop at the window ``widget`` is in, e.g. a popup over a box.
    """
    w = widget.parentWidget()
    while w is not None:
        if hasattr(w, "request_change_device"):
            return w
        if within_window and w.isWindow():
            return None
        w = w.parentWidget()
    return None


class MenuButton(QToolButton):
    """'⋯' menu of a box. Device actions go to the nearest ancestor that implements them."""

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        self.setText("⋯")
        self.setAutoRaise(True)
        self.setAccessibleName(f"{motor.name} menu")
        self.setFixedSize(24, 24)
        self.clicked.connect(self.open_menu)

    def _later(self, action: Callable[[], object]) -> Callable[[], None]:
        """
        ``action`` as a menu slot. It runs once the menu is gone, since it may delete the menu
        and this box; a popup the button is in (the full box of a chip) closes first, so that
        what the action opens is not hidden below it.
        """

        def run():
            window = self.window()
            if window.windowType() == Qt.WindowType.Popup:
                below = window.parentWidget()
                window.close()
                if below is not None:
                    below.window().activateWindow()  # the keyboard goes back with it
            action()

        return lambda *_: QTimer.singleShot(0, run)

    def build_menu(self) -> QMenu:
        """The device actions the box offers now."""
        owner = device_owner(self)
        menu = QMenu(self)
        menu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        if owner is None:
            return menu  # shown outside a grid
        if owner.can_add():
            add = menu.addAction("Add positioner…")
            add.triggered.connect(self._later(owner.request_add))
            menu.addSeparator()
        if owner.can_set_layout():
            layouts = menu.addMenu("Layout")
            for key, label, checked in owner.layout_choices():
                action = layouts.addAction(label)
                action.setCheckable(True)
                action.setChecked(checked)
                action.triggered.connect(self._later(lambda k=key: owner.request_layout(k)))
            menu.addSeparator()
        change = menu.addAction("Change device…")
        change.setEnabled(owner.can_change_device())
        remove = menu.addAction("Remove")
        remove.setEnabled(owner.can_remove())
        change.triggered.connect(self._later(owner.request_change_device))
        remove.triggered.connect(self._later(owner.request_remove))
        return menu

    def open_menu(self):
        menu = self.build_menu()
        menu.popup(self.mapToGlobal(QPoint(0, self.height())))


class NoWheelCombo(QComboBox):
    """Combobox whose choice the mouse wheel does not change: here a choice acts at once."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, event):  # noqa: N802
        event.ignore()


class _PositionerNames(QStandardItemModel):
    """The names a combobox offers. A tooltip is only looked up for the entry it is shown for."""

    def __init__(self, describe: Callable[[str], str], parent=None):
        super().__init__(parent)
        self._describe = describe

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.ToolTipRole:
            return self._describe(super().data(index, Qt.ItemDataRole.DisplayRole))
        return super().data(index, role)


class PositionerCombo(NoWheelCombo):
    """
    Editable combobox of positioners: type to filter (any part of the name), arrows to move,
    Enter or a click to pick. Emits :attr:`picked` with the device name and clears itself.
    """

    #: The device name the user picked.
    picked = Signal(str)
    #: Escape, or focus left without a pick (used by the in-place editor of a box).
    cancelled = Signal()

    def __init__(
        self,
        placeholder: str = "Add positioner…",
        parent=None,
        describe: Callable[[str], str] | None = None,
    ):
        """
        Args:
            placeholder (str): Text shown while nothing is typed.
            parent (QWidget | None): Parent widget.
            describe (Callable[[str], str] | None): Tooltip of the entry with this device name.
        """
        super().__init__(parent)
        if describe is not None:
            self.setModel(_PositionerNames(describe, self))
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.setMaxVisibleItems(12)
        self.lineEdit().setPlaceholderText(placeholder)
        self.setAccessibleName(placeholder.rstrip("…"))
        completer = QCompleter(self.model(), self)
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        completer.setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        style_completer_popup(completer)
        self.setCompleter(completer)
        self.activated.connect(self._on_activated)
        completer.activated[str].connect(self._pick_text)
        self.lineEdit().returnPressed.connect(self._pick_only_match)
        self._emitting = False

    def set_entries(self, names: list[str]):
        """
        Offer these positioners.

        Args:
            names (list[str]): Device names.
        """
        typed = self.currentText()  # the list may change while a name is being typed
        self.blockSignals(True)
        self.clear()
        self.addItems(names)
        self.setCurrentIndex(-1)
        self.setEditText(typed)
        self.blockSignals(False)
        self.setEnabled(self.count() > 0)

    def _on_activated(self, index: int):
        self._pick_text(self.itemText(index))

    def _pick_text(self, text: str):
        index = self.findText(text.strip(), Qt.MatchFlag.MatchFixedString)
        if index < 0 or self._emitting:
            return
        self._emitting = True
        name = self.itemText(index)
        # cleared after the pick: the combobox and the completer both answer to one Enter
        QTimer.singleShot(0, self._reset)
        self.picked.emit(name)

    def _pick_only_match(self):
        """Enter on a part of a name picks the positioner if the text leaves only one."""
        text = self.currentText().strip()
        if not text or self.findText(text, Qt.MatchFlag.MatchFixedString) >= 0:
            return  # empty, or a whole name: that one is picked by the combobox itself
        matches = [
            self.itemText(i)
            for i in range(self.count())
            if text.lower() in self.itemText(i).lower()
        ]
        if len(matches) == 1:
            self.completer().popup().hide()
            self._pick_text(matches[0])

    def _reset(self):
        self._emitting = False
        self.setCurrentIndex(-1)
        self.clearEditText()

    def keyPressEvent(self, event):  # noqa: N802
        if event.key() == Qt.Key.Key_Escape:
            self._reset()
            self.cancelled.emit()
            return
        if (
            event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up)
            and not self.completer().popup().isVisible()
        ):
            # arrows open the list (all positioners, or those matching the typed text)
            if self.currentText().strip():
                self.completer().setCompletionPrefix(self.currentText().strip())
                self.completer().complete()
            else:
                self.showPopup()
            return
        super().keyPressEvent(event)

    def focusOutEvent(self, event):  # noqa: N802
        super().focusOutEvent(event)
        # judged once the focus has settled: the list and the completer take it in turn
        QTimer.singleShot(0, self._cancel_if_left)

    def _cancel_if_left(self):
        if not shiboken6.isValid(self) or self.hasFocus():
            return
        if self.view().isVisible() or self.completer().popup().isVisible():
            return
        self.cancelled.emit()


class NameLabel(QLabel):
    """The device name in bold. A double-click changes the device where the box allows it."""

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        font = QFont(self.font())
        font.setBold(True)
        self.setFont(font)
        motor.device_changed.connect(self._bind)
        self._bind()

    def _bind(self):
        self.setText(self.motor.name or "No positioner")

    def _is_cut(self) -> bool:
        return self.fontMetrics().horizontalAdvance(self.text()) > self.contentsRect().width() + 1

    def paintEvent(self, event):  # noqa: N802
        rect = self.contentsRect()
        if not self._is_cut():
            super().paintEvent(event)
            return
        # a name longer than its place ends in "…" instead of being cut mid-letter
        text = self.fontMetrics().elidedText(self.text(), Qt.TextElideMode.ElideRight, rect.width())
        painter = QPainter(self)
        self.style().drawItemText(
            painter,
            rect,
            int(self.alignment()),
            self.palette(),
            self.isEnabled(),
            text,
            self.foregroundRole(),
        )

    def _changeable_owner(self) -> QWidget | None:
        owner = device_owner(self, within_window=True)
        return owner if owner is not None and owner.can_change_device() else None

    def event(self, event):  # noqa: N802
        if event.type() == QEvent.Type.ToolTip:
            # worded on demand: both the width and whether the device can change are the box's
            tips = [self.text()] if self._is_cut() else []
            if self._changeable_owner() is not None:
                tips.append("Double-click to change the device")
            self.setToolTip("\n".join(tips))
        return super().event(event)

    def mouseDoubleClickEvent(self, event):  # noqa: N802
        owner = self._changeable_owner()
        if owner is None:
            super().mouseDoubleClickEvent(event)
            return
        event.accept()
        owner.request_change_device()


class UnitsLabel(DimLabel):
    """The units of the device; hidden when it has none."""

    def __init__(self, motor: PositionerModel, parent=None):
        super().__init__(parent)
        self.motor = motor
        motor.device_changed.connect(self._bind)
        motor.config_changed.connect(self._bind)
        self._bind()

    def _bind(self):
        self.setText(self.motor.units)
        self.setVisible(bool(self.motor.units))
