from decimal import Decimal
from typing import Literal
from unittest.mock import patch

import pytest
from bec_lib.device import Device, Signal
from bec_lib.scan_args import ScanArgument
from pydantic import BaseModel, ConfigDict, Field
from qtpy.QtWidgets import QCheckBox, QComboBox, QDoubleSpinBox, QLabel, QLineEdit

from bec_widgets.tests.client_mocks import mocked_client
from bec_widgets.utils.colors import apply_theme, get_accent_colors
from bec_widgets.utils.forms_from_types.entry_list_editor import EntryListEditor
from bec_widgets.utils.forms_from_types.pydantic_widget_form import (
    EXTRA_FIELDS_KEY,
    OptionalValueWidget,
    PydanticWidgetForm,
    TrueFalseEntry,
)
from bec_widgets.utils.widget_io import WidgetIO
from bec_widgets.widgets.control.device_input.device_combobox.device_combobox import DeviceComboBox
from bec_widgets.widgets.control.device_input.signal_combobox.signal_combobox import SignalComboBox
from bec_widgets.widgets.utility.spinbox.decimal_spinbox import BECSpinBox

# pylint: disable=no-member
# pylint: disable=missing-function-docstring
# pylint: disable=redefined-outer-name
# pylint: disable=protected-access


class GeneratedBeamlineSchema(BaseModel):
    name: str = Field(title="State name", description="Unique state identifier.")
    title: str | None = Field(default=None, title="Display title", description="Visible title.")
    device: Device | str = Field(title="Device", description="BEC device.")
    signal: Signal | str | None = Field(
        default=None, title="Signal", description="Optional device signal."
    )
    limit: float | None = Field(
        default=None,
        title="Limit",
        description="Optional numeric limit.",
        json_schema_extra={"precision": 6},
    )
    tolerance: float = Field(
        default=0.1,
        title="Tolerance",
        description="Warning tolerance.",
        json_schema_extra={"precision": 6},
    )

    model_config = {"arbitrary_types_allowed": True}


class GeneratedPlainSchema(BaseModel):
    sample_name: str


class GeneratedDeviceOnlySchema(BaseModel):
    device: Device | str = Field(default="", title="Device")

    model_config = {"arbitrary_types_allowed": True}


class GeneratedSignalOnlySchema(BaseModel):
    signal: Signal | str | None = Field(default=None, title="Signal")

    model_config = {"arbitrary_types_allowed": True}


class GeneratedScanArgumentSchema(BaseModel):
    device: Device | str = Field(
        default="",
        json_schema_extra=ScanArgument(
            display_name="Device", description="Device source."
        ).model_dump(),
    )
    signal: Signal | str | None = Field(
        default=None,
        json_schema_extra=ScanArgument(
            display_name="Signal", description="Signal source."
        ).model_dump(),
    )
    low_limit: float | None = Field(
        default=None,
        json_schema_extra=ScanArgument(
            display_name="Low limit",
            description="Optional lower bound.",
            reference_units="device",
            precision=4,
            ge=-5,
            le=5,
        ).model_dump(),
    )
    exposure: float = Field(
        default=0.1,
        json_schema_extra=ScanArgument(
            display_name="Exposure", tooltip="Camera exposure.", units="s", precision=3, gt=0
        ).model_dump(),
    )

    model_config = {"arbitrary_types_allowed": True}


class GeneratedRequiredNumericAndOptionalBoolSchema(BaseModel):
    enabled: bool | None = None
    retry_count: int
    scale: float


def test_pydantic_widget_form_uses_field_metadata_and_type_widgets(qtbot, mocked_client):
    form = PydanticWidgetForm(GeneratedBeamlineSchema, client=mocked_client)
    qtbot.addWidget(form)

    assert isinstance(form.input_widget("name"), QLineEdit)
    assert isinstance(form.input_widget("device"), DeviceComboBox)
    assert isinstance(form.input_widget("signal"), SignalComboBox)
    assert isinstance(form.field_widget("limit"), OptionalValueWidget)
    assert isinstance(form.input_widget("limit"), BECSpinBox)
    assert form.input_widgets_by_type(DeviceComboBox) == [form.input_widget("device")]
    assert form.input_widgets_by_type(SignalComboBox) == [form.input_widget("signal")]

    label = form.layout().labelForField(form.field_widget("device"))
    assert isinstance(label, QLabel)
    assert label.text() == "Device"
    assert label.toolTip() == "BEC device."
    assert form.field_widget("limit").toolTip() == "Optional numeric limit."


