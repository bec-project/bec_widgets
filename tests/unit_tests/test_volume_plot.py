"""Tests for the 3D VolumePlot widget, its data model, GL helpers and the beam simulation."""

import json
import threading
from types import SimpleNamespace
from unittest import mock

import numpy as np
import pyqtgraph as pg
import pytest
from bec_lib.data_api.models import SourceData, SubscriptionUpdate
from qtpy.QtCore import QPointF, QThreadPool
from qtpy.QtGui import QColor, QVector4D
from qtpy.QtWidgets import QVBoxLayout, QWidget

from bec_widgets.tests.utils import create_widget, fake_data_subscriptions
from bec_widgets.widgets.plots.volume_plot import gl_volume_view, volume_job
from bec_widgets.widgets.plots.volume_plot import volume_plot as volume_plot_module
from bec_widgets.widgets.plots.volume_plot.beam_simulation import (
    focus_positions,
    simulate_astigmatic_beam,
)
from bec_widgets.widgets.plots.volume_plot.gl_volume_view import (
    frame_points,
    opengl_status,
    plane_matrix,
    plane_rgba,
    ray_box,
    volume_rgba,
)
from bec_widgets.widgets.plots.volume_plot.volume_data import (
    GridPlan,
    VolumeData,
    VolumeMark,
    grid_from_points,
)
from bec_widgets.widgets.plots.volume_plot.volume_plot import VolumePlot


def _ramp_volume(shape=(4, 5, 6)) -> VolumeData:
    values = np.arange(np.prod(shape), dtype=float).reshape(shape)
    return VolumeData.from_array(
        values,
        x=np.linspace(0, 3, shape[0]),
        y=np.linspace(10, 14, shape[1]),
        z=np.linspace(-1, 1, shape[2]),
        labels=("samx", "samy", "samz"),
        units=("mm", "mm", "mm"),
    )


# ---------------------------------------------------------------------- data model
def test_volume_data_rejects_wrong_shapes():
    with pytest.raises(ValueError):
        VolumeData.from_array(np.zeros((3, 3)))
    with pytest.raises(ValueError):
        VolumeData.from_array(np.zeros((3, 3, 3)), x=np.arange(4))


def test_volume_data_defaults_to_index_coordinates():
    volume = VolumeData.from_array(np.zeros((2, 3, 4)))
    assert volume.shape == (2, 3, 4)
    np.testing.assert_array_equal(volume.axes[2], [0, 1, 2, 3])
    assert volume.extent(2) == (-0.5, 3.5)


def test_volume_data_slices_keep_data_order():
    volume = _ramp_volume()
    np.testing.assert_array_equal(volume.slice(2, 3), volume.values[:, :, 3])
    np.testing.assert_array_equal(volume.slice(0, 1), volume.values[1])
    np.testing.assert_array_equal(volume.slice(1, 99), volume.values[:, -1, :])  # clamped
    assert VolumeData.plane_axes(1) == (0, 2)


def test_volume_data_coordinates_and_index_lookup():
    volume = _ramp_volume()
    assert volume.coordinate(2, 0) == pytest.approx(-1)
    assert volume.index_of(2, 0.05) == 3
    assert volume.index_of(0, 100) == 3
    assert volume.spacing(1) == pytest.approx(1.0)


def test_volume_data_projection_ignores_missing_voxels():
    values = np.ones((2, 2, 3))
    values[0, 0, :] = np.nan
    volume = VolumeData.from_array(values)
    np.testing.assert_array_equal(volume.projection(2, "sum"), [[0, 3], [3, 3]])
    assert volume.projection(0, "max").shape == (2, 3)


def test_volume_data_normalized_maps_nan_to_zero():
    values = np.array([[[1.0, 3.0], [np.nan, 2.0]]])
    normalized = VolumeData.from_array(values).normalized()
    np.testing.assert_allclose(normalized, [[[0.0, 1.0], [0.0, 0.5]]])
    assert VolumeData.from_array(np.full((1, 1, 2), np.nan)).value_range() == (0.0, 1.0)


def test_display_box_rules():
    volume = _ramp_volume()
    # same unit and ratios within 10x: physical lengths
    lengths = np.array([volume.extent(a)[1] - volume.extent(a)[0] for a in range(3)])
    np.testing.assert_allclose(volume.display_box(), lengths / lengths.max())
    volume.units = ("mm", "mm", "deg")
    assert volume.display_box() == (1.0, 1.0, 1.0)
    volume.box_aspect = (1, 1, 4)
    assert volume.display_box() == (0.25, 0.25, 1.0)


def test_brightest_along_picks_the_bright_voxel():
    values = np.zeros((5, 5, 5))
    values[2, 2, 4] = 10
    volume = VolumeData.from_array(values)
    samples = np.array([[2.5, 2.5, z + 0.5] for z in range(5)])
    assert volume.brightest_along(samples) == 4
    empty = VolumeData.from_array(np.full((2, 2, 2), np.nan))
    assert empty.brightest_along(np.array([[0.5, 0.5, 0.5]])) is None


# ---------------------------------------------------------------------- gridding
def test_grid_from_points_regular_grid():
    xs, ys, zs = np.meshgrid([0, 1], [0, 1, 2], [5, 6], indexing="ij")
    values = np.arange(xs.size, dtype=float)
    grid = grid_from_points(xs.ravel(), ys.ravel(), zs.ravel(), values)
    assert grid.values.shape == (2, 3, 2)
    np.testing.assert_array_equal(grid.axes[1], [0, 1, 2])
    np.testing.assert_array_equal(grid.values.ravel(), values)
    assert grid.newest == (1, 2, 1)
    assert grid.slow_axis == 0  # "ij" order: the first axis moves least often


