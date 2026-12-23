import json
import traceback

import pytest

from bec_widgets.utils.error_popups import SafeSlot
from bec_widgets.utils.traceback_parser import ParsedCall, parse_traceback


def text_of(function) -> str:
    try:
        function()
    except Exception:
        return traceback.format_exc()
    raise AssertionError("no error raised")


def raise_multi_line():
    raise ValueError(
        f"Target {12.5} is outside the limits "
        f"[{-10}, {10}] of samx."
    )  # fmt: skip


def raise_from_library():
    json.loads("{")


def raise_chained():
    try:
        {}["bpm4i"]
    except KeyError as exc:
        raise RuntimeError("No curve bpm4i") from exc


def raise_while_handling():
    try:
        {}["bpm4i"]
    except KeyError:
        raise RuntimeError("No curve bpm4i")


def recurse():
    recurse()


def test_message_of_a_raise_over_several_lines():
    (error,) = parse_traceback(text_of(raise_multi_line))
    assert error.name == "ValueError"
    assert error.headline == "Target 12.5 is outside the limits [-10, 10] of samx."
    assert [call.function for call in error.calls] == ["text_of", "raise_multi_line"]


def test_origin_skips_library_calls():
    (error,) = parse_traceback(text_of(raise_from_library))
    assert error.type == "json.decoder.JSONDecodeError"
    assert error.name == "JSONDecodeError"
    assert error.calls[-1].is_library
    assert error.origin.function == "raise_from_library"
    assert error.origin.code == 'json.loads("{")'


@pytest.mark.parametrize(
    "function, relation", [(raise_chained, "Caused by"), (raise_while_handling, "While handling")]
)
def test_chained_errors(function, relation):
    error, cause = parse_traceback(text_of(function))
    assert error.headline == "No curve bpm4i"
    assert cause.relation == relation
    assert cause.headline == "KeyError: 'bpm4i'"


def test_recursion():
    (error,) = parse_traceback(text_of(recurse))
    assert error.name == "RecursionError"
    assert error.origin.function == "recurse"


def test_syntax_error():
    (error,) = parse_traceback(text_of(lambda: compile("a b", "script.py", "exec")))
    assert error.name == "SyntaxError"
    assert (error.calls[-1].file, error.calls[-1].code) == ("script.py", "a b")


def test_traceback_of_another_process_as_message():
    remote = text_of(raise_multi_line).strip()

    def fail():
        raise RuntimeError(remote)

    (error,) = parse_traceback(text_of(fail))
    assert error.name == "RuntimeError"
    assert error.message == remote
    assert error.headline == "ValueError: Target 12.5 is outside the limits [-10, 10] of samx."


def test_error_without_message():
    def fail():
        raise ValueError

    (error,) = parse_traceback(text_of(fail))
    assert error.message == ""
    assert error.headline == "ValueError"


def test_text_without_traceback():
    assert parse_traceback("Only a sentence") == []
    assert parse_traceback("") == []


@pytest.mark.parametrize(
    "file, is_library",
    [
        ("/env/lib/python3.13/site-packages/numpy/core.py", True),
        ("/env/lib/python3.13/site-packages/bec_lib/client.py", False),
        ("/env/lib/python3.13/site-packages/ophyd_devices/sim/sim.py", False),
        ("/env/lib/python3.13/site-packages/csaxs_bec/devices/mcs.py", False),
        ("/home/user/scripts/align.py", False),
        ("<frozen importlib._bootstrap>", True),
        (json.__file__, True),
    ],
)
def test_library_calls(file, is_library):
    assert ParsedCall(file, 1, "function").is_library is is_library


def test_source_around_a_call():
    call = parse_traceback(text_of(raise_from_library))[0].origin
    lines = dict(call.source(around=1))
    assert lines[call.line] == '    json.loads("{")'
    assert lines[call.line - 1] == "def raise_from_library():"


def test_source_of_a_missing_file():
    assert ParsedCall("/missing/file.py", 7, "f", "x = 1").source() == [(7, "x = 1")]
    assert ParsedCall("/missing/file.py", 7, "f").source() == []


def test_safe_slot_is_left_out_unless_it_fails_itself():
    @SafeSlot(raise_error=True)
    def slot(value):
        raise ValueError("Some error")

    (error,) = parse_traceback(text_of(lambda: slot(1)))
    assert [call.function for call in error.calls] == ["text_of", "<lambda>", "slot"]

    wrapper = 'File "/env/bec_widgets/utils/error_popups.py", line 297, in wrapper'
    text = (
        f"Traceback (most recent call last):\n  {wrapper}\n    return method()\nTypeError: No value"
    )
    (error,) = parse_traceback(text)
    assert error.origin.function == "wrapper"