def test_pydantic_widget_form_device_signal_variants(qtbot, mocked_client):
    device_signal_form = PydanticWidgetForm(GeneratedBeamlineSchema, client=mocked_client)
    device_only_form = PydanticWidgetForm(GeneratedDeviceOnlySchema, client=mocked_client)
    signal_only_form = PydanticWidgetForm(GeneratedSignalOnlySchema, client=mocked_client)
    qtbot.addWidget(device_signal_form)
    qtbot.addWidget(device_only_form)
    qtbot.addWidget(signal_only_form)

    assert isinstance(device_signal_form.input_widget("device"), DeviceComboBox)
    assert isinstance(device_signal_form.input_widget("signal"), SignalComboBox)
    assert device_signal_form.input_widget("signal").require_device is True

    assert isinstance(device_only_form.input_widget("device"), DeviceComboBox)
    assert device_only_form.input_widgets_by_type(SignalComboBox) == []

    assert isinstance(signal_only_form.input_widget("signal"), SignalComboBox)
    assert signal_only_form.input_widget("signal").require_device is False
    assert signal_only_form.input_widgets_by_type(DeviceComboBox) == []


def test_pydantic_widget_form_plain_field_has_generated_label_and_no_tooltip(qtbot):
    form = PydanticWidgetForm(GeneratedPlainSchema)
    qtbot.addWidget(form)

    label = form.layout().labelForField(form.field_widget("sample_name"))
    assert isinstance(label, QLabel)
    assert label.text() == "Sample name"
    assert label.toolTip() == ""
    assert form.field_widget("sample_name").toolTip() == ""


def test_pydantic_model_input_configs_reads_bl_states_annotated_scan_arguments():
    """Contract test: ScanArgument metadata attached via ``Annotated`` in bec_lib's beamline
    state configs must reach the generated-form configuration."""
    from bec_lib import bl_states

    from bec_widgets.utils.forms_from_types.pydantic_model_info_adapter import (
        pydantic_model_input_configs,
    )

    items = {
        item["name"]: item
        for item in pydantic_model_input_configs(bl_states.DeviceWithinLimitsState.CONFIG_CLASS)
    }

    assert items["name"]["display_name"] == "State name"
    assert items["name"]["tooltip"]
    assert items["device"]["display_name"] == "Device"
    assert items["low_limit"]["reference_units"] == "device"
    assert items["high_limit"]["reference_units"] == "device"
    assert items["tolerance"]["reference_units"] == "device"


def test_pydantic_widget_form_uses_scan_argument_metadata(qtbot, mocked_client):
    form = PydanticWidgetForm(GeneratedScanArgumentSchema, client=mocked_client)
    qtbot.addWidget(form)

    low_limit = form.field_widget("low_limit")
    low_limit_input = form.input_widget("low_limit")
    exposure = form.input_widget("exposure")

    low_limit_label = form.layout().labelForField(low_limit)
    assert isinstance(low_limit_label, QLabel)
    assert low_limit_label.text() == "Low limit"
    assert low_limit.toolTip() == "Optional lower bound.\nUnits from: device"
    assert low_limit_input.toolTip() == "Optional lower bound.\nUnits from: device"
    assert low_limit_input.decimals() == 4
    assert low_limit_input.minimum() == pytest.approx(-5)
    assert low_limit_input.maximum() == pytest.approx(5)

    assert form.field_widget("exposure").toolTip() == "Camera exposure.\nUnits: s"
    assert exposure.toolTip() == "Camera exposure.\nUnits: s"
    assert exposure.suffix() == " s"
    assert exposure.decimals() == 3
    assert exposure.minimum() == pytest.approx(0.001)

    with patch.object(mocked_client.device_manager.devices.samx, "egu", return_value="mm"):
        WidgetIO.set_value(form.input_widget("device"), "samx")

    assert low_limit.toolTip() == "Optional lower bound.\nUnits: mm"
    assert low_limit_input.toolTip() == "Optional lower bound.\nUnits: mm"
    assert low_limit_input.suffix() == " mm"


