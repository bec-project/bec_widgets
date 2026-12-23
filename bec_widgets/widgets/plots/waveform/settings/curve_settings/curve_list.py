"""The list of curves in the curve settings, with a sample of how each curve is drawn."""

from __future__ import annotations

from bec_qthemes import theme_colors
from pyqtgraph.graphicsItems.ScatterPlotItem import drawSymbol
from qtpy.QtCore import QPointF, QRectF, QSignalBlocker, QSize, Qt
from qtpy.QtGui import QColor, QFont, QKeyEvent, QPainter, QPainterPath, QPen
from qtpy.QtWidgets import (
    QFrame,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
)

from bec_widgets.widgets.plots.waveform.curve import CurveConfig
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_settings_model import (
    CurveDraft,
    CurveSettingsModel,
    color_name,
)

PEN_STYLES = {
    "solid": Qt.PenStyle.SolidLine,
    "dash": Qt.PenStyle.DashLine,
    "dot": Qt.PenStyle.DotLine,
    "dashdot": Qt.PenStyle.DashDotLine,
}


def paint_line(painter: QPainter, path: QPainterPath, color: QColor, width: float, style: str):
    """Paint a line in one of the pen styles of a curve."""
    pen = QPen(color, width, PEN_STYLES.get(style, Qt.PenStyle.SolidLine))
    pen.setCapStyle(Qt.PenCapStyle.FlatCap)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(path)


def paint_symbol(painter: QPainter, center: QPointF, symbol: str, size: float, color: QColor):
    """Paint a symbol as the plot draws it."""
    painter.save()
    painter.translate(center)
    drawSymbol(painter, symbol, size, QPen(Qt.PenStyle.NoPen), color)
    painter.restore()


def paint_sample(painter: QPainter, rect: QRectF, config: CurveConfig) -> None:
    """
    Paint a short piece of a curve: a peak with a symbol on its top and at both ends.

    Args:
        painter(QPainter): The painter to use.
        rect(QRectF): Where to paint.
        config(CurveConfig): The curve; wide lines and large symbols are drawn smaller.
    """
    left, right, center = rect.left(), rect.right(), rect.center().x()
    points = [rect.bottomLeft(), QPointF(center, rect.top()), rect.bottomRight()]
    bend = rect.width() * 0.26
    path = QPainterPath(points[0])
    path.cubicTo(left + bend, rect.bottom(), center - bend * 0.6, rect.top(), center, rect.top())
    path.cubicTo(center + bend * 0.6, rect.top(), right - bend, rect.bottom(), *points[2].toTuple())
    width = 1 + min(config.pen_width or 1, 10) / 4
    paint_line(painter, path, QColor(color_name(config.color)), width, config.pen_style)
    if config.symbol:
        size = 4 + min(config.symbol_size or 1, 20) / 4
        color = QColor(color_name(config.symbol_color or config.color))
        for point in points:
            paint_symbol(painter, point, config.symbol, size, color)


class CurveItem(QTreeWidgetItem):
    """The row of one curve."""

    def __init__(self, draft: CurveDraft):
        super().__init__([draft.title])
        self.draft = draft
        self.problem = ""


