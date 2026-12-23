import json

import pytest
from qtpy.QtCore import Qt
from qtpy.QtTest import QTest

from bec_widgets.tests.client_mocks import inject_scan_history
from bec_widgets.tests.utils import create_widget
from bec_widgets.utils.colors import apply_theme
from bec_widgets.utils.settings_dialog import SettingsDialog
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_setting import CurveSetting
from bec_widgets.widgets.plots.waveform.settings.curve_settings.curve_settings_model import (
    CurveSettingsModel,
    fit_models,
    short_model_name,
)
from bec_widgets.widgets.plots.waveform.waveform import Waveform

FIT = "bpm4i-bpm4i-GaussianModel"


@pytest.fixture
def waveform(qtbot, mocked_client_with_dap):
    """An empty waveform with a fit service."""
    wf = create_widget(qtbot, Waveform, client=mocked_client_with_dap)
    wf.x_mode = "auto"
    return wf


@pytest.fixture
def model(waveform):
    """The staged settings of an empty waveform."""
    return CurveSettingsModel(waveform, parent=waveform)


@pytest.fixture
def open_settings(qtbot, waveform):
    """Open the curve settings of the waveform as it is by then."""

    def _open() -> CurveSetting:
        settings = create_widget(qtbot, CurveSetting, parent=None, target_widget=waveform)
        settings.show()
        qtbot.waitExposed(settings)
        return settings

    return _open


@pytest.fixture
def history(waveform, scan_history_factory):
    """Two scans, 1 (hist1) and 2 (hist2), in the history of the waveform's client."""
    messages = inject_scan_history(waveform, scan_history_factory, ("hist1", 1), ("hist2", 2))
    for message in messages:
        waveform.client.history._scan_numbers.append(message.scan_number)
    return messages


def labels(model) -> list[str]:
    return [draft.label for draft in model.drafts]


##################################################
# Model
##################################################


def test_fit_model_names():
    assert short_model_name("GaussianModel") == "Gaussian"
    assert short_model_name("Model") == "Model"
    assert fit_models(None) == []
    assert fit_models("GaussianModel") == ["GaussianModel"]
    assert fit_models(["GaussianModel", "LinearModel"]) == ["GaussianModel", "LinearModel"]


def test_model_reads_curves_with_their_fits(waveform):
    waveform.plot(arg1="bpm4i", dap="GaussianModel")
    waveform.plot(arg1="bpm3a")
    waveform.plot(x=[1, 2], y=[1, 2], label="custom", dap="GaussianModel")

    model = CurveSettingsModel(waveform, parent=waveform)

    assert [(draft.kind, draft.label) for draft in model.drafts] == [
        ("device", "bpm4i-bpm4i"),
        ("dap", FIT),
        ("device", "bpm3a-bpm3a"),
        ("custom", "custom"),
        ("dap", "custom-GaussianModel"),
    ]
    assert model.drafts[1].parent is model.drafts[0]
    assert model.drafts[4].parent is model.drafts[3]
    assert model.selected is model.drafts[0]
    assert model.can_apply()


def test_model_adds_curves_and_fits_to_the_waveform_only_when_applied(waveform, model):
    curve = model.add_curve("bpm4i")
    fit = model.add_fit(curve)
    model.add_curve("bpm3a")
    assert labels(model) == ["bpm4i-bpm4i", FIT, "bpm3a-bpm3a"]
    assert waveform.curves == []

    model.apply()

    assert {curve.name() for curve in waveform.curves} == {"bpm4i-bpm4i", FIT, "bpm3a-bpm3a"}
    assert waveform.get_curve(FIT).config.parent_label == "bpm4i-bpm4i"
    assert waveform.get_curve(FIT).config.color == fit.config.color


def test_new_curves_get_different_colors_beyond_ten_curves(waveform, model):
    """Adding a curve to more than ten used to raise an IndexError."""
    for _ in range(12):
        model.add_curve("bpm4i")
    assert len({draft.config.color for draft in model.drafts}) == 12


def test_new_fits_of_a_curve_start_with_different_models(model):
    curve = model.add_curve("bpm4i")
    first, second = model.add_fit(curve), model.add_fit(curve)
    assert first.models == ["GaussianModel"]
    assert second.models != first.models
    assert model.drafts == [curve, first, second]
    assert model.can_apply()