def test_pydantic_widget_form_cleans_up_on_close(qtbot):
    form = PydanticWidgetForm(GeneratedPlainSchema)
    qtbot.addWidget(form)

    form.close()

    assert form.widgets == {}
    assert form.layout().count() == 0


def test_pydantic_widget_form_round_trips_optional_numeric_and_dirty_state(qtbot, mocked_client):
    form = PydanticWidgetForm(
        GeneratedBeamlineSchema,
        client=mocked_client,
        data={"name": "state_1", "title": "State", "device": "samx", "signal": "samx"},
    )
    qtbot.addWidget(form)

    assert form.get_data()["limit"] is None

    limit = form.field_widget("limit")
    limit.checkbox.setChecked(True)
    form.input_widget("limit").setValue(5.0)

    assert form.get_data()["limit"] == 5.0
    assert form.model_instance().limit == 5.0
    assert "limit" in form.dirty_fields()

    form.reset_to_baseline()

    assert form.get_data()["limit"] is None
    assert form.dirty_fields() == set()


def test_pydantic_widget_form_initializes_required_numeric_fields(qtbot):
    form = PydanticWidgetForm(GeneratedRequiredNumericAndOptionalBoolSchema)
    qtbot.addWidget(form)

    assert form.raw_data()["retry_count"] == 0
    assert form.raw_data()["scale"] == 0.0
    assert form.model_instance().retry_count == 0
    assert form.model_instance().scale == 0.0


def test_pydantic_widget_form_preserves_optional_bool_none(qtbot):
    form = PydanticWidgetForm(GeneratedRequiredNumericAndOptionalBoolSchema)
    qtbot.addWidget(form)

    enabled = form.field_widget("enabled")

    assert isinstance(enabled, OptionalValueWidget)
    assert isinstance(form.input_widget("enabled"), QCheckBox)
    assert form.raw_data()["enabled"] is None
    assert form.model_instance().enabled is None

    enabled.checkbox.setChecked(True)
    form.input_widget("enabled").setChecked(True)

    assert form.raw_data()["enabled"] is True
    assert form.model_instance().enabled is True


class GeneratedExtraSchema(BaseModel):
    model_config = ConfigDict(extra="allow")

    sample: str = Field(title="Sample", description="Sample identifier", max_length=8)
    dose: Decimal = Field(Decimal("0.50"), decimal_places=2, ge=0)
    tags: list[int] = Field(default_factory=list)
    settings: dict[str, int] = Field(default_factory=dict)
    mode: Literal["fast", "slow"] | None = None


def test_pydantic_widget_form_extra_fields_round_trip(qtbot):
    form = PydanticWidgetForm(GeneratedExtraSchema, allow_extra_fields=True)
    qtbot.addWidget(form)
    form.set_data({"sample": "s1", "operator": "jan"})

    assert form.extra_data() == {"operator": "jan"}
    assert form.raw_data()["operator"] == "jan"
    assert form.get_data()["operator"] == "jan"


def test_pydantic_widget_form_extra_fields_survive_model_change(qtbot):
    class Other(BaseModel):
        model_config = ConfigDict(extra="allow")
        sample: str = ""

    form = PydanticWidgetForm(GeneratedExtraSchema, allow_extra_fields=True)
    qtbot.addWidget(form)
    form.set_data({"sample": "s1", "operator": "jan"})
    form.set_model(Other)

    assert form.layout().indexOf(form.extra_fields_section) >= 0
    assert form.raw_data() == {"sample": "s1", "operator": "jan"}


def test_pydantic_widget_form_reports_invalid_extra_keys(qtbot):
    form = PydanticWidgetForm(GeneratedExtraSchema, allow_extra_fields=True)
    qtbot.addWidget(form)
    form.set_partial_data({"sample": "s1"})
    form.set_extra_data({"sample": "clash"})

    assert form.validation_errors() == {
        EXTRA_FIELDS_KEY: "'sample' is already a field of this form."
    }
    assert not form.validate()
    with pytest.raises(ValueError, match="already a field"):
        form.get_data()
    row = form.extra_fields_section.editor.rows()[0]
    assert row.key_edit.property("state") == "error"


