"""Staged state of the curve settings dialog, without any widgets.

The dialog edits copies of the waveform's curve configs ("drafts"). Nothing reaches the waveform
before :meth:`CurveSettingsModel.apply`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Literal

from qtpy.QtCore import QObject, Signal
from qtpy.QtGui import QColor

from bec_widgets.utils.colors import Colors
from bec_widgets.widgets.plots.waveform.curve import CurveConfig, DeviceSignal

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.widgets.plots.waveform.curve import Curve
    from bec_widgets.widgets.plots.waveform.waveform import Waveform

X_MODES = ("auto", "index", "timestamp", "device")
DEFAULT_FIT_MODEL = "GaussianModel"
SWATCH_COUNT = 10
#: Config fields that only change how a curve is drawn, not what it shows
STYLE_FIELDS = ("color", "symbol_color", "pen_style", "pen_width", "symbol", "symbol_size")


def short_model_name(model: str) -> str:
    """Return the fit model name as shown to the user: ``GaussianModel`` -> ``Gaussian``."""
    return model.removesuffix("Model") or model


def fit_models(dap: str | list[str] | tuple[str, ...] | None) -> list[str]:
    """Return the models of a serialized fit; more than one is a composite fit."""
    models = [dap] if isinstance(dap, str) else list(dap or [])
    return [model for model in models if model]


def color_name(color: str | tuple | None) -> str:
    """Return a curve color as ``#rrggbb``."""
    if color is None:
        return "#888888"
    return (QColor(*color) if isinstance(color, (tuple, list)) else QColor(color)).name()


@dataclass(eq=False)
class CurveDraft:
    """
    One curve as edited in the dialog.

    Attributes:
        kind(str): ``"device"`` (live or from an earlier scan), ``"dap"`` (a fit) or ``"custom"``
            (data that was not read from a device).
        config(CurveConfig): Working copy of the curve config.
        parent(CurveDraft | None): The curve a fit belongs to.
        original_label(str | None): Label of the waveform curve the draft was made from.
        custom_label(str): Label that was chosen for a device curve when it was plotted, empty if
            it has the usual one. The curve keeps it until it shows something else.
        models(list[str]): Models of a fit.
    """

    kind: Literal["device", "dap", "custom"]
    config: CurveConfig
    parent: CurveDraft | None = None
    original_label: str | None = None
    custom_label: str = ""
    models: list[str] = field(default_factory=list)

    @property
    def device(self) -> str:
        """Device of the curve, empty if it has none."""
        return self.config.signal.device if self.config.signal else ""

    @property
    def signal(self) -> str:
        """Object name of the signal of the curve, empty if it has none."""
        return self.config.signal.signal if self.config.signal else ""

    @property
    def label(self) -> str:
        """The label the curve has once the settings are applied."""
        if self.kind == "custom":
            return self.original_label or ""
        if self.kind == "dap":
            return f"{self.parent.label}-{'+'.join(self.models)}"
        if self.custom_label:
            return self.custom_label
        label = f"{self.device}-{self.signal}"
        return f"{label}-scan-{self.config.scan_number}" if self.config.scan_id else label

    @property
    def title(self) -> str:
        """Short name of the curve for the list."""
        if self.kind == "custom":
            return self.original_label or ""
        if self.kind == "dap":
            return f"{' + '.join(short_model_name(model) for model in self.models)} fit"
        return self.custom_label or self.device or "New curve"

    @property
    def subtitle(self) -> str:
        """Where the data of the curve come from."""
        if self.kind == "custom":
            return "Custom data"
        if self.kind == "dap":
            return f"Fit of {self.parent.title}"
        source = f"scan {self.config.scan_number}" if self.config.scan_id else "live"
        return f"{self.signal} · {source}" if self.signal not in ("", self.title) else source