def test_remove_takes_the_fits_along_and_selects_the_neighbor(model):
    first = model.add_curve("bpm4i")
    fit = model.add_fit(first)
    second = model.add_curve("bpm3a")

    model.select(fit)
    model.remove(fit)
    assert model.selected is first

    model.add_fit(first)
    model.remove(first)
    assert model.drafts == [second]
    assert model.selected is second

    model.remove(second)
    assert model.selected is None


def test_selected_curve_is_listed_whenever_the_model_changes(model):
    """The editor reads the selected curve on each change, so a removed one must not be there."""
    model.add_curve("bpm4i")
    model.add_curve("bpm3a")
    seen = []
    model.changed.connect(lambda: seen.append(model.selected in model.drafts))
    model.remove(model.selected)
    assert seen == [True]


def test_same_curve_twice_can_not_be_applied(model):
    first = model.add_curve("bpm4i")
    second = model.add_curve("bpm4i")
    assert model.problem(first) == ""
    assert model.problem(second) == "Already listed"
    assert not model.can_apply()

    model.set_source(second, "bpm3a", "bpm3a")
    assert model.can_apply()


@pytest.mark.parametrize(
    "device, signal, problem",
    [
        ("", "", "Choose a device"),
        ("nope", "nope", "nope is not a loaded device"),
        ("bpm4i", "", "Choose a signal"),
        ("bpm4i", "not_a_signal", "bpm4i has no signal not_a_signal"),
    ],
)
def test_wrong_source_can_not_be_applied(model, device, signal, problem):
    draft = model.add_curve("bpm4i")
    model.set_source(draft, device, signal)
    assert model.problem(draft) == problem
    assert not model.can_apply()


def test_unknown_fit_model_can_not_be_applied(model):
    fit = model.add_fit(model.add_curve("bpm4i"))
    model.set_models(fit, ["NopeModel"])
    assert model.problem(fit) == "Unknown fit model NopeModel"
    assert not model.can_apply()


def test_plotted_curve_of_an_unloaded_device_does_not_block_other_changes(waveform):
    waveform.plot(arg1="bpm4i")
    model = CurveSettingsModel(waveform, parent=waveform)
    waveform.dev.pop("bpm4i")

    assert model.problem(model.drafts[0]) == "bpm4i is not a loaded device"
    assert model.can_apply()
    model.set_style(model.drafts[0], color="#123456")
    model.apply()
    assert waveform.get_curve("bpm4i-bpm4i").config.color == "#123456"


def test_curve_of_an_earlier_scan(waveform, model, history):
    draft = model.add_curve("bpm4i")
    model.set_source(draft, "bpm4i", "bpm4i", "hist2", 2)
    assert draft.label == "bpm4i-bpm4i-scan-2"
    assert draft.subtitle == "scan 2"
    assert model.can_apply()

    model.apply()

    config = waveform.get_curve("bpm4i-bpm4i-scan-2").config
    assert (config.source, config.scan_id, config.scan_number) == ("history", "hist2", 2)


def test_curve_of_an_earlier_scan_needs_recorded_data(model, history):
    draft = model.add_curve("bpm4i")
    model.set_source(draft, "bpm4i", "bpm4i", "99", None)
    assert model.problem(draft) == "This scan is not in the history"
    model.set_source(draft, "bpm3a", "bpm3a", "hist1", 1)
    assert model.problem(draft) == "bpm3a was not recorded in scan 1"
    model.set_source(draft, "bpm4i", "nope", "hist1", 1)
    assert model.problem(draft) == "nope was not recorded in scan 1"
    assert not model.can_apply()


def test_history_curve_turned_live_leaves_no_history_curve_behind(waveform, history):
    """
    A history curve that is set to follow the live scan must leave the history curves of the
    waveform. Otherwise their next refresh tries to fill a device curve and raises.
    """
    waveform.x_mode = "index"
    curve = waveform.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    model = CurveSettingsModel(waveform, parent=waveform)

    model.set_source(model.drafts[0], "bpm4i", "bpm4i")
    model.apply()
    waveform._refresh_history_curves()

    assert [curve.config.source for curve in waveform.curves] == ["device"]
    assert waveform._history_curves == []
    assert (curve.config.source, curve.config.scan_id) == ("history", "hist1")


def test_edits_do_not_touch_the_plotted_curve(waveform, history):
    """Cancel has to leave the plot as it was."""
    curve = waveform.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    before = curve.config.model_dump()
    model = CurveSettingsModel(waveform, parent=waveform)
    draft = model.drafts[0]

    model.set_color_map("viridis")
    model.set_style(draft, color="#123456", pen_width=9, symbol=None)
    model.set_source(draft, "bpm3a", "bpm3a")
    model.set_x_axis("index")

    assert curve.config.model_dump() == before
    assert waveform.color_palette == "plasma"
    assert waveform.x_mode == "auto"


