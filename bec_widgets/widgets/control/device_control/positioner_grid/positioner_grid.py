"""PositionerGrid: several positioners that size together, fed by the DataAPI."""

from __future__ import annotations

from bec_lib.logger import bec_logger
from qtpy.QtCore import QEvent, QSize, Qt, Signal
from qtpy.QtWidgets import QFrame, QScrollArea, QVBoxLayout, QWidget

from bec_widgets.utils.bec_widget import BECWidget
from bec_widgets.utils.error_popups import SafeProperty, SafeSlot
from bec_widgets.widgets.control.device_control.positioner_grid.positioner_model import (
    PositionerModel,
    SessionWatcher,
    describe_device,
    enabled_positioners,
    is_positioner,
    stop_devices,
)
from bec_widgets.widgets.control.device_control.positioner_grid.views import (
    LAYOUTS,
    AdaptiveBox,
    GridBody,
    GroupHeader,
)

logger = bec_logger.logger

#: Space between the content (header and boxes) and the edges of the widget.
MARGIN = 6
#: Least height for the boxes below the header: a row of chips.
_MIN_BODY_H = 62


class PositionerGrid(BECWidget, QWidget):
    """
    Positioners in one widget that size together.

    Several positioners are equal cards that reflow with the available space, then collapse to
    lines and finally chips. A single positioner fills the whole space and picks its own form
    (card, compact, line, chip); the group header then only stays when it costs no space.
    The header's combobox adds a positioner and its layout choice holds every box in one form
    (boxes, list, chips) instead; each box's "⋯" menu changes its device or removes it, and takes
    over adding and the layout choice while the header is hidden.
    """

    PLUGIN = True
    ICON_NAME = "grid_view"
    USER_ACCESS = [
        "set_positioners",
        "add_positioner",
        "remove_positioner",
        "positioners",
        "layout_mode",
        "layout_mode.setter",
        "enable_toolbar",
        "enable_toolbar.setter",
        "attach",
        "detach",
        "screenshot",
    ]

    #: Emitted with the device names whenever the set or order of positioners changes.
    positioners_changed = Signal(list)

    def __init__(
        self, parent=None, positioners: list[str] | str | None = None, title: str = "", **kwargs
    ):
        """
        Args:
            parent (QWidget | None): Parent widget.
            positioners (list[str] | str | None): Device names (a list, or one string separated
                by spaces).
            title (str): Title in front of the toolbar; none by default.
        """
        super().__init__(parent=parent, **kwargs)
        self.get_bec_shortcuts()
        self._laid_out_width = -1  # viewport width the boxes were last laid out for
        lay = QVBoxLayout(self)
        lay.setContentsMargins(*[MARGIN] * 4)
        lay.setSpacing(8)
        self.body = GridBody(self._make_model, self._list_positioners, self._describe)
        self.body.layout_requested.connect(self._set_layout_mode)
        self.header = GroupHeader(
            on_add=self.body.add,
            on_stop=self.stop_all,
            on_layout=self._set_layout_mode,
            describe=self._describe,
            title=title,
            parent=self,
        )
        lay.addWidget(self.header)
        self.area = QScrollArea(self)
        self.area.setFrameShape(QFrame.Shape.NoFrame)
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.area.viewport().setAutoFillBackground(False)
        self.area.setMinimumSize(QSize(120, 36))  # not the scroll area's ~60 px default
        self.area.setWidget(self.body)
        self.area.viewport().installEventFilter(self)
        lay.addWidget(self.area, 1)
        self._watcher = SessionWatcher(self.client, self)
        self._watcher.devices_changed.connect(self._update_add_entries)
        self.body.changed.connect(self._on_changed)
        self._on_changed()
        if positioners:
            self.set_positioners(positioners)

    # --- devices -----------------------------------------------------------------------------
    def _make_model(self, name: str) -> PositionerModel:
        model = PositionerModel(self.client, self.bec_dispatcher, name, parent=self)
        model.config_changed.connect(self._relayout)  # units and limits take other widths
        return model

    def _list_positioners(self) -> list[str]:
        return enabled_positioners(self.dev)

    def _describe(self, name: str) -> str:
        return describe_device(self.dev[name]) if is_positioner(self.dev, name) else ""

    # --- public API ----------------------------------------------------------------------------
    def positioners(self) -> list[str]:
        """
        The device names shown, in order.

        Returns:
            list[str]: Device names.
        """
        return self.body.names()

    @SafeSlot(str)
    def set_positioners(self, positioners: list[str] | str):
        """
        Show exactly these positioners (boxes of devices that stay are kept).

        Args:
            positioners (list[str] | str): Device names, or one string separated by spaces.

        Raises:
            ValueError: If a name is not a positioner of the current session.
        """
        names = positioners.split() if isinstance(positioners, str) else list(positioners)
        invalid = [name for name in names if not is_positioner(self.dev, name)]
        if invalid:
            raise ValueError(f"Not positioners of this session: {', '.join(invalid)}")
        self.body.set_names(names)

    @SafeSlot(str)
    def add_positioner(self, name: str):
        """
        Add one positioner at the end.

        Args:
            name (str): Device name.

        Raises:
            ValueError: If the name is not a positioner of the current session.
        """
        if not is_positioner(self.dev, name):
            raise ValueError(f"{name} is not a positioner of this session")
        self.body.add(name)

    @SafeSlot(str)
    def remove_positioner(self, name: str):
        """
        Remove one positioner (no-op when it is not shown).

        Args:
            name (str): Device name.
        """
        for box in list(self.body.boxes):
            if box.motor.name == name:
                self.body.remove(box)

    @SafeProperty(str)
    def devices_list(self) -> str:
        """Device names separated by spaces (Designer property)."""
        return " ".join(self.positioners())

    @devices_list.setter
    def devices_list(self, value: str):
        # a device may have left the session since the list was saved: keep showing the others
        names = value.split()
        known = [name for name in names if is_positioner(self.dev, name)]
        if len(known) < len(names):
            missing = ", ".join(name for name in names if name not in known)
            logger.warning(f"Positioner grid: not positioners of this session: {missing}")
        self.set_positioners(known)

    @SafeSlot()
    def stop_all(self):
        """Stop every positioner of the grid with one message."""
        stop_devices(self.client, self.positioners())

    @SafeProperty(str)
    def layout_mode(self) -> str:
        """
        How the positioners are laid out: "auto" (the grid picks cards, lines or chips from the
        space), "boxes", "list" or "chips" (every box held in that form, scrolling if needed).
        """
        return self.body.layout_mode

    @layout_mode.setter
    def layout_mode(self, value: str):
        self._set_layout_mode(value)

    @SafeProperty(bool)
    def enable_toolbar(self) -> bool:
        """
        Show the toolbar at the top: the combobox that adds positioners, the layout choice and
        "Stop all".
        """
        return self.body.toolbar

    @enable_toolbar.setter
    def enable_toolbar(self, value: bool):
        self.body.toolbar = bool(value)
        self.updateGeometry()
        self._relayout()

    def _set_layout_mode(self, value: str):
        keys = [key for key, _, _ in LAYOUTS]
        if value not in keys:
            raise ValueError(f"layout_mode must be one of {', '.join(keys)}, not {value!r}")
        self.header.set_layout_mode(value)
        if value != self.body.layout_mode:
            self.body.layout_mode = value
            self.updateGeometry()
            self._relayout()

    # --- layout --------------------------------------------------------------------------------
    def _on_changed(self):
        count = len(self.body.boxes)
        self.header.stop.setVisible(count > 1)  # one box: its own Stop is enough
        self._update_add_entries()
        self.updateGeometry()  # the minimum width depends on the count
        self._relayout()
        self.positioners_changed.emit(self.body.names())

    @SafeSlot()
    def _update_add_entries(self):
        """Offer the positioners of the session that the grid does not show."""
        self.header.add.set_entries(self.body.candidates())

    def resizeEvent(self, event):  # noqa: N802
        super().resizeEvent(event)
        self._relayout()

    def eventFilter(self, watched, event):  # noqa: N802
        # the scroll bar takes its width from the boxes when it appears, and gives it back
        if (
            watched is self.area.viewport()
            and event.type() == QEvent.Type.Resize
            and event.size().width() != self._laid_out_width
        ):
            self._relayout()
        return super().eventFilter(watched, event)

    def showEvent(self, event):  # noqa: N802
        super().showEvent(event)
        self._relayout()

    def minimumSizeHint(self):  # noqa: N802
        if self.body.header_hidden:
            size = AdaptiveBox.MIN_SIZE  # more boxes scroll
        elif len(self.body.boxes) == 1 and self.body.layout_mode == "auto":
            # narrower than the header: it folds away
            size = QSize(AdaptiveBox.MIN_SIZE.width(), self._header_h() + _MIN_BODY_H)
        else:
            size = QSize(self.header.minimumSizeHint().width(), self._header_h() + _MIN_BODY_H)
        return size + QSize(2 * MARGIN, 2 * MARGIN)

    def _header_h(self) -> int:
        """Height the header takes, with the gap below it (the combos follow the theme)."""
        return self.header.sizeHint().height() + self.layout().spacing()

    def _relayout(self):
        # A lone box: the header only stays when it costs nothing (the box still gets its full
        # card form below it). Otherwise it folds away; the box's own Stop covers "Stop all", and
        # "Add positioner…" and the layout choice move to the box's ⋯ menu.
        fold = not self.body.toolbar
        if not fold and len(self.body.boxes) == 1 and self.body.layout_mode == "auto":
            card = self.body.boxes[0].card_min()
            fold = (
                self.height() - 2 * MARGIN - self._header_h() < card.height()
                or self.width() - 2 * MARGIN < self.header.minimumSizeHint().width()
            )
        if fold != self.body.header_hidden:
            self.body.header_hidden = fold
            self.header.setVisible(not fold)
            self.layout().activate()
        vp = self.area.viewport().size()
        header_h = 0 if fold else self._header_h()
        vh = max(vp.height(), self.height() - 2 * MARGIN - header_h)
        self._laid_out_width = vp.width()
        self.body.relayout(vp.width(), vh)

    def cleanup(self):
        """Close the DataAPI subscriptions of all boxes and stop following the session."""
        self._watcher.close()
        self.body.close_all()
        super().cleanup()


if __name__ == "__main__":  # pragma: no cover
    import sys

    from qtpy.QtWidgets import QApplication

    from bec_widgets.utils.colors import apply_theme

    app = QApplication(sys.argv)
    apply_theme("dark")
    widget = PositionerGrid(positioners=["samx", "samy"])
    widget.show()
    sys.exit(app.exec())