class CurveSettingsModel(QObject):
    """
    Curves, x axis and color map of one waveform while they are edited.

    Signals:
        changed: Something shown in the curve list, or a problem, changed.
        selection_changed: Another curve is selected, or all its settings have to be read again.
        x_axis_changed: The mode, device or signal of the x axis changed.
    """

    changed = Signal()
    selection_changed = Signal()
    x_axis_changed = Signal()

    def __init__(self, waveform: Waveform, parent: QObject | None = None):
        super().__init__(parent)
        self.waveform = waveform
        self.drafts: list[CurveDraft] = []
        self._custom_labels: set[str] = set()  # not those plotted while the dialog is open
        self.selected: CurveDraft | None = None
        self.x_mode = "auto"
        self.x_device = ""
        self.x_signal = ""
        self.color_map = "plasma"
        self.load()

    # ---- loading -----------------------------------------------------------------------------

    def load(self) -> None:
        """Read everything from the waveform again; staged edits are lost."""
        selected_label = self.selected.label if self.selected else None
        order = [draft.label for draft in self.drafts]
        self.color_map = self.waveform.color_palette or "plasma"
        self.x_mode, self.x_device, self.x_signal = self._waveform_x_axis()

        self.drafts = []
        curves = self.waveform.configured_curves
        # The waveform puts curves that it loads again behind the others; the list stays as it was
        curves.sort(
            key=lambda curve: order.index(curve.name()) if curve.name() in order else len(order)
        )
        fits = [curve for curve in curves if curve.config.source == "dap"]
        for curve in curves:
            if curve.config.source == "dap":
                continue
            kind = "custom" if curve.config.source == "custom" else "device"
            draft = self._draft_of(curve, kind)
            self.drafts.append(draft)
            for fit in fits:
                if fit.config.parent_label == curve.name():
                    fit_draft = self._draft_of(fit, "dap", parent=draft)
                    fit_draft.models = fit_models(fit.config.signal.dap) or [DEFAULT_FIT_MODEL]
                    self.drafts.append(fit_draft)
        self._custom_labels = {draft.label for draft in self.drafts if draft.kind == "custom"}
        self.selected = next(
            (draft for draft in self.drafts if draft.label == selected_label),
            self.drafts[0] if self.drafts else None,
        )
        self._emit_all()

    @staticmethod
    def _draft_of(curve: Curve, kind: str, parent: CurveDraft | None = None) -> CurveDraft:
        draft = CurveDraft(
            kind=kind,
            config=curve.config.model_copy(deep=True),
            parent=parent,
            original_label=curve.name(),
        )
        if kind == "device" and draft.label != curve.name():
            draft.custom_label = curve.name()
        return draft

    def _waveform_x_axis(self) -> tuple[str, str, str]:
        name = self.waveform.x_axis_mode.get("name") or "auto"
        if name in X_MODES[:-1]:
            return name, "", ""
        return "device", name, self.waveform.x_axis_mode.get("entry") or ""

    def _emit_all(self) -> None:
        self.x_axis_changed.emit()
        self.changed.emit()
        self.selection_changed.emit()

    # ---- editing -----------------------------------------------------------------------------

    def fits_of(self, draft: CurveDraft) -> list[CurveDraft]:
        """Return the fits of a curve."""
        return [fit for fit in self.drafts if fit.parent is draft]

    def select(self, draft: CurveDraft | None) -> None:
        """Select a curve."""
        if draft is self.selected:
            return
        self.selected = draft
        self.selection_changed.emit()

    def add_curve(self, device: str) -> CurveDraft:
        """
        Add a live curve of a device, starting with its first hinted signal, and select it.

        Args:
            device(str): Name of the device.

        Returns:
            CurveDraft: The new curve.
        """
        try:
            signal = self.waveform.entry_validator.validate_signal(device)
        except ValueError:
            signal = ""  # no default signal: the user has to choose one
        draft = CurveDraft(
            "device", self._new_config("device", DeviceSignal(device=device, signal=signal))
        )
        self.drafts.append(draft)
        self.changed.emit()
        self.select(draft)
        return draft

    def add_fit(self, parent: CurveDraft) -> CurveDraft:
        """
        Add a fit to a curve and select it. It starts with a model the curve is not fitted with.

        Args:
            parent(CurveDraft): The curve to fit.

        Returns:
            CurveDraft: The new fit.
        """
        used = [fit.models[0] for fit in self.fits_of(parent)]
        models = [DEFAULT_FIT_MODEL, *self.available_models()]
        model = next((model for model in models if model not in used), DEFAULT_FIT_MODEL)
        config = self._new_config("dap", None)
        config.symbol = "star"
        draft = CurveDraft("dap", config, parent=parent, models=[model])
        self.drafts.insert(self.drafts.index(parent) + len(self.fits_of(parent)) + 1, draft)
        self.changed.emit()
        self.select(draft)
        return draft

    def _new_config(self, source: str, signal: DeviceSignal | None) -> CurveConfig:
        color = self._next_color()
        return CurveConfig(
            widget_class="Curve",
            parent_id=self.waveform.gui_id,
            source=source,
            signal=signal,
            color=color,
            symbol_color=color,
        )

    def _next_color(self) -> str:
        """Return the first color of the color map that no curve has."""
        used = {color_name(draft.config.color) for draft in self.drafts}
        colors = Colors.golden_angle_color(
            colormap=self.color_map, num=max(10, len(used) + 1), format="HEX"
        )
        return next((color for color in colors if color_name(color) not in used), colors[-1])

    def remove(self, draft: CurveDraft) -> None:
        """Remove a curve with its fits, or one fit, and select its neighbor."""
        index = self.drafts.index(draft)
        removed = [draft, *self.fits_of(draft)]
        self.drafts = [other for other in self.drafts if other not in removed]
        if self.selected in removed:
            neighbor = self.drafts[min(index, len(self.drafts) - 1)] if self.drafts else None
            self.selected = draft.parent or neighbor
            self.selection_changed.emit()
        self.changed.emit()

    def set_source(
        self,
        draft: CurveDraft,
        device: str,
        signal: str,
        scan_id: str | None = None,
        scan_number: int | None = None,
    ) -> None:
        """
        Change what a device curve shows.

        Args:
            draft(CurveDraft): The curve to change.
            device(str): Name of the device.
            signal(str): Object name of the signal.
            scan_id(str | None): ID of an earlier scan, None to follow the live scan.
            scan_number(int | None): Number of that scan.
        """
        draft.custom_label = ""
        draft.config.signal = DeviceSignal(device=device, signal=signal)
        draft.config.scan_id = scan_id
        draft.config.scan_number = scan_number
        self.changed.emit()

    def set_models(self, draft: CurveDraft, models: list[str]) -> None:
        """Choose the models of a fit; the sum of several models is a composite fit."""
        draft.models = models
        self.changed.emit()

    def set_style(self, draft: CurveDraft, **style: Any) -> None:
        """Change fields of :data:`STYLE_FIELDS`; the symbols follow the color of the curve."""
        if "color" in style:
            style.setdefault("symbol_color", style["color"])
        for key, value in style.items():
            setattr(draft.config, key, value)
        self.changed.emit()

    def set_color_map(self, color_map: str) -> None:
        """Choose a color map and take the colors of all curves from it."""
        self.color_map = color_map
        colors = Colors.golden_angle_color(
            colormap=color_map, num=max(10, len(self.drafts)), format="HEX"
        )
        for draft, color in zip(self.drafts, colors):
            draft.config.color = draft.config.symbol_color = color
        self.changed.emit()
        self.selection_changed.emit()

    def set_x_axis(self, mode: str, device: str = "", signal: str = "") -> None:
        """
        Choose what the curves are drawn against.

        Args:
            mode(str): One of :data:`X_MODES`.
            device(str): Name of the device in ``"device"`` mode.
            signal(str): Object name of its signal in ``"device"`` mode.
        """
        self.x_mode, self.x_device, self.x_signal = mode, device, signal
        self.x_axis_changed.emit()

    # ---- choices -----------------------------------------------------------------------------

    def available_models(self) -> list[str]:
        """Return the fit models of the fit service; empty while it is not running."""
        # pylint: disable=protected-access
        dap = getattr(self.waveform.client, "dap", None)
        return list(getattr(dap, "_available_dap_plugins", None) or {})

    def swatches(self) -> list[str]:
        """Return colors spread over the color map."""
        return Colors.evenly_spaced_colors(colormap=self.color_map, num=SWATCH_COUNT, format="HEX")

    def live_sources(self) -> list[tuple[str, str]]:
        """Return device and signal of every curve that follows the live scan."""
        return [
            (draft.device, draft.signal)
            for draft in self.drafts
            if draft.kind == "device" and not draft.config.scan_id
        ]

    # ---- problems ----------------------------------------------------------------------------

    def problem(self, draft: CurveDraft) -> str:
        """Return what keeps a curve from being plotted, empty if nothing does."""
        if draft.kind == "device" and not draft.device:
            return "Choose a device"
        earlier = self.drafts[: self.drafts.index(draft)]
        if any(other.label == draft.label for other in earlier):
            return "Already listed"
        if draft.kind == "dap":
            available = self.available_models()
            unknown = [model for model in draft.models if model not in available]
            return f"Unknown fit model {unknown[0]}" if unknown and available else ""
        if draft.kind == "custom":
            return ""
        if draft.config.scan_id:
            return self._scan_problem(draft)
        return self._signal_problem(draft.device, draft.signal)

    def _signal_problem(self, device: str, signal: str) -> str:
        if device not in self.waveform.dev:
            return f"{device} is not a loaded device"
        if not signal:
            return "Choose a signal"
        try:
            self.waveform.entry_validator.validate_signal(device, signal)
        except ValueError:
            return f"{device} has no signal {signal}"
        return ""

    def _scan_problem(self, draft: CurveDraft) -> str:
        message = self.waveform.client.history.get_message(draft.config.scan_id)
        if message is None:
            return "This scan is not in the history"
        stored = message.stored_data_info or {}
        scan = f"scan {draft.config.scan_number}"
        if draft.device not in stored:
            return f"{draft.device} was not recorded in {scan}"
        if draft.signal not in stored[draft.device]:
            return f"{draft.signal or 'The signal'} was not recorded in {scan}"
        return ""

    def x_axis_problem(self) -> str:
        """Return what is wrong with the x axis, empty if nothing is."""
        if self.x_mode != "device":
            return ""
        if not self.x_device:
            return "Choose a device"
        return self._signal_problem(self.x_device, self.x_signal)

    def can_apply(self) -> bool:
        """
        Whether the waveform would accept the settings.

        A live curve or an x axis that the waveform has already is no obstacle, e.g. while its
        device is not loaded: the other settings can still be changed.
        """
        if self.x_axis_problem() and self._x_axis() != self._waveform_x_axis():
            return False
        labels = [draft.label for draft in self.drafts]
        if len(labels) != len(set(labels)):
            return False
        return not any(
            self.problem(draft)
            for draft in self.drafts
            if draft.label != draft.original_label or draft.config.scan_id
        )

    # ---- applying ----------------------------------------------------------------------------

    def _x_axis(self) -> tuple[str, str, str]:
        if self.x_mode != "device":
            return self.x_mode, "", ""
        return "device", self.x_device, self.x_signal

    def apply(self) -> None:
        """Write the settings to the waveform and read them back."""
        waveform = self.waveform
        if waveform.color_palette != self.color_map:
            # Colors every curve, so it goes before the colors chosen here
            waveform.color_palette = self.color_map
        if self._x_axis() != self._waveform_x_axis():
            waveform.x_mode = self.x_device if self.x_mode == "device" else self.x_mode
            if self.x_mode == "device":
                waveform.signal_x = self.x_signal

        kept = {draft.original_label for draft in self.drafts if draft.kind == "custom"}
        for curve in waveform.configured_curves:
            if curve.name() in self._custom_labels - kept:
                waveform.remove_curve(curve.name())

        configs = [self._export(draft) for draft in self.drafts if draft.kind != "custom"]
        if self._shown(configs) != self._shown(json.loads(waveform.curve_json)):
            waveform.curve_json = json.dumps(configs, indent=2)
        self._apply_styles()
        self.load()

    @staticmethod
    def _shown(configs: list[dict]) -> dict[str, tuple]:
        """What the curves show, by label and without their style."""
        fields = ("source", "signal", "scan_id", "parent_label")
        return {config["label"]: tuple(config[key] for key in fields) for config in configs}

    def _apply_styles(self) -> None:
        """Draw the curves in their style without loading their data again."""
        for draft in self.drafts:
            curve = self.waveform.get_curve(draft.label)
            if curve is None:
                continue
            style = {key: getattr(draft.config, key) for key in STYLE_FIELDS}
            if style != {key: getattr(curve.config, key) for key in STYLE_FIELDS}:
                curve.apply_config(curve.config.model_copy(update=style))

    @staticmethod
    def _export(draft: CurveDraft) -> dict:
        """Return the config of a device curve or a fit as :attr:`Waveform.curve_json` holds it."""
        config = draft.config.model_copy(deep=True)
        config.label = draft.label
        if draft.kind == "device":
            config.source = "history" if config.scan_id else "device"
            return config.model_dump()
        parent, old = draft.parent, config.signal
        unchanged = old is not None and fit_models(old.dap) == draft.models
        config.parent_label = parent.label
        config.signal = DeviceSignal(
            # Fits of custom curves address their curve by its label
            device=parent.device or parent.label,
            signal=parent.signal or "custom",
            dap=draft.models if len(draft.models) > 1 else draft.models[0],
            dap_oversample=old.dap_oversample if old is not None else 1,
            # Parameters belong to the models they were chosen for
            dap_parameters=old.dap_parameters if unchanged else None,
        )
        return config.model_dump()