def test_apply_keeps_custom_curves(waveform):
    """Custom curves can't be loaded from JSON, so they have to stay on the plot."""
    waveform.plot(arg1="bpm4i")
    custom = waveform.plot(
        x=[1, 2, 3], y=[4, 5, 6], label="custom", pen_style="dash", dap="GaussianModel"
    )
    before = custom.config.model_dump()
    model = CurveSettingsModel(waveform, parent=waveform)

    model.add_curve("bpm3a")
    model.apply()

    assert custom in waveform.curves
    assert custom.config.model_dump() == before
    assert [list(data) for data in custom.get_data()] == [[1, 2, 3], [4, 5, 6]]
    fit = waveform.get_curve("custom-GaussianModel")
    assert fit.config.parent_label == "custom"
    assert fit in waveform._dap_curves


def test_device_curve_keeps_its_own_label_until_it_shows_something_else(waveform):
    curve = waveform.plot(device_y="bpm4i", label="my name", dap="GaussianModel")
    model = CurveSettingsModel(waveform, parent=waveform)
    draft = model.drafts[0]
    assert (draft.title, draft.subtitle) == ("my name", "bpm4i · live")

    model.set_style(draft, color="#123456")
    model.apply()
    assert curve in waveform.curves
    assert labels(model) == ["my name", "my name-GaussianModel"]

    model.set_source(model.drafts[0], "bpm3a", "bpm3a")
    model.apply()
    assert labels(model) == ["bpm3a-bpm3a", "bpm3a-bpm3a-GaussianModel"]


def test_custom_curves_can_be_styled_and_removed(waveform):
    first = waveform.plot(x=[1, 2], y=[1, 2], label="first")
    waveform.plot(x=[1, 2], y=[1, 2], label="second", dap="GaussianModel")
    model = CurveSettingsModel(waveform, parent=waveform)

    model.set_style(model.drafts[0], color="#123456", symbol=None)
    model.remove(model.drafts[1])
    model.apply()

    assert waveform.curves == [first]
    assert first.config.color == first.config.symbol_color == "#123456"
    assert first.opts["symbol"] is None


def test_custom_curves_can_be_fitted(waveform):
    waveform.plot(x=[1, 2, 3], y=[4, 5, 6], label="custom")
    model = CurveSettingsModel(waveform, parent=waveform)
    model.add_fit(model.drafts[0])
    model.apply()
    assert waveform.get_curve("custom-GaussianModel").config.parent_label == "custom"
    assert labels(model) == ["custom", "custom-GaussianModel"]


def test_apply_keeps_a_custom_curve_that_was_plotted_in_the_meantime(waveform, model):
    model.add_curve("bpm4i")
    custom = waveform.plot(x=[1, 2], y=[1, 2], label="custom")
    model.apply()
    assert custom in waveform.curves
    assert set(labels(model)) == {"custom", "bpm4i-bpm4i"}


def test_apply_keeps_oversampling_and_parameters_of_a_fit(waveform):
    waveform.plot(arg1="bpm4i")
    waveform.add_dap_curve(
        device_label="bpm4i-bpm4i",
        dap_name="GaussianModel",
        dap_oversample=3,
        dap_parameters={"amplitude": 1.0},
    )
    parameters = waveform.get_curve(FIT).config.signal.dap_parameters
    assert parameters
    model = CurveSettingsModel(waveform, parent=waveform)

    model.set_style(model.drafts[1], color="#123456")
    model.add_curve("bpm3a")  # loads all curves again
    model.apply()

    fit = waveform.get_curve(FIT)
    assert fit.config.color == "#123456"
    assert fit.dap_oversample == 3
    assert fit.config.signal.dap_parameters == parameters


def test_another_fit_model_drops_parameters_but_keeps_oversampling(waveform):
    """Parameters belong to the model they were chosen for, oversampling does not."""
    waveform.plot(arg1="bpm4i")
    waveform.add_dap_curve(
        device_label="bpm4i-bpm4i",
        dap_name="GaussianModel",
        dap_oversample=3,
        dap_parameters={"amplitude": 1.0},
    )
    model = CurveSettingsModel(waveform, parent=waveform)

    model.set_models(model.drafts[1], ["LorentzModel"])
    model.apply()

    signal = waveform.get_curve("bpm4i-bpm4i-LorentzModel").config.signal
    assert signal.dap == "LorentzModel"
    assert signal.dap_oversample == 3
    assert signal.dap_parameters is None