def test_grid_from_points_averages_repeated_points_and_keeps_missing_values():
    grid = grid_from_points([0, 0, 1], [0, 0, 0], [0, 0, 0], [1.0, 3.0, np.nan])
    np.testing.assert_array_equal(grid.values[:, 0, 0], [2.0, np.nan])


def _planned_grid():
    """Rows of a 2 x 2 x 3 grid, x slowest and z fastest."""
    return np.array(np.meshgrid([0, 1], [0, 1], [0, 1, 2], indexing="ij")).reshape(3, -1).T


def test_grid_from_points_uses_the_planned_grid_for_a_running_scan():
    planned = _planned_grid()
    measured = planned[:5] + 1e-4  # readback jitter
    grid = grid_from_points(*measured.T, np.ones(5), plan=GridPlan(planned.tolist()))
    assert grid.values.shape == (2, 2, 3)
    assert np.count_nonzero(np.isfinite(grid.values)) == 5
    np.testing.assert_array_equal(grid.axes[2], [0, 1, 2])
    assert grid.newest == (0, 1, 1) and grid.slow_axis == 0


def test_grid_plan_picks_its_columns_and_counts_bursts():
    planned = _planned_grid()
    plan = GridPlan(planned[:, [2, 0, 1]], columns=(1, 2, 0), repeats=2)
    np.testing.assert_array_equal(plan.positions[::2], planned)
    points = np.repeat(planned, 2, axis=0)
    grid = grid_from_points(*points.T, np.arange(24.0), plan=plan)
    np.testing.assert_array_equal(grid.values.ravel(), np.arange(12) * 2 + 0.5)


def test_grid_from_points_places_points_by_their_readout_number():
    # readouts 1 and 2 never arrived; the others keep their planned voxels
    planned, rows = _planned_grid(), np.array([0, 3, 4])
    measured = planned[rows] + 0.3  # far off, but closer to the plan than half a step
    grid = grid_from_points(*measured.T, np.array([1.0, 2, 3]), plan=GridPlan(planned), rows=rows)
    np.testing.assert_array_equal(np.flatnonzero(np.isfinite(grid.values)), rows)


def test_grid_from_points_drops_a_plan_the_points_do_not_follow():
    planned = _planned_grid()
    grid = grid_from_points(*(planned + 10).T, np.ones(12), plan=GridPlan(planned))
    np.testing.assert_array_equal(grid.axes[0], [10, 11])
    # more readouts than planned
    twice = np.vstack([planned, planned])
    grid = grid_from_points(*twice.T, np.ones(24), plan=GridPlan(planned))
    assert np.isfinite(grid.values).all()


def test_grid_from_points_merges_readback_jitter():
    rng = np.random.default_rng(3)
    xs, ys, zs = np.meshgrid([0, 1, 2, 3], [0, 1, 2], [0, 0.5], indexing="ij")
    points = np.column_stack([xs.ravel(), ys.ravel(), zs.ravel()])
    measured = points + rng.uniform(-2e-3, 2e-3, size=points.shape)
    # the slow axes keep one readback per row, as a real grid scan reports them
    row = rng.uniform(-8e-3, 8e-3, size=(1, 3, 2))
    measured[:, 1] = (ys + row).ravel()
    grid = grid_from_points(*measured.T, np.arange(len(points), dtype=float))
    assert grid.values.shape == (4, 3, 2)
    np.testing.assert_allclose(grid.axes[0], [0, 1, 2, 3], atol=2e-3)
    np.testing.assert_allclose(grid.axes[1], [0, 1, 2], atol=8e-3)
    assert np.isfinite(grid.values).all()
    assert grid.slow_axis == 0  # jitter does not count as a move


def test_grid_from_points_keeps_distinct_single_positions():
    # a line of positions, each visited once, is not mistaken for jitter
    x = np.linspace(0, 1, 11)
    grid = grid_from_points(x, np.zeros(11), np.zeros(11), np.ones(11))
    assert grid.values.shape == (11, 1, 1)
    np.testing.assert_allclose(grid.axes[0], x)


def test_grid_from_points_bins_scattered_points():
    rng = np.random.default_rng(1)
    points = rng.uniform(0, 1, size=(2000, 3))
    grid = grid_from_points(*points.T, np.ones(2000), max_bins=8)
    assert grid.values.shape == (8, 8, 8)
    assert np.nanmax(grid.values) == pytest.approx(1.0)
    assert grid.axes[0][0] > 0 and grid.axes[0][-1] < 1
    # planned or measured makes no difference: scattered positions span no grid of their own
    planned = grid_from_points(*points.T, np.ones(2000), plan=GridPlan(points))
    assert planned.values.shape == (128, 128, 128)


def test_grid_from_points_keeps_a_filled_grid_finer_than_the_bins():
    xs, ys = np.meshgrid(np.arange(20), np.arange(3), indexing="ij")
    grid = grid_from_points(xs.ravel(), ys.ravel(), np.zeros(60), np.ones(60), max_bins=8)
    assert grid.values.shape == (20, 3, 1)


def test_grid_from_points_without_points():
    for columns in ([[], [], [], []], [[np.nan], [0], [0], [1]]):
        grid = grid_from_points(*columns)
        assert grid.values.shape == (1, 1, 1) and grid.newest is None
        assert np.isnan(grid.values).all()


