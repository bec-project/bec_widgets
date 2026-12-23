"""
The heavy part of the VolumePlot widget, to be run outside the GUI thread.

A :class:`VolumeJob` builds a volume (gridding scan points, simulating a beam) and colours
it for the 3D view. Nothing here touches a widget: the job holds plain data only and the
widget picks up the result once the job is done.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
from bec_lib.data_api import SourceKey, SubscriptionUpdate

from bec_widgets.widgets.plots.plot_base import expand_sample_columns
from bec_widgets.widgets.plots.volume_plot.gl_volume_view import volume_rgba
from bec_widgets.widgets.plots.volume_plot.volume_data import GridPlan, VolumeData, grid_from_points


@dataclass(frozen=True)
class BuiltVolume:
    """
    A volume with what a running scan says about it.

    Args:
        volume (VolumeData): The volume.
        newest (tuple[int, int, int] | None): Voxel of the newest scan point.
        slow_axis (int): Axis along which the scan moves least often.
    """

    volume: VolumeData
    newest: tuple[int, int, int] | None = None
    slow_axis: int = 2


@dataclass(frozen=True)
class VolumeColours:
    """
    A volume as the 3D view shows it.

    Args:
        rgba (np.ndarray): Coloured voxels, shape (nx, ny, nz, 4).
        value_range (tuple[float, float]): Values at the ends of the colour map.
        projections (tuple[np.ndarray, ...]): Projection along each axis, scaled to 0..1.
    """

    rgba: np.ndarray
    value_range: tuple[float, float]
    projections: tuple[np.ndarray, np.ndarray, np.ndarray]


def _scaled_projection(volume: VolumeData, axis: int) -> np.ndarray:
    """
    Mean of the volume along ``axis``, scaled to 0..1; 0 where there is no data.

    The mean counts only voxels with data, so lines a running scan has half filled compare
    with full ones and do not light up the whole wall.
    """
    counts = np.isfinite(volume.values).sum(axis=axis)
    filled = counts > 0
    scaled = np.zeros(counts.shape)
    if filled.any():
        means = volume.projection(axis, "sum")[filled] / counts[filled]
        low, high = float(means.min()), float(means.max())
        if high > low:
            scaled[filled] = (means - low) / (high - low)
    return scaled


def colour_volume(volume: VolumeData, lut: np.ndarray, opacity: float) -> VolumeColours:
    """
    Colour a volume for the 3D view.

    Args:
        volume (VolumeData): The volume.
        lut (np.ndarray): Colour table of shape (256, 3 or 4), uint8.
        opacity (float): Opacity of the brightest voxel, 0..1.

    Returns:
        VolumeColours: Colours, value range and projections.
    """
    return VolumeColours(
        rgba=volume_rgba(volume.normalized(), lut, opacity),
        value_range=volume.value_range(),
        projections=tuple(_scaled_projection(volume, axis) for axis in range(3)),
    )


def volume_from_update(
    update: SubscriptionUpdate,
    sources: Sequence[SourceKey],
    plan: GridPlan | None,
    units: tuple[str, str, str],
) -> BuiltVolume | None:
    """
    Grid the points of one DataAPI update.

    Args:
        update (SubscriptionUpdate): The update.
        sources (Sequence[SourceKey]): The (device, entry) keys of x, y, z and the value.
        plan (GridPlan | None): The planned grid of the scan.
        units (tuple[str, str, str]): Units of the axes.

    Returns:
        BuiltVolume | None: The volume, or None while the update has no complete point.
    """
    columns = update.aligned()
    if any(tuple(key) not in columns for key in sources):
        return None
    expanded = expand_sample_columns(*(columns[tuple(key)] for key in sources))
    if expanded is None or not expanded[0]:
        return None
    grid = grid_from_points(*expanded, plan=plan, rows=np.asarray(update.aligned_ordinals))
    volume = VolumeData(
        values=grid.values,
        axes=grid.axes,
        labels=tuple(device for device, _ in sources[:3]),
        units=units,
        value_label=sources[3][1],
    )
    return BuiltVolume(volume, grid.newest, grid.slow_axis)


class VolumeJob:
    """
    One calculation for the 3D view: build a volume if asked to, then colour it.

    Args:
        generation (int): What the widget was plotting when it asked for the job.
        lut (np.ndarray): Colour table.
        opacity (float): Opacity of the brightest voxel.
        volume (VolumeData | None): The volume to colour.
        build (Callable | None): Makes the volume instead; may return None for no data.
    """

    def __init__(
        self,
        generation: int,
        lut: np.ndarray,
        opacity: float,
        volume: VolumeData | None = None,
        build: Callable[[], BuiltVolume | None] | None = None,
    ):
        self.generation = generation
        self.volume = volume
        self.built: BuiltVolume | None = None
        self.colours: VolumeColours | None = None
        self._build = build
        self._lut = lut
        self._opacity = opacity

    def run(self) -> None:
        """Do the work; called in a worker thread."""
        if self._build is not None:
            self.built = self._build()
            self.volume = None if self.built is None else self.built.volume
        if self.volume is not None:
            self.colours = colour_volume(self.volume, self._lut, self._opacity)
