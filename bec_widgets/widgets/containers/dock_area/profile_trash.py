"""
Recently deleted profiles of BECDockArea.

Deleting or replacing a profile moves its files to ``profiles/_trash/<namespace>``, one folder per
profile, from where it can be put back. Entries older than `KEEP_DAYS` are removed for good.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import slugify
from bec_lib import bec_logger
from pydantic import BaseModel, ValidationError
from qtpy.QtCore import QDateTime, Qt

from bec_widgets.widgets.containers.dock_area.profile_utils import (
    existing_profile_files,
    is_profile_read_only,
    now_iso_utc,
    profile_origin,
    replace_last_profile,
    settings_profiles_root,
    unique_profile_name,
)

logger = bec_logger.logger

TRASH_DIR_NAME = "_trash"
KEEP_DAYS = 30

_ENTRY_FILE = "trash.json"


class TrashedProfile(BaseModel):
    """A deleted profile that can be put back with `restore_trashed_profile`."""

    token: str
    name: str
    deleted_at: str
    #: Name of the file in the trash folder and its original path below the profiles root
    files: dict[str, str]


def _trash_dir(namespace: str | None) -> Path:
    ns = slugify.slugify(namespace, separator="_") if namespace else "_global"
    return Path(settings_profiles_root()) / TRASH_DIR_NAME / ns


def trash_profile(name: str, namespace: str | None = None) -> TrashedProfile | None:
    """
    Move the files of a profile to the trash.

    Args:
        name (str): Profile name without extension.
        namespace (str | None, optional): Namespace label. Defaults to ``None``.

    Returns:
        TrashedProfile | None: The trash entry, or ``None`` for a read-only or unknown profile.
    """
    if is_profile_read_only(name, namespace):
        return None
    sources = existing_profile_files(name, namespace)
    if not sources:
        return None
    purge_trash(namespace)

    deleted_at = now_iso_utc()
    stamp = "".join(c for c in deleted_at if c.isdigit())
    base = f"{stamp}_{slugify.slugify(name, separator='_') or 'profile'}"
    trash_dir = _trash_dir(namespace)
    token, counter = base, 2
    while (trash_dir / token).exists():
        token, counter = f"{base}_{counter}", counter + 1
    folder = trash_dir / token
    folder.mkdir(parents=True)

    root = Path(settings_profiles_root())
    files = {f"{index}.ini": str(path.relative_to(root)) for index, path in enumerate(sources)}
    entry = TrashedProfile(token=token, name=name, deleted_at=deleted_at, files=files)
    # Written first, so that an interrupted move can still be put back
    (folder / _ENTRY_FILE).write_text(entry.model_dump_json(indent=2), encoding="utf-8")
    for trashed, original in files.items():
        shutil.move(root / original, folder / trashed)
    replace_last_profile(name, None, namespace)
    return entry


def list_trashed_profiles(namespace: str | None = None) -> list[TrashedProfile]:
    """
    List the profiles in the trash, the last deleted one first.

    Args:
        namespace (str | None, optional): Namespace label. Defaults to ``None``.

    Returns:
        list[TrashedProfile]: The trash entries.
    """
    entries = []
    for path in _trash_dir(namespace).glob(f"*/{_ENTRY_FILE}"):
        try:
            entries.append(TrashedProfile.model_validate_json(path.read_text(encoding="utf-8")))
        except (OSError, ValidationError) as exc:
            logger.warning(f"Skipping unreadable deleted profile {path}: {exc}")
    return sorted(entries, key=lambda entry: (entry.deleted_at, entry.token), reverse=True)


def restore_trashed_profile(token: str, namespace: str | None = None) -> str:
    """
    Put a profile from the trash back where it was.

    If there is a profile of that name again, the restored one gets a free name.

    Args:
        token (str): The ``token`` of the `TrashedProfile`.
        namespace (str | None, optional): Namespace label. Defaults to ``None``.

    Returns:
        str: The name of the restored profile.

    Raises:
        FileNotFoundError: If the trash holds no such entry.
    """
    entry = next((e for e in list_trashed_profiles(namespace) if e.token == token), None)
    if entry is None:
        raise FileNotFoundError("This profile is not in Recently deleted any more.")
    name = entry.name
    if profile_origin(name, namespace) != "unknown":
        name = unique_profile_name(name, "restored", namespace)
    folder = _trash_dir(namespace) / token
    root = Path(settings_profiles_root())
    for trashed, original in entry.files.items():
        if not (folder / trashed).exists():
            continue
        target = (root / original).with_name(f"{name}.ini")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(folder / trashed, target)
    shutil.rmtree(folder)
    return name


def purge_trash(namespace: str | None = None) -> None:
    """
    Remove the profiles that were deleted more than `KEEP_DAYS` days ago.

    Args:
        namespace (str | None, optional): Namespace label. Defaults to ``None``.
    """
    oldest = QDateTime.currentDateTimeUtc().addDays(-KEEP_DAYS)
    for entry in list_trashed_profiles(namespace):
        deleted_at = QDateTime.fromString(entry.deleted_at, Qt.DateFormat.ISODate)
        if deleted_at.isValid() and deleted_at < oldest:
            shutil.rmtree(_trash_dir(namespace) / entry.token, ignore_errors=True)