# ---------------------------------------------------------------------- beam simulation
def test_astigmatic_beam_focuses_where_the_marks_say():
    volume = simulate_astigmatic_beam(n_z=41, n_xy=64, pupil_samples=128, pupil_radius=24)
    intensity, x, z = volume.values, volume.axes[0], volume.axes[2]

    def rms_width(axis):
        profile = intensity.sum(axis=1 - axis)  # (n, nz) profile along x or y
        mean = (profile * x[:, None]).sum(0) / profile.sum(0)
        return np.sqrt((profile * (x[:, None] - mean) ** 2).sum(0) / profile.sum(0))

    width_x, width_y = rms_width(0), rms_width(1)
    marks = {m.label: m.coordinate for m in volume.marks}
    sagittal, least, tangential = (c * 1e3 for c in focus_positions(1e-9, 2.5e-3, 1.0))
    assert marks["Sagittal focus"] == pytest.approx(sagittal)
    step = z[1] - z[0]
    assert z[np.argmin(width_y)] == pytest.approx(sagittal, abs=step)  # horizontal line
    assert z[np.argmin(width_x)] == pytest.approx(tangential, abs=step)  # vertical line
    round_at = z[np.argmin(np.abs(width_x - width_y))]
    assert round_at == pytest.approx(least, abs=step)
    assert volume.up_axis == 1 and volume.units == ("µm", "µm", "mm")


# ---------------------------------------------------------------------- GL helpers
def test_ray_box_hit_and_miss():
    size = np.array([2.0, 2.0, 2.0])
    hit = ray_box(np.array([1.0, 1.0, -5.0]), np.array([0.0, 0.0, 1.0]), size)
    assert hit == pytest.approx((5.0, 7.0))
    assert ray_box(np.array([5.0, 5.0, -5.0]), np.array([0.0, 0.0, 1.0]), size) is None
    # starting inside the box enters at t = 0
    assert ray_box(np.array([1.0, 1.0, 1.0]), np.array([1.0, 0.0, 0.0]), size)[0] == 0.0


@pytest.mark.parametrize("axis", [0, 1, 2])
def test_plane_matrix_puts_the_image_on_the_cut(axis):
    matrix = plane_matrix(axis, 3.5)
    p, q = VolumeData.plane_axes(axis)
    mapped = matrix.map(QVector4D(2.0, 5.0, 0.0, 1.0))
    point = np.array([mapped.x(), mapped.y(), mapped.z()])
    assert point[axis] == pytest.approx(3.5)
    assert point[p] == pytest.approx(2.0)
    assert point[q] == pytest.approx(5.0)
    corners = frame_points((4, 5, 6), axis, 3.5)
    assert corners.shape == (5, 3) and np.all(corners[:, axis] == 3.5)


def test_volume_and_plane_colouring():
    lut = np.stack([np.arange(256)] * 3, axis=1).astype(np.ubyte)
    rgba = volume_rgba(np.array([[[0.0, 0.04, 1.0]]]), lut, opacity=1.0, threshold=0.05)
    assert rgba.shape == (1, 1, 3, 4)
    assert rgba[0, 0, 0, 3] == 0 and rgba[0, 0, 1, 3] == 0  # below the threshold
    assert rgba[0, 0, 2, 3] == 255
    plane = plane_rgba(np.array([[np.nan, 0.0, 1.0]]), lut)
    assert plane[0, 0, 3] == 0  # no data: transparent
    assert 0 < plane[0, 1, 3] < plane[0, 2, 3] == 255


def test_volume_full_of_high_values_is_thinned_out():
    lut = np.zeros((256, 3), dtype=np.ubyte)
    full = volume_rgba(np.ones((10, 10, 30)), lut, opacity=1.0)[..., 3]
    assert full.max() == pytest.approx(255 * gl_volume_view.MAX_CROSSED / 10, abs=1)
    running = np.ones((10, 10, 30))
    running[:, :, 6:] = 0.0  # a scan that has filled its first layers looks the same
    assert volume_rgba(running, lut, opacity=1.0)[..., 3].max() == full.max()
    beam = np.zeros((10, 10, 30))
    beam[5, 5] = 1.0
    assert volume_rgba(beam, lut, opacity=1.0)[..., 3].max() == 255


def test_projections_of_a_running_scan_compare_only_measured_voxels():
    values = np.full((2, 2, 4), np.nan)
    values[0, 0] = 10.0
    values[0, 1, :2] = 11.0  # half filled
    values[1, 0, 0] = 12.0
    lut = np.zeros((256, 3), dtype=np.ubyte)
    colours = volume_job.colour_volume(VolumeData.from_array(values), lut, opacity=0.5)
    np.testing.assert_allclose(colours.projections[2], [[0.0, 0.5], [1.0, 0.0]])


def test_items_upload_again_after_their_context_is_gone(qtbot):
    gl = pytest.importorskip("pyqtgraph.opengl")
    volume = gl.GLVolumeItem(np.zeros((2, 2, 2, 4), dtype=np.ubyte))
    image = gl.GLImageItem(np.zeros((2, 2, 4), dtype=np.ubyte))
    box = gl.GLBoxItem()
    items = [volume, image, box.lineplot]
    volume.texture, volume._needUpload = 1, False
    image.texture, image._needUpdate = 2, False
    box.lineplot.dirty_bits = type(box.lineplot.dirty_bits)(0)
    buffers = [item.m_vbo_position for item in items]
    gl_volume_view._forget_gl_resources([volume, image, box])
    assert volume.texture is None and volume._needUpload
    assert image.texture is None and image._needUpdate
    assert box.lineplot.dirty_bits
    assert all(item.m_vbo_position is not old for item, old in zip(items, buffers))