def test_fit_with_several_models(waveform, model):
    fit = model.add_fit(model.add_curve("bpm4i"))
    model.set_models(fit, ["GaussianModel", "GaussianModel", "LorentzModel"])
    assert fit.title == "Gaussian + Gaussian + Lorentz fit"

    model.apply()

    config = waveform.get_curve(f"{FIT}+GaussianModel+LorentzModel").config
    assert fit_models(config.signal.dap) == ["GaussianModel", "GaussianModel", "LorentzModel"]
    assert model.drafts[1].models == ["GaussianModel", "GaussianModel", "LorentzModel"]


def test_style_changes_keep_the_plotted_data(waveform):
    curve = waveform.plot(arg1="bpm4i")
    curve.setData([1, 2, 3], [4, 5, 6])
    model = CurveSettingsModel(waveform, parent=waveform)

    model.set_style(model.drafts[0], pen_style="dash", pen_width=2, symbol="s", symbol_size=9)
    model.apply()

    assert waveform.curves == [curve]
    assert list(curve.get_data()[1]) == [4, 5, 6]
    assert (curve.config.pen_style, curve.config.pen_width) == ("dash", 2)
    assert (curve.opts["symbol"], curve.opts["symbolSize"]) == ("s", 9)


def test_color_map_colors_all_curves_but_later_choices_win(waveform, model):
    first = model.add_curve("bpm4i")
    model.add_curve("bpm3a")
    before = [draft.config.color for draft in model.drafts]

    model.set_color_map("viridis")
    assert all(draft.config.color != old for draft, old in zip(model.drafts, before))
    model.set_style(first, color="#123456")
    second_color = model.drafts[1].config.color
    model.apply()

    assert waveform.color_palette == "viridis"
    assert waveform.get_curve("bpm4i-bpm4i").config.color == "#123456"
    assert waveform.get_curve("bpm3a-bpm3a").config.color == second_color


def test_list_keeps_its_order_and_selection_when_applied(waveform):
    """The waveform puts reloaded curves behind custom ones, which must not shuffle the list."""
    waveform.plot(arg1="bpm4i")
    waveform.plot(x=[1, 2], y=[1, 2], label="custom")
    model = CurveSettingsModel(waveform, parent=waveform)
    model.add_curve("bpm3a")

    model.apply()

    assert labels(model) == ["bpm4i-bpm4i", "custom", "bpm3a-bpm3a"]
    assert model.selected is model.drafts[2]


@pytest.mark.parametrize("mode", ["index", "timestamp", "auto"])
def test_x_mode_is_applied(waveform, model, mode):
    model.set_x_axis(mode)
    model.apply()
    assert waveform.x_mode == mode


def test_x_device_is_applied(waveform, model):
    model.set_x_axis("device")
    assert model.x_axis_problem() == "Choose a device"
    assert not model.can_apply()

    model.set_x_axis("device", "samx", "samx")
    assert model.can_apply()
    model.apply()

    assert (waveform.x_axis_mode["name"], waveform.x_axis_mode["entry"]) == ("samx", "samx")
    assert (model.x_mode, model.x_device, model.x_signal) == ("device", "samx", "samx")


##################################################
# Widgets
##################################################


def test_empty_waveform_asks_for_a_device(open_settings):
    settings = open_settings()
    assert settings.empty_text.isVisible()
    assert not settings.editor.isVisible()
    assert settings.x_mode_buttons["auto"].isChecked()
    assert not settings.device_x.isVisible()
    assert settings.add_curve_field.styleSheet() == ""


def test_typed_device_is_added_with_enter(open_settings, qtbot):
    settings = open_settings()
    field = settings.add_curve_field
    for device in ("bpm4i", "bpm3a"):
        QTest.keyClicks(field.lineEdit(), device)
        QTest.keyClick(field.lineEdit(), Qt.Key.Key_Return)
        qtbot.waitUntil(lambda: field.currentText() == "")
    qtbot.wait(20)
    assert labels(settings.model) == ["bpm4i-bpm4i", "bpm3a-bpm3a"]
    assert settings.editor.isVisible()
    assert not settings.empty_text.isVisible()