def test_pydantic_widget_form_without_extra_fields_has_no_section(qtbot):
    form = PydanticWidgetForm(GeneratedExtraSchema)
    qtbot.addWidget(form)
    assert form.extra_fields_section is None
    assert form.extra_data() == {}


def test_pydantic_widget_form_decimal_list_dict_and_optional_literal(qtbot):
    form = PydanticWidgetForm(GeneratedExtraSchema)
    qtbot.addWidget(form)

    dose = form.input_widget("dose")
    assert isinstance(dose, QDoubleSpinBox)
    assert dose.decimals() == 2
    assert form.raw_data()["dose"] == Decimal("0.50")
    assert isinstance(form.input_widget("tags"), EntryListEditor)
    assert not form.input_widget("tags").key_value
    assert form.input_widget("settings").key_value
    mode = form.input_widget("mode")
    assert isinstance(mode, QComboBox)
    assert [mode.itemText(i) for i in range(mode.count())] == ["", "fast", "slow"]

    form.set_partial_data(
        {"sample": "s1", "tags": [1, 2], "settings": {"gain": 3}, "dose": Decimal("1.25")}
    )
    data = form.get_data()
    assert data["tags"] == [1, 2]
    assert data["settings"] == {"gain": 3}
    assert data["dose"] == Decimal("1.25")
    assert data["mode"] is None

    mode.setCurrentText("slow")
    assert form.get_data()["mode"] == "slow"


class RequiredNumbersSchema(BaseModel):
    count: int = Field(gt=0)
    energy: float
    dose: Decimal = Field(gt=0, decimal_places=1)
    mounted: bool
    repeats: int = 3
    enabled: bool = True


def test_pydantic_widget_form_required_start_empty(qtbot):
    plain = PydanticWidgetForm(RequiredNumbersSchema)
    strict = PydanticWidgetForm(RequiredNumbersSchema, required_start_empty=True)
    qtbot.addWidget(plain)
    qtbot.addWidget(strict)

    # default behaviour is unchanged: numbers start at their minimum, yes/no is a checkbox
    assert plain.input_widget("count").value() == 1
    assert isinstance(plain.input_widget("mounted"), QCheckBox)
    assert plain.validate()

    # required fields start empty and are reported as missing, defaults stay filled in
    for name in ("count", "energy", "dose"):
        assert strict.input_widget(name).text() == "", name
    assert isinstance(strict.input_widget("mounted"), TrueFalseEntry)
    assert strict.input_widget("repeats").value() == 3
    assert isinstance(strict.input_widget("enabled"), QCheckBox)
    assert strict.validation_errors() == {
        name: "Required - please fill in" for name in ("count", "energy", "dose", "mounted")
    }

    strict.set_partial_data({"count": 2, "energy": 7.5, "dose": Decimal("0.5"), "mounted": False})
    assert strict.validate()
    assert strict.get_data()["mounted"] is False
    assert strict.get_data()["count"] == 2

    # clearing a value makes it missing again
    strict.set_partial_data({"count": None, "mounted": None})
    assert set(strict.validation_errors()) == {"count", "mounted"}


def test_pydantic_widget_form_error_colours_follow_theme(qtbot):
    form = PydanticWidgetForm(
        RequiredNumbersSchema, required_start_empty=True, show_field_errors=True
    )
    qtbot.addWidget(form)
    assert not form.validate()
    label = form.layout().labelForField(form.field_widget("count"))
    error_line = form.field_error_label("count")
    assert get_accent_colors().emergency.name() in error_line.styleSheet()

    apply_theme("dark")
    dark_error = get_accent_colors().emergency.name()
    assert dark_error in label.styleSheet()
    assert dark_error in error_line.styleSheet()
    # revalidating with the same messages keeps the new colour
    assert not form.validate()
    assert dark_error in error_line.styleSheet()
    # a field that is valid again loses its error colour
    form.set_partial_data({"count": 2})
    form.validate()
    assert label.styleSheet() == ""