class CurveDelegate(QStyledItemDelegate):
    """Paints a curve as a sample, its name and a second line with its source or its problem."""

    MARGIN = 10
    PADDING = 7
    LINE_GAP = 2
    SAMPLE = QSize(34, 14)
    FIT_INDENTATION = 18

    def sizeHint(self, option: QStyleOptionViewItem, index) -> QSize:  # noqa: N802
        """Room for both lines of text."""
        self.initStyleOption(option, index)
        text = 2 * option.fontMetrics.height() + self.LINE_GAP
        return QSize(self.SAMPLE.width() + 120, text + 2 * self.PADDING)

    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index) -> None:
        """Paint the row on the hover and selection background of the theme."""
        self.initStyleOption(option, index)
        option.text = ""
        option.widget.style().drawControl(
            QStyle.ControlElement.CE_ItemViewItem, option, painter, option.widget
        )
        item: CurveItem = option.widget.itemFromIndex(index)
        colors = theme_colors()
        rect = QRectF(option.rect).adjusted(self.MARGIN, self.PADDING, -self.MARGIN, -self.PADDING)
        if index.parent().isValid():
            rect.setLeft(rect.left() + self.FIT_INDENTATION)
        sample = QRectF(0, 0, self.SAMPLE.width(), self.SAMPLE.height())
        sample.moveCenter(QPointF(rect.left() + sample.width() / 2, rect.center().y()))

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        paint_sample(painter, sample, item.draft.config)
        rect.setLeft(sample.right() + self.MARGIN)
        line = option.fontMetrics.height()
        second = item.problem or item.draft.subtitle
        second_color = colors["bad"] if item.problem else colors["muted"]
        for text, top, color, weight in (
            (item.draft.title, rect.top(), colors["fg"], QFont.Weight.DemiBold),
            (second, rect.bottom() - line, second_color, QFont.Weight.Normal),
        ):
            font = QFont(option.font)
            font.setWeight(weight)
            painter.setFont(font)
            painter.setPen(color)
            elided = painter.fontMetrics().elidedText(
                text, Qt.TextElideMode.ElideRight, int(rect.width())
            )
            painter.drawText(
                QRectF(rect.left(), top, rect.width(), line), Qt.AlignmentFlag.AlignVCenter, elided
            )
        painter.restore()


class CurveList(QTreeWidget):
    """
    The curves of a :class:`CurveSettingsModel`, each followed by its fits.

    Args:
        model(CurveSettingsModel): The curves to show; selecting a row selects its curve.
        parent(QWidget | None): Parent widget.
    """

    def __init__(self, model: CurveSettingsModel, parent: QWidget | None = None):
        super().__init__(parent)
        self._model = model
        self.setHeaderHidden(True)
        self.setRootIsDecorated(False)
        self.setItemsExpandable(False)
        self.setIndentation(
            0
        )  # the delegate indents fits, so that their background is in one piece
        self.setUniformRowHeights(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setItemDelegate(CurveDelegate(self))
        self.currentItemChanged.connect(self._on_current_item_changed)
        model.changed.connect(self.refresh)
        model.selection_changed.connect(self._show_selection)
        self.refresh()
        self._show_selection()

    def items(self) -> list[CurveItem]:
        """Return all rows from top to bottom."""
        rows = []
        for index in range(self.topLevelItemCount()):
            item = self.topLevelItem(index)
            rows += [item, *(item.child(child) for child in range(item.childCount()))]
        return rows

    def refresh(self) -> None:
        """Show the curves of the model with their current names, styles and problems."""
        if [item.draft for item in self.items()] != self._model.drafts:
            self._rebuild()
        for item in self.items():
            item.problem = self._model.problem(item.draft)
            item.setText(0, item.draft.title)
            item.setToolTip(0, item.problem or f"{item.draft.title}\n{item.draft.subtitle}")
        self.viewport().update()

    def _rebuild(self) -> None:
        blocker = QSignalBlocker(self)  # the selection of the model does not change
        self.clear()
        rows: dict[int, CurveItem] = {}
        for draft in self._model.drafts:
            item = rows[id(draft)] = CurveItem(draft)
            if draft.parent is None:
                self.addTopLevelItem(item)
            else:
                rows[id(draft.parent)].addChild(item)
        self.expandAll()
        blocker.unblock()
        self._show_selection()

    def _show_selection(self) -> None:
        item = next((item for item in self.items() if item.draft is self._model.selected), None)
        self.setCurrentItem(item)
        if item is not None:
            self.scrollToItem(item)

    def _on_current_item_changed(self, current: CurveItem | None, _previous) -> None:
        if current is not None:
            self._model.select(current.draft)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        """Remove the selected curve with Delete or Backspace."""
        keys = (Qt.Key.Key_Delete, Qt.Key.Key_Backspace)
        if event.key() in keys and self._model.selected is not None:
            self._model.remove(self._model.selected)
            return
        super().keyPressEvent(event)