def test_device_picked_from_the_suggestions_is_added_once(open_settings, qtbot):
    """The completer writes its text into the field after it was chosen."""
    settings = open_settings()
    field = settings.add_curve_field
    QTest.keyClicks(field.lineEdit(), "bpm4")
    popup = field.completer().popup()
    qtbot.waitUntil(popup.isVisible)
    index = popup.model().index(0, 0)
    device = index.data()
    popup.setCurrentIndex(index)
    QTest.keyClick(popup, Qt.Key.Key_Return)
    qtbot.waitUntil(lambda: len(settings.model.drafts) == 1)
    qtbot.wait(20)
    assert [draft.device for draft in settings.model.drafts] == [device]
    assert field.currentText() == ""


def test_unknown_device_is_not_added(open_settings, qtbot):
    settings = open_settings()
    field = settings.add_curve_field
    QTest.keyClicks(field.lineEdit(), "nope")
    QTest.keyClick(field.lineEdit(), Qt.Key.Key_Return)
    qtbot.wait(20)
    assert settings.model.drafts == []
    assert field.currentText() == "nope"
    assert "red" in field.styleSheet()


def test_list_shows_fits_below_their_curve_and_selects(waveform, open_settings):
    waveform.plot(arg1="bpm4i", dap="GaussianModel")
    waveform.plot(arg1="bpm3a")
    settings = open_settings()
    curve_list = settings.curve_list

    assert [item.text(0) for item in curve_list.items()] == ["bpm4i", "Gaussian fit", "bpm3a"]
    assert curve_list.topLevelItemCount() == 2
    curve_list.setCurrentItem(curve_list.topLevelItem(0).child(0))
    assert settings.model.selected.kind == "dap"
    assert settings.editor.fit_box.isVisible()
    assert not settings.editor.data_box.isVisible()
    assert not settings.editor.add_fit_button.isVisible()

    QTest.keyClick(curve_list, Qt.Key.Key_Delete)
    assert [item.text(0) for item in curve_list.items()] == ["bpm4i", "bpm3a"]
    assert curve_list.currentItem().text(0) == "bpm4i"


def test_list_shows_problems(open_settings):
    settings = open_settings()
    settings.model.add_curve("bpm4i")
    settings.model.add_curve("bpm4i")
    first, second = settings.curve_list.items()
    assert (first.problem, second.problem) == ("", "Already listed")
    assert second.toolTip(0) == "Already listed"
    assert settings.editor.subtitle.text() == "Already listed"


def test_editor_changes_device_signal_and_scan(open_settings, waveform, history):
    settings = open_settings()
    draft = settings.model.add_curve("bpm4i")
    editor = settings.editor

    editor.device_combo.setCurrentText("bpm3a")
    assert draft.label == "bpm3a-bpm3a"
    editor.scan_combo.setCurrentText("2")
    assert draft.label == "bpm3a-bpm3a-scan-2"
    assert draft.config.scan_id == "hist2"
    editor.scan_combo.setCurrentText("99")
    assert settings.model.problem(draft) == "This scan is not in the history"
    editor.scan_combo.setCurrentText("live")
    assert draft.label == "bpm3a-bpm3a"
    editor.signal_combo.setEditText("not_a_signal")
    assert settings.model.problem(draft) == "bpm3a has no signal not_a_signal"


def test_editor_shows_the_selected_curve_without_changing_it(open_settings, waveform, history):
    waveform.plot(device_y="bpm4i", signal_y="bpm4i", scan_id="hist1")
    waveform.plot(arg1="samx")
    waveform.plot(arg1="bpm3a", dap="GaussianModel")
    settings = open_settings()
    before = [(draft.label, draft.config.model_dump()) for draft in settings.model.drafts]
    for draft in [*settings.model.drafts, settings.model.drafts[0]]:
        settings.model.select(draft)
    assert settings.editor.scan_combo.currentText() == "1"
    assert settings.editor.device_combo.currentText() == "bpm4i"
    assert before == [(draft.label, draft.config.model_dump()) for draft in settings.model.drafts]


def test_editor_changes_the_models_of_a_fit(open_settings, qtbot):
    settings = open_settings()
    settings.model.add_curve("bpm4i")
    editor = settings.editor
    qtbot.mouseClick(editor.add_fit_button, Qt.MouseButton.LeftButton)
    fit = settings.model.selected
    assert not editor.model_rows[0].remove_button.isVisible()

    qtbot.mouseClick(editor.add_model_button, Qt.MouseButton.LeftButton)
    assert len(fit.models) == len(editor.model_rows) == 2
    editor.model_rows[1].combo.setCurrentText("GaussianModel")
    assert fit.models == ["GaussianModel", "GaussianModel"]
    qtbot.mouseClick(editor.model_rows[0].remove_button, Qt.MouseButton.LeftButton)
    assert fit.models == ["GaussianModel"]
    assert len(editor.model_rows) == 1