def test_3d_view_draws_in_every_window_it_is_moved_to(qtbot, capsys):
    if not opengl_status(refresh=True).available:
        pytest.skip("needs OpenGL")
    volume = _ramp_volume()
    rgba = volume_rgba(volume.normalized(), np.full((256, 3), 255, dtype=np.ubyte), opacity=1.0)
    windows = [QWidget(), QWidget()]
    views = [gl_volume_view.VolumeGLView(), gl_volume_view.VolumeGLView()]
    for window, view in zip(windows, views):
        qtbot.addWidget(window)
        window.resize(200, 200)
        QVBoxLayout(window).addWidget(view)
        view.set_volume(volume, rgba)
        window.show()
        qtbot.waitExposed(window)
    # Drawing the walls first makes the second view build its shader programs in another order.
    views[1].set_projections({0: np.ones((5, 6))}, QColor("white"))

    def brightness(view):
        return pg.imageToArray(view.canvas.grabFramebuffer(), copy=True)[..., :3].max()

    assert all(brightness(view) > 200 for view in views)
    windows[1].layout().addWidget(views[0])
    qtbot.waitUntil(views[0].canvas.isValid)
    assert all(brightness(view) > 200 for view in views)
    assert "Error while drawing" not in capsys.readouterr().out


def test_opengl_status_can_be_turned_off(monkeypatch):
    monkeypatch.setenv(gl_volume_view.DISABLE_ENV, "1")
    info = opengl_status()
    assert not info.available
    assert gl_volume_view.DISABLE_ENV in info.message


def test_opengl_status_refuses_indirect_glx(monkeypatch):
    monkeypatch.delenv(gl_volume_view.DISABLE_ENV, raising=False)
    monkeypatch.setenv("LIBGL_ALWAYS_INDIRECT", "1")
    info = opengl_status(refresh=True)
    assert not info.available and "LIBGL_ALWAYS_INDIRECT" in info.message


@pytest.mark.parametrize(
    "ssh, display, remote",
    [
        ("1.2.3.4 5 6.7.8.9 22", "localhost:10.0", True),
        ("", "localhost:10.0", False),
        ("1.2.3.4 5 6.7.8.9 22", ":0", False),
    ],
)
def test_remote_x11_display(monkeypatch, ssh, display, remote):
    monkeypatch.setenv("SSH_CONNECTION", ssh)
    monkeypatch.setenv("DISPLAY", display)
    assert gl_volume_view.remote_x11_display() is remote


def test_opengl_status_reports_the_offscreen_platform(monkeypatch):
    monkeypatch.delenv(gl_volume_view.DISABLE_ENV, raising=False)
    info = opengl_status(refresh=True)
    if not info.available:
        assert "OpenGL" in info.message


# ---------------------------------------------------------------------- widget
@pytest.fixture
def volume_plot(qtbot, mocked_client, monkeypatch):
    monkeypatch.setenv(gl_volume_view.DISABLE_ENV, "1")
    widget = create_widget(qtbot, VolumePlot, client=mocked_client)
    yield widget
    # a job that still runs would reach into the next test
    qtbot.waitUntil(lambda: QThreadPool.globalInstance().activeThreadCount() == 0, timeout=5000)


@pytest.fixture
def settle(volume_plot, qtbot):
    """Wait until the background jobs of the widget are done and shown."""

    def wait():
        qtbot.waitUntil(
            lambda: volume_plot._job is None and not volume_plot._job_wanted, timeout=5000
        )

    return wait


def test_volume_plot_without_opengl_keeps_the_2d_cut(volume_plot, settle):
    assert not volume_plot.gl_view.available
    assert "turned off" in volume_plot.gl_view.note.text()
    volume_plot.load_demo()
    settle()
    assert volume_plot.main_image.raw_data is not None
    assert volume_plot.gl_view.pick(QPointF(10, 10), volume_plot.volume, 2) is None


def test_load_demo_pins_the_three_foci(volume_plot, settle):
    volume_plot.load_demo()
    settle()
    labels = [cut["label"] for cut in volume_plot.pinned_cuts()]
    assert labels == ["Sagittal focus", "Disk of least confusion", "Tangential focus"]
    assert len(volume_plot._thumbs) == 3
    assert volume_plot.pins_scroll.isVisibleTo(volume_plot)
    assert not volume_plot.pins_hint.isVisibleTo(volume_plot)
    assert volume_plot.cut_axis == "z"
    assert volume_plot.x_label == "x" and volume_plot.x_label_units == "µm"


def test_set_volume_and_cut_controls(volume_plot):
    volume = _ramp_volume()
    volume_plot.set_volume(
        volume.values, *volume.axes, labels=volume.labels, units=volume.units, value_label="I"
    )
    assert volume_plot.cut_index == 3  # middle of six
    assert volume_plot.cut_slider.maximum() == 5
    volume_plot.cut_index = 99
    assert volume_plot.cut_index == 5
    assert volume_plot.cut_coordinate() == pytest.approx(1.0)
    np.testing.assert_array_equal(volume_plot.main_image.raw_data, volume.values[:, :, 5])
    assert volume_plot.cut_label.text() == "samz = 1 mm"

    volume_plot.cut_axis = "x"
    assert volume_plot.cut_index == 2 and volume_plot.cut_slider.maximum() == 3
    assert volume_plot.axis_buttons.checkedId() == 0
    # cut through x shows (samy, samz); samy is the longer box side and lies horizontal
    np.testing.assert_array_equal(volume_plot.main_image.raw_data, volume.values[2])
    assert volume_plot.x_label == "samy"

    volume_plot.cut_axis = "w"  # refused (SafeProperty logs it), the axis stays
    assert volume_plot.cut_axis == "x"