def test_pydantic_widget_form_empty_number_edits_emit_changed(qtbot):
    form = PydanticWidgetForm(RequiredNumbersSchema, required_start_empty=True)
    qtbot.addWidget(form)
    count = form.input_widget("count")
    assert count.text() == ""

    # typing the value the empty input already holds still changes the form
    with qtbot.waitSignal(form.changed):
        qtbot.keyClicks(count, str(count.value()))
    assert form.raw_data()["count"] == count.value()
    assert "count" not in form.validation_errors()

    # the arrows change the form too
    with qtbot.waitSignal(form.changed):
        count.stepUp()
    assert form.raw_data()["count"] == count.value()

    # emptying a valid input makes it missing again
    with qtbot.waitSignal(form.changed):
        count.clear()
    assert form.validation_errors()["count"] == "Required - please fill in"


class RequiredNumbersWithUnitsSchema(BaseModel):
    count: int = Field(json_schema_extra={"units": "s"})
    energy: float = Field(json_schema_extra={"units": "eV"})


def test_pydantic_widget_form_empty_numbers_with_units_are_missing(qtbot):
    form = PydanticWidgetForm(RequiredNumbersWithUnitsSchema, required_start_empty=True)
    qtbot.addWidget(form)
    assert form.input_widget("count").text().strip() == "s"
    assert not form.validate()
    assert set(form.validation_errors()) == {"count", "energy"}


def test_true_false_entry(qtbot):
    entry = TrueFalseEntry()
    qtbot.addWidget(entry)
    assert entry.value() is None
    with qtbot.waitSignal(entry.changed):
        entry.set_value(True)
    assert entry.value() is True
    entry.set_value(False)
    assert entry.value() is False
    entry.set_value(None)
    assert entry.value() is None


def test_pydantic_widget_form_text_constraints_and_placeholder(qtbot):
    form = PydanticWidgetForm(GeneratedExtraSchema)
    qtbot.addWidget(form)
    sample = form.input_widget("sample")
    assert sample.maxLength() == 8
    assert sample.placeholderText() == "Sample identifier"


def test_pydantic_widget_form_required_markers_and_empty_text(qtbot):
    plain = PydanticWidgetForm(GeneratedExtraSchema)
    strict = PydanticWidgetForm(GeneratedExtraSchema, mark_required=True, required_start_empty=True)
    qtbot.addWidget(plain)
    qtbot.addWidget(strict)

    # default behaviour is unchanged: an empty required text is an empty string
    assert plain.layout().labelForField(plain.field_widget("sample")).text() == "Sample"
    assert plain.validate()

    assert strict.layout().labelForField(strict.field_widget("sample")).text() == "Sample *"
    assert strict.validation_errors() == {"sample": "Required - please fill in"}
    assert not strict.validate()
    assert strict.input_widget("sample").property("state") == "error"

    strict.input_widget("sample").setText("s1")
    assert strict.validate()
    assert strict.input_widget("sample").property("state") == ""


class SmallNumbersSchema(BaseModel):
    dose: Decimal = Decimal("0.001")
    energy: float = 0.0005
    rounded: Decimal = Field(Decimal("0.50"), decimal_places=2)


def test_pydantic_widget_form_keeps_small_numbers(qtbot):
    form = PydanticWidgetForm(SmallNumbersSchema)
    qtbot.addWidget(form)
    assert form.get_data() == {
        "dose": Decimal("0.001"),
        "energy": 0.0005,
        "rounded": Decimal("0.50"),
    }
    assert form.input_widget("dose").text() == "0.001"
    assert form.input_widget("energy").text() == "0.0005"
    # an explicit precision still sets the shown decimals
    assert form.input_widget("rounded").text() == "0.50"


class SettingsSchema(BaseModel):
    settings: dict[str, str] = Field(default_factory=dict)


def test_pydantic_widget_form_rejects_repeated_dict_keys(qtbot):
    form = PydanticWidgetForm(SettingsSchema)
    qtbot.addWidget(form)
    editor = form.input_widget("settings")
    editor.add_entry("gain", "first")
    editor.add_entry("gain", "second")

    assert not form.validate()
    assert form.validation_errors() == {"settings": "Key 'gain' is used more than once."}
    assert editor.rows()[1].key_edit.property("state") == "error"
    with pytest.raises(ValueError):
        form.get_data()

    editor.remove_entry(1)
    assert form.validate()
    assert form.get_data() == {"settings": {"gain": "first"}}
    assert editor.rows()[0].key_edit.property("state") == ""
