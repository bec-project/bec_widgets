"""Checks a profile name while it is typed and says what confirming it would do."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from bec_widgets.widgets.containers.dock_area.profile_utils import (
    get_profile_info,
    is_same_profile,
    profile_origin,
    profile_origin_display,
    unique_profile_name,
)
from bec_widgets.widgets.containers.dock_area.settings.profile_ui import relative_time
from bec_widgets.widgets.progress.stage_bar import Tone

NameMode = Literal["save", "rename", "duplicate"]

INVALID_CHARACTERS = '/\\:*?"<>|'
MAX_NAME_LENGTH = 64

_CONFIRM_TEXT: dict[NameMode, str] = {"save": "Save", "rename": "Rename", "duplicate": "Duplicate"}


@dataclass(frozen=True)
class NameCheck:
    """What a dialog shows for a typed profile name."""

    #: Whether the name can be used
    ok: bool
    tone: Tone
    message: str
    #: Text of the button that confirms the name
    confirm_text: str
    #: A free name to use instead
    suggestion: str = ""
    #: Whether another profile is replaced
    replaces: bool = False


def check_profile_name(
    name: str,
    mode: NameMode,
    *,
    namespace: str | None = None,
    original: str | None = None,
    current: str | None = None,
) -> NameCheck:
    """
    Check a typed profile name.

    Args:
        name(str): The name as typed.
        mode(NameMode): Save the layout on screen, or rename or duplicate a profile.
        namespace(str | None): Namespace of the profiles.
        original(str | None): The profile to rename or duplicate.
        current(str | None): The profile that is loaded.

    Returns:
        NameCheck: Whether the name can be used and what happens then.
    """
    name = name.strip()
    confirm = _CONFIRM_TEXT[mode]

    def refuse(message: str, tone: Tone = Tone.BAD, suggestion: str = "") -> NameCheck:
        return NameCheck(False, tone, message, confirm, suggestion)

    if not name:
        return refuse("Enter a name for the profile.", Tone.NEUTRAL)
    invalid = [c for c in INVALID_CHARACTERS if c in name]
    if invalid:
        return refuse(f"A name cannot contain {' '.join(invalid)}")
    if name.startswith("."):
        return refuse("A name cannot start with a dot.")
    if len(name) > MAX_NAME_LENGTH:
        return refuse(f"Use at most {MAX_NAME_LENGTH} characters, these are {len(name)}.")
    if mode == "rename" and name == original:
        return refuse("This is its name now.", Tone.NEUTRAL)

    origin = profile_origin(name, namespace)
    if origin in ("module", "plugin"):
        provider = profile_origin_display(name, namespace) or "a plugin"
        return refuse(
            f"'{name}' is a read-only profile from {provider}. Pick another name.",
            suggestion=unique_profile_name(name, "custom", namespace),
        )
    if mode == "save" and name == current:
        message = f"Updates the saved layout of '{name}'."
        return NameCheck(True, Tone.NEUTRAL, message, confirm)
    if origin == "settings" and not (
        mode == "rename" and original and is_same_profile(original, name, namespace)
    ):
        changed = relative_time(get_profile_info(name, namespace).modified)
        return NameCheck(
            True,
            Tone.WARN,
            f"Replaces the profile '{name}', last changed {changed}. "
            "The replaced one goes to Recently deleted.",
            "Replace",
            replaces=True,
        )
    messages: dict[NameMode, str] = {
        "save": "Saves the layout on screen as a new profile.",
        "rename": f"Gives '{original}' this name.",
        "duplicate": f"Creates a copy of '{original}'.",
    }
    return NameCheck(True, Tone.NEUTRAL, messages[mode], confirm)