def test_editor_changes_the_style(open_settings, qtbot):
    settings = open_settings()
    config = settings.model.add_curve("bpm4i").config
    editor = settings.editor

    qtbot.mouseClick(editor.swatches[3], Qt.MouseButton.LeftButton)
    assert config.color == config.symbol_color == editor.swatches[3].color
    assert [swatch.isChecked() for swatch in editor.swatches].index(True) == 3
    qtbot.mouseClick(editor.line_buttons["dot"], Qt.MouseButton.LeftButton)
    editor.width_spin.setValue(7)
    qtbot.mouseClick(editor.symbol_buttons["s"], Qt.MouseButton.LeftButton)
    editor.symbol_spin.setValue(9)
    assert (config.pen_style, config.pen_width) == ("dot", 7)
    assert (config.symbol, config.symbol_size) == ("s", 9)
    assert [style for style, button in editor.line_buttons.items() if button.isChecked()] == ["dot"]

    qtbot.mouseClick(editor.symbol_buttons[None], Qt.MouseButton.LeftButton)
    assert config.symbol is None
    assert not editor.symbol_spin.isEnabled()


def test_x_device_fields(open_settings, qtbot, waveform):
    settings = open_settings()
    qtbot.mouseClick(settings.x_mode_buttons["device"], Qt.MouseButton.LeftButton)
    assert settings.device_x.isVisible()
    assert settings.x_hint.text() == "Choose a device"
    assert not settings.can_apply()

    settings.device_x.setCurrentText("samx")
    assert (settings.model.x_device, settings.model.x_signal) == ("samx", "samx")
    settings.accept_changes()
    assert waveform.x_axis_mode["name"] == "samx"


def test_refresh_reads_the_waveform_again(open_settings, waveform):
    settings = open_settings()
    waveform.x_mode = "samx"
    waveform.plot(arg1="bpm4i")
    settings.refresh()
    assert settings.x_mode_buttons["device"].isChecked()
    assert settings.device_x.currentText() == "samx"
    assert settings.signal_x.get_signal_name() == "samx"
    assert [item.text(0) for item in settings.curve_list.items()] == ["bpm4i"]


def test_dialog_offers_ok_and_apply_only_for_valid_settings(qtbot, waveform):
    waveform.show_curve_settings_popup()
    dialog: SettingsDialog = waveform.curve_settings_dialog
    model = dialog.widget.model
    ok_button = dialog.button_box.button(dialog.button_box.StandardButton.Ok)

    model.add_curve("bpm4i")
    assert ok_button.isEnabled() and dialog.apply_button.isEnabled()
    second = model.add_curve("bpm4i")
    assert not ok_button.isEnabled() and not dialog.apply_button.isEnabled()
    model.remove(second)

    qtbot.mouseClick(dialog.apply_button, Qt.MouseButton.LeftButton)
    assert [config["label"] for config in json.loads(waveform.curve_json)] == ["bpm4i-bpm4i"]
    assert dialog.isVisible()
    dialog.reject()


def test_enter_in_a_field_does_not_close_the_dialog(qtbot, waveform):
    waveform.show_curve_settings_popup()
    dialog = waveform.curve_settings_dialog
    settings = dialog.widget
    settings.model.add_curve("bpm4i")
    editor = settings.editor
    for field in (settings.add_curve_field, editor.device_combo, editor.width_spin):
        field.setFocus()
        QTest.keyClick(field, Qt.Key.Key_Return)
        assert waveform.curve_settings_dialog is dialog
    dialog.reject()
    assert waveform.curve_settings_dialog is None


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_all_kinds_of_curves_can_be_painted(waveform, open_settings, qtbot, theme):
    """Painting runs outside of any slot, so nothing else would report an error in it."""
    apply_theme(theme)
    waveform.plot(arg1="bpm4i", dap="GaussianModel")
    waveform.plot(x=[1, 2], y=[1, 2], label="custom", symbol=None, pen_style="dashdot")
    settings = open_settings()
    settings.model.add_curve("bpm4i")
    for draft in settings.model.drafts:
        settings.model.select(draft)
        assert not settings.grab().isNull()