def test_slider_moves_the_cut(volume_plot, qtbot):
    volume = _ramp_volume()
    volume_plot.set_volume(volume.values)
    volume_plot.cut_slider.setValue(1)
    qtbot.waitUntil(lambda: volume_plot.cut_index_label.text() == "2 / 6")
    np.testing.assert_array_equal(volume_plot.main_image.raw_data, volume.values[:, :, 1])


def test_pin_go_and_remove(volume_plot):
    volume_plot.set_volume(_ramp_volume().values)
    volume_plot.pin_cut()
    volume_plot.pin_cut()  # the same cut twice is pinned once
    assert len(volume_plot.pinned_cuts()) == 1
    volume_plot.cut_axis = "y"
    volume_plot.pin_cut(label="mine")
    assert [c["axis"] for c in volume_plot.pinned_cuts()] == ["y", "z"]
    volume_plot._go_to_pin((2, 3))
    assert volume_plot.cut_axis == "z" and volume_plot.cut_index == 3
    assert [t.isChecked() for t in volume_plot._thumbs] == [False, True]
    volume_plot._thumbs[0].remove_requested.emit((1, 2, "mine"))
    assert len(volume_plot.pinned_cuts()) == 1
    volume_plot.clear_pinned_cuts()
    assert volume_plot.pinned_cuts() == [] and volume_plot._thumbs == []
    assert volume_plot.pins_hint.isVisibleTo(volume_plot)


def test_display_properties(volume_plot):
    volume_plot.set_volume(_ramp_volume().values)
    volume_plot.mouse_mode = "follow"
    assert volume_plot.toolbar.components.get_action("volume_mode_follow").action.isChecked()
    assert not volume_plot.toolbar.components.get_action("volume_mode_click").action.isChecked()
    volume_plot.mouse_mode = "drag"  # refused, the mode stays
    assert volume_plot.mouse_mode == "follow"
    volume_plot.clip_volume = True
    assert volume_plot.toolbar.components.get_action("volume_clip").action.isChecked()
    volume_plot.show_projections = False
    assert not volume_plot.config.show_projections
    volume_plot.opacity = 3
    assert volume_plot.opacity == 1.0
    lut_before = volume_plot._lut.copy()
    volume_plot.color_map = "viridis"
    assert volume_plot.color_map == "viridis"
    assert not np.array_equal(lut_before, volume_plot._lut)


def test_empty_cut_shows_a_hint(volume_plot):
    values = np.full((3, 3, 3), np.nan)
    values[:, :, 0] = 1.0
    volume_plot.set_volume(values)
    volume_plot.cut_index = 2
    assert volume_plot._empty_hint.isVisible()
    volume_plot.cut_index = 0
    assert not volume_plot._empty_hint.isVisible()


def test_click_and_follow_modes_use_the_pick(volume_plot, settle):
    volume_plot.set_volume(_ramp_volume().values)
    settle()
    with mock.patch.object(volume_plot.gl_view, "pick", return_value=1):
        volume_plot._on_gl_click(QPointF(5, 5), 0)
        assert volume_plot.cut_index == 1 and volume_plot.pinned_cuts() == []
        volume_plot._on_gl_click(QPointF(5, 5), 0x02000000)  # Shift
        assert len(volume_plot.pinned_cuts()) == 1
    volume_plot.mouse_mode = "follow"
    with mock.patch.object(volume_plot.gl_view, "pick", return_value=4):
        volume_plot._on_gl_hover(QPointF(5, 5))
        volume_plot._apply_cut()
        assert volume_plot.cut_index == 4
        volume_plot._on_gl_click(QPointF(5, 5), 0)  # click pins in follow mode
    assert len(volume_plot.pinned_cuts()) == 2


class _FakeSubscription:
    """Stand-in for QtDataSubscription, as in the heatmap tests."""

    def __init__(self, client, sources, scan="live", update_rate=5.0):
        self.client = client
        self.sources = list(sources)
        self.scan = scan
        self.groups = {}
        self.unbound_sources = []
        self.closed = False

    def close(self):
        self.closed = True


@pytest.fixture
def subscriptions(monkeypatch):
    """Data subscriptions the widget made, newest last; the test feeds the updates itself."""
    made = []

    def factory(client, sources, **options):
        made.append(_FakeSubscription(client, sources, **options))
        return made[-1]

    fake_data_subscriptions(monkeypatch, factory)
    return made


def _update(scan_id, points, values):
    n = len(values)

    def source(dev, column):
        return SourceData(
            device=dev,
            entry=dev,
            kind="monitored",
            ordinals=tuple(range(n)),
            values=tuple(float(v) for v in column),
            timestamps=tuple(float(i) for i in range(n)),
            complete=True,
        )

    return SubscriptionUpdate(
        scan_id=scan_id,
        reason="live",
        sources={
            ("samx", "samx"): source("samx", points[:, 0]),
            ("samy", "samy"): source("samy", points[:, 1]),
            ("samz", "samz"): source("samz", points[:, 2]),
            ("bpm4i", "bpm4i"): source("bpm4i", values),
        },
        aligned_ordinals=tuple(range(n)),
        complete=True,
    )


