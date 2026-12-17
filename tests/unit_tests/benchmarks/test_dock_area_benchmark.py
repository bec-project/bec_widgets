from __future__ import annotations

import gc

from qtpy.QtWidgets import QApplication

from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea

ROUNDS = 15
WARMUP_ROUNDS = 2


def test_add_waveform_to_dock_area(benchmark, qtbot, mocked_client):
    """Benchmark adding a Waveform widget to an empty dock area.

    Every round gets its own empty dock area, so a round never pays for the docks of the
    rounds before it. Pending Qt events are processed outside the timed call.
    """
    dock_counts: list[int] = []

    def make_empty_dock_area():
        dock_area = BECDockArea(client=mocked_client)
        qtbot.addWidget(dock_area)
        qtbot.waitExposed(dock_area)
        QApplication.processEvents()
        gc.collect()
        return (dock_area,), {}

    def close_dock_area(dock_area):
        QApplication.processEvents()
        dock_counts.append(len(dock_area.dock_list()))
        dock_area.close()

    def add_waveform(dock_area):
        return dock_area.new("Waveform")

    benchmark.pedantic(
        add_waveform,
        setup=make_empty_dock_area,
        teardown=close_dock_area,
        rounds=ROUNDS,
        warmup_rounds=WARMUP_ROUNDS,
        iterations=1,
    )

    assert dock_counts == [1] * (ROUNDS + WARMUP_ROUNDS)