def _grid_status(scan_id, burst=1, **changes):
    """Status of grid_scan(samz, 3 pts, samx, 2 pts, samy, 2 pts), and its (x, y, z) rows."""
    slow, mid, fast = np.meshgrid([0, 1, 2], [0, 1], [0, 1], indexing="ij")
    planned_zxy = np.column_stack([slow.ravel(), mid.ravel(), fast.ravel()]).astype(float)
    status = {
        "scan_id": scan_id,
        "status": "open",
        "scan_name": "grid_scan",
        "scan_report_devices": ["samz", "samx", "samy"],
        "num_monitored_readouts": len(planned_zxy) * burst,
        "request_inputs": {"arg_bundle": ["samz", 0, 2, 3, "samx", 0, 1, 2, "samy", 0, 1, 2]},
        "info": {
            "positions": planned_zxy.tolist(),
            "burst_at_each_point": burst,
            "scan_queue": "primary",
        },
    }
    return {**status, **changes}, planned_zxy[:, [1, 2, 0]]


@pytest.fixture
def live_plot(volume_plot, subscriptions):
    """A plot of bpm4i over samx, samy, samz that waits for a scan."""
    volume_plot.client.queue.scan_storage.current_scan = None
    with mock.patch.object(volume_plot.client, "history", []):
        volume_plot.plot("samx", "samy", "samz", "bpm4i")
    return volume_plot


def test_live_grid_scan_fills_the_planned_grid(live_plot, subscriptions, settle):
    assert subscriptions[-1].scan == "live"
    assert subscriptions[-1].sources == [
        ("samx", "samx"),
        ("samy", "samy"),
        ("samz", "samz"),
        ("bpm4i", "bpm4i"),
    ]
    status, planned = _grid_status("s1")
    live_plot.on_scan_status(status, {})
    live_plot._on_data_update(_update("s1", planned[:6], np.arange(6.0)))
    settle()
    assert live_plot.volume.shape == (2, 2, 3)
    assert np.count_nonzero(np.isfinite(live_plot.volume.values)) == 6
    # the cut follows the layer that receives data, on the slow axis
    assert live_plot.cut_axis == "z" and live_plot.cut_index == 1
    live_plot._on_data_update(_update("s1", planned[:10], np.arange(10.0)))
    settle()
    assert live_plot.cut_index == 2
    # once the user moves the cut it stays put
    live_plot.cut_slider.setValue(0)
    live_plot._on_data_update(_update("s1", planned, np.arange(12.0)))
    settle()
    assert live_plot.cut_index == 0
    assert np.isfinite(live_plot.volume.values).all()


@pytest.mark.parametrize("attribute, value, name", [("cut_axis", "x", "x"), ("cut_index", 0, "z")])
def test_a_cut_set_by_a_script_stops_following_too(live_plot, settle, attribute, value, name):
    status, planned = _grid_status("s1")
    live_plot.on_scan_status(status, {})
    live_plot._on_data_update(_update("s1", planned[:6], np.arange(6.0)))
    settle()
    setattr(live_plot, attribute, value)
    index = live_plot.cut_index
    live_plot._on_data_update(_update("s1", planned, np.arange(12.0)))
    settle()
    assert (live_plot.cut_axis, live_plot.cut_index) == (name, index)


def test_scan_status_after_the_first_data_still_gives_the_full_grid(live_plot, settle):
    status, planned = _grid_status("s2")
    live_plot._on_data_update(_update("s2", planned[:5], np.arange(5.0)))
    settle()
    assert live_plot.volume.shape != (2, 2, 3)
    live_plot.on_scan_status(status, {})
    settle()
    assert live_plot.volume.shape == (2, 2, 3)
    assert np.count_nonzero(np.isfinite(live_plot.volume.values)) == 5
    # later updates of the same scan keep the plan; repeated status messages change nothing
    live_plot.on_scan_status(status, {})
    live_plot._on_data_update(_update("s2", planned[:7], np.arange(7.0)))
    settle()
    assert live_plot.volume.shape == (2, 2, 3)
    assert np.count_nonzero(np.isfinite(live_plot.volume.values)) == 7


def test_a_growing_grid_keeps_camera_pins_and_cut(live_plot, settle):
    # no plan: the grid grows with the scan
    _, planned = _grid_status("s1")
    live_plot._on_data_update(_update("s1", planned[:8], np.arange(8.0)))
    settle()
    assert live_plot.volume.shape == (2, 2, 2)
    live_plot.cut_index = 1
    live_plot.pin_cut("mine")
    thumb = live_plot._thumbs[0]
    with mock.patch.object(live_plot.gl_view, "set_volume") as set_volume:
        live_plot._on_data_update(_update("s1", planned, np.arange(12.0)))
        settle()
    assert set_volume.call_args.kwargs == {"reset_camera": False}
    assert live_plot.volume.shape == (2, 2, 3)
    assert live_plot.cut_index == 1
    assert live_plot._thumbs == [thumb]  # updated in place, so a click on it is not lost


def test_a_new_scan_replaces_the_volume_with_its_first_data(live_plot, settle):
    status, planned = _grid_status("s1")
    live_plot.on_scan_status(status, {})
    live_plot._on_data_update(_update("s1", planned, np.arange(12.0)))
    settle()
    first = live_plot.volume
    live_plot.pin_cut()
    live_plot.on_scan_status(_grid_status("s2")[0], {})
    assert live_plot.scan_id == "s2" and live_plot.volume is first
    live_plot._on_data_update(_update("s2", planned[:3], np.arange(3.0)))
    settle()
    assert np.count_nonzero(np.isfinite(live_plot.volume.values)) == 3
    assert live_plot.pinned_cuts() == []


def test_scan_of_another_queue_is_ignored(live_plot):
    status, _ = _grid_status("s1")
    status["info"]["scan_queue"] = "other"
    live_plot.on_scan_status(status, {})
    assert live_plot.scan_id is None


def test_scan_status_is_ignored_while_a_static_volume_is_shown(live_plot, subscriptions):
    live_plot.set_volume(_ramp_volume().values)
    assert subscriptions[-1].closed
    live_plot.on_scan_status(_grid_status("s3")[0], {})
    assert live_plot.volume is not None
    assert live_plot.scan_id != "s3"


def test_idle_plot_shows_the_last_scan_until_the_next_one_starts(
    volume_plot, subscriptions, settle
):
    """The plan of a finished scan comes from its file, where the inputs are JSON."""
    volume_plot.client.queue.scan_storage.current_scan = None
    status, planned = _grid_status("old")
    metadata = {**status, **status["info"], "positions": np.array(status["info"]["positions"])}
    metadata["request_inputs"] = {"arg_bundle": json.dumps(status["request_inputs"]["arg_bundle"])}
    history = mock.MagicMock(_scan_ids=["older", "old"])
    history.__len__.return_value = 2
    item = SimpleNamespace(metadata={"bec": metadata})
    with (
        mock.patch.object(volume_plot.client, "history", history),
        mock.patch.object(volume_plot, "_find_scan_item", return_value=item),
        mock.patch.object(volume_plot, "_ignores_scan_status", return_value=False),
    ):
        volume_plot.plot("samx", "samy", "samz", "bpm4i")
        assert subscriptions[-1].scan == "old"
        # stopped after five points; the grid is still the planned one
        volume_plot._on_data_update(_update("old", planned[:5], np.arange(5.0)))
        settle()
        assert volume_plot.volume.shape == (2, 2, 3)
        volume_plot.on_scan_status(_grid_status("new")[0], {})
        assert subscriptions[-1].scan == "live" and subscriptions[-2].closed


def test_plot_of_one_finished_scan_does_not_follow_new_ones(volume_plot, subscriptions):
    with mock.patch.object(volume_plot, "_find_scan_item", return_value=None):
        volume_plot.plot("samx", "samy", "samz", "bpm4i", scan_id="s7")
    assert subscriptions[-1].scan == "s7"
    volume_plot.on_scan_status(_grid_status("s8")[0], {})
    assert volume_plot.scan_id == "s7" and not subscriptions[-1].closed


def test_plan_of_any_scan_that_announces_every_readout(live_plot):
    def plan(**changes):
        status, _ = _grid_status("s1")
        info = {**status["info"], **changes.pop("info", {})}
        return live_plot._plan_from_scan_info(
            live_plot._flat_scan_info({**status, "info": info, **changes})
        )

    _, planned = _grid_status("s1")
    np.testing.assert_array_equal(plan().positions, planned)
    np.testing.assert_array_equal(plan(scan_name="list_scan").positions, planned)
    burst = plan(num_monitored_readouts=24, info={"burst_at_each_point": 2})
    np.testing.assert_array_equal(burst.positions, np.repeat(planned, 2, axis=0))
    assert plan(num_monitored_readouts=100) is None  # a fly scan
    assert plan(scan_name="list_scan", scan_report_devices=["samx", "samy"]) is None
    assert plan(info={"positions": []}) is None
    live_plot.config.device_x = None
    assert plan() is None


# ---------------------------------------------------------------------- background jobs
def test_heavy_work_runs_outside_the_gui_thread(live_plot, settle, monkeypatch):
    seen = {}

    def spy(module, name):
        original = getattr(module, name)

        def call(*args, **kwargs):
            seen.setdefault(name, set()).add(threading.get_ident())
            return original(*args, **kwargs)

        monkeypatch.setattr(module, name, call)

    spy(volume_job, "grid_from_points")
    spy(volume_job, "colour_volume")
    spy(volume_plot_module, "simulate_astigmatic_beam")
    status, planned = _grid_status("s1")
    live_plot.on_scan_status(status, {})
    live_plot._on_data_update(_update("s1", planned, np.arange(12.0)))
    settle()
    live_plot.opacity = 0.9
    settle()
    live_plot.load_demo()
    settle()
    assert set(seen) == {"grid_from_points", "colour_volume", "simulate_astigmatic_beam"}
    assert threading.main_thread().ident not in set().union(*seen.values())


def test_only_the_newest_update_waits_for_a_busy_worker(live_plot, settle, monkeypatch):
    started, release, gridded = threading.Event(), threading.Event(), []
    original = volume_job.grid_from_points

    def slow(x, *args, **kwargs):
        gridded.append(len(x))
        started.set()
        release.wait(5)
        return original(x, *args, **kwargs)

    monkeypatch.setattr(volume_job, "grid_from_points", slow)
    status, planned = _grid_status("s1")
    live_plot.on_scan_status(status, {})
    for n in range(1, 13):
        live_plot._on_data_update(_update("s1", planned[:n], np.arange(float(n))))
    # a new colour map while the worker is busy must not push the data out of the queue
    live_plot.color_map = "viridis"
    assert started.wait(5)
    release.set()
    settle()
    assert gridded == [1, 12]
    assert np.isfinite(live_plot.volume.values).all()


def test_result_for_something_no_longer_plotted_is_dropped(volume_plot, settle, monkeypatch):
    release = threading.Event()

    def slow_beam(**_):
        release.wait(5)
        return _ramp_volume((3, 3, 3))

    monkeypatch.setattr(volume_plot_module, "simulate_astigmatic_beam", slow_beam)
    volume_plot.load_demo()
    values = _ramp_volume().values
    volume_plot.set_volume(values)
    release.set()
    settle()
    assert volume_plot.volume.shape == values.shape
    assert volume_plot._colours.rgba.shape == values.shape + (4,)


def test_cut_chosen_while_the_volume_is_calculated_is_kept(volume_plot, settle):
    volume_plot.load_demo()
    volume_plot.cut_axis = "x"
    volume_plot.cut_index = 7
    settle()
    assert volume_plot.cut_axis == "x" and volume_plot.cut_index == 7


def test_failed_calculation_is_reported_in_the_plot(volume_plot, settle, monkeypatch):
    monkeypatch.setattr(
        volume_plot_module, "simulate_astigmatic_beam", mock.Mock(side_effect=ValueError("no beam"))
    )
    volume_plot.load_demo()
    settle()
    assert "no beam" in volume_plot._warning_rows[0][1]
    volume_plot.set_volume(_ramp_volume().values)  # and the next job runs
    settle()
    assert volume_plot._colours is not None and volume_plot._warning_rows == []


def test_closing_during_a_calculation(volume_plot, qtbot, monkeypatch):
    release = threading.Event()

    def slow_beam(**_):
        release.wait(5)
        return _ramp_volume()

    monkeypatch.setattr(volume_plot_module, "simulate_astigmatic_beam", slow_beam)
    volume_plot.load_demo()
    volume_plot.close()
    release.set()
    qtbot.waitUntil(lambda: QThreadPool.globalInstance().activeThreadCount() == 0, timeout=5000)
    qtbot.wait(10)
    assert volume_plot.volume is None


def test_volume_marks_survive_as_named_pins(volume_plot):
    volume = _ramp_volume()
    volume.marks = [VolumeMark(axis=0, coordinate=2.0, label="edge")]
    volume_plot.show_volume(volume)
    assert volume_plot.pinned_cuts() == [
        {"axis": "x", "index": 2, "coordinate": 2.0, "label": "edge"}
    ]
    assert volume_plot.cut_axis == "x"


def test_closing_stops_the_feed(live_plot, subscriptions):
    live_plot.close()
    assert subscriptions[-1].closed
    assert live_plot._data_subscription is None


# ---------------------------------------------------------------------- settings
def test_hint_says_why_the_plot_is_empty(volume_plot, subscriptions, settle):
    hint = volume_plot._empty_hint
    assert "Choose the devices" in hint.toPlainText()
    volume_plot.client.queue.scan_storage.current_scan = None
    with mock.patch.object(volume_plot.client, "history", []):
        volume_plot.plot("samx", "samy", "samz", "bpm4i")
    assert hint.toPlainText() == "Waiting for a scan of samx, samy, samz with bpm4i"
    volume_plot.load_demo()
    assert hint.toPlainText() == "Calculating the volume…"
    settle()
    assert not hint.isVisible()


def test_source_properties_start_the_plot_once(volume_plot, subscriptions, qtbot):
    """Qt Designer and saved profiles set the sources one by one."""
    volume_plot.client.queue.scan_storage.current_scan = None
    with mock.patch.object(volume_plot.client, "history", []):
        volume_plot.signal_x = "samx"  # no device yet: ignored
        for name, device in zip(("x", "y", "z", "value"), ("samx", "samy", "samz", "bpm4i")):
            assert getattr(volume_plot, f"device_{name}") == ""
            setattr(volume_plot, f"device_{name}", device)
        volume_plot.signal_x = "samx_setpoint"
        qtbot.waitUntil(lambda: subscriptions != [])
        qtbot.wait(20)
    assert len(subscriptions) == 1
    assert subscriptions[0].sources[0] == ("samx", "samx_setpoint")
    volume_plot.device_y = "no_such_device"  # refused, the plot stays as it is
    assert volume_plot.device_y == "samy"


def test_settings_plot_the_chosen_devices(volume_plot, subscriptions, settle):
    volume_plot.client.queue.scan_storage.current_scan = None
    volume_plot.toolbar.components.get_action("volume_settings").action.trigger()
    dialog = volume_plot._settings_dialog
    form = dialog.widget
    with mock.patch.object(volume_plot.client, "history", []):
        for name, device in zip(("x", "y", "z", "value"), ("samx", "samy", "samz", "bpm4i")):
            form.device_combos[name].set_device(device)
        form.opacity.setValue(80)
        dialog.apply_changes()
        assert volume_plot._config_sources() == [(d, d) for d in ("samx", "samy", "samz", "bpm4i")]
        assert volume_plot.opacity == pytest.approx(0.8)
        # applying the same devices again keeps the plot, and with it camera and cuts
        dialog.apply_changes()
        assert len(subscriptions) == 1
        dialog.accept()
    assert volume_plot._settings_dialog is None
    assert not volume_plot.toolbar.components.get_action("volume_settings").action.isChecked()


def test_settings_change_only_the_display_of_a_static_volume(volume_plot, subscriptions, settle):
    volume_plot.set_volume(_ramp_volume().values)
    volume_plot.show_settings()
    volume_plot._settings_dialog.widget.color_map.colormap = "viridis"
    volume_plot._settings_dialog.accept()
    settle()
    assert volume_plot.color_map == "viridis"
    assert subscriptions == [] and volume_plot.volume is not None
