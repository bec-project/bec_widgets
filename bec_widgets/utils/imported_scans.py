"""
Scans opened from files that BEC wrote, but that are not in the scan history of the session.

Such a scan is served like a scan of the history, from its file, under the id
``imported:<path>``: the Data API reads it through :class:`ImportedFileDataPath`, and a
Waveform finds it with :func:`imported_scan_item` where it would look in the history.
It is served while the viewer lists it or a plot that read it is open. Nothing is written to
the history and nothing is kept across restarts.
"""

from __future__ import annotations

import copy
import weakref
from dataclasses import dataclass, field
from typing import Any

import shiboken6
from bec_lib.data_api.paths.file import FileDataPath
from bec_lib.data_api.scenarios import Scenario
from bec_lib.logger import bec_logger
from bec_lib.scan_data_container import ScanDataContainer

logger = bec_logger.logger

#: Start of the id of an imported scan; the path of its file follows.
IMPORTED_PREFIX = "imported:"
#: The data source of the imported scans in the Data API.
IMPORTED_SOURCE = "imported_file"


def imported_id(file_path: str) -> str:
    """
    The id an imported scan is known by.

    Args:
        file_path (str): Path of its file.

    Returns:
        str: ``imported:<path>``.
    """
    return f"{IMPORTED_PREFIX}{file_path}"


def is_imported(scan_id: str | None) -> bool:
    """Whether a scan id names an imported scan."""
    return isinstance(scan_id, str) and scan_id.startswith(IMPORTED_PREFIX)


@dataclass
class ImportedScan:
    """
    The catalog entry of an imported scan, with the attributes of a scan history message
    that the Data API and the plots read.
    """

    scan_id: str
    file_path: str
    #: The scan id the file itself names.
    file_scan_id: str = ""
    scan_number: int | None = None
    dataset_number: int | None = None
    scan_name: str = ""
    exit_status: str = ""
    start_time: float = 0.0
    end_time: float = 0.0
    num_points: int | None = None
    num_monitored_readouts: int | None = None
    stored_data_info: dict = field(default_factory=dict)
    request_inputs: dict = field(default_factory=dict)
    #: The file's metadata group as BEC's reader returns it, read when the file was opened,
    #: off the GUI thread. Empty: it is read from the file when it is asked for.
    metadata: dict = field(default_factory=dict)


class ImportedScanItem(ScanDataContainer):
    """The stored data of an imported scan, read from its file, under the imported id."""

    def __init__(self, scan: ImportedScan):
        super().__init__(file_path=scan.file_path)
        self._msg = scan

    def _load_metadata(self) -> None:
        if self._loaded_metadata:
            return
        if self._msg.metadata:
            # Known already: the plots ask for it on the GUI thread, which must not wait for
            # the file. A copy, as BEC's reader gives one, since the scan id is changed below.
            self.metadata.update(copy.deepcopy(self._msg.metadata))
            self._loaded_metadata = True
        else:
            super()._load_metadata()
        bec = self.metadata.get("bec")
        if isinstance(bec, dict):
            # Known by the imported id, as the plots ask for it, not by the file's own.
            bec["scan_id"] = self._msg.scan_id


class ImportedFileDataPath(FileDataPath):
    """
    Serves the imported scans from their files, as the file path serves the history.

    A scan is served while anybody holds it: the viewer that lists it and every plot that read
    it. Holders are kept weakly, and a widget that is closed or deleted holds nothing.
    """

    data_source = IMPORTED_SOURCE
    priority = 40

    def __init__(self, client, lock=None):
        super().__init__(client, lock)
        self._scans: dict[str, ImportedScan] = {}
        self._holders: dict[str, weakref.WeakSet] = {}

    def add(self, scan: ImportedScan, holder: object) -> None:
        """Serve an imported scan, held by ``holder``."""
        with self._lock:
            self._scans[scan.scan_id] = scan
            self._holders.setdefault(scan.scan_id, weakref.WeakSet()).add(holder)

    def hold(self, scan_id: str, holder: object) -> ImportedScan | None:
        """Let ``holder`` keep a served scan too; the scan, or None when it is not served."""
        with self._lock:
            scan = self._served(scan_id)
            if scan is not None:
                self._holders[scan_id].add(holder)
            return scan

    # Not ``release``: the Data API calls that of the base to let go of its requests.
    def let_go(self, scan_id: str, holder: object) -> None:
        """Let ``holder`` go of a scan; once nobody holds it, it is served no more."""
        with self._lock:
            holders = self._holders.get(scan_id)
            if holders is not None:
                holders.discard(holder)
            self._served(scan_id)

    def scan(self, scan_id: str) -> ImportedScan | None:
        """The imported scan of an id, or None."""
        with self._lock:
            return self._served(scan_id)

    def catalog_entry(self, scan_id: str) -> ImportedScan | None:
        return self.scan(scan_id)

    def describe_scan(self, scan_id: str) -> Scenario | None:
        return Scenario.CLOSED_SCAN if self.scan(scan_id) is not None else None

    def _load_container(self, request, msg):  # pylint: disable=unused-argument
        return ImportedScanItem(msg)

    def _served(self, scan_id: str) -> ImportedScan | None:
        """The scan while one of its holders lives; dropped once none does. Lock held."""
        holders = self._holders.get(scan_id)
        if holders is not None and any(_alive(holder) for holder in holders):
            return self._scans.get(scan_id)
        self._holders.pop(scan_id, None)
        self._scans.pop(scan_id, None)
        return None


def _alive(holder: object) -> bool:
    """Whether a holder still counts: a widget that is closed or deleted does not."""
    return not getattr(holder, "_destroyed", False) and shiboken6.isValid(holder)


def _data_api(client) -> Any:
    try:
        return getattr(client, "data_api", None)
    except Exception:  # pylint: disable=broad-except
        return None


def _path(client, create: bool = False) -> ImportedFileDataPath | None:
    """The imported scans' data path of a client's Data API, registered when asked."""
    api = _data_api(client)
    paths = getattr(api, "paths", None)
    if not isinstance(paths, list):
        return None
    path = next((p for p in paths if isinstance(p, ImportedFileDataPath)), None)
    if path is None and create:
        path = ImportedFileDataPath(client)
        try:
            api.register_path(path)
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning(f"Imported scans cannot be read through the Data API: {exc}")
            return None
    return path


def register_imported(client, scan: ImportedScan, holder: object) -> None:
    """
    Make an imported scan readable for the Data API and the plots of a client, for as long
    as ``holder`` or another holder keeps it (see :func:`imported_scan_item`).

    Args:
        client: The BEC client.
        scan (ImportedScan): The scan.
        holder (object): Who keeps it, e.g. the viewer that lists it.
    """
    path = _path(client, create=True)
    if path is not None:
        path.add(scan, holder)


def release_imported(client, scan_id: str, holder: object) -> None:
    """
    Let go of an imported scan. It is read no more once nobody holds it.

    Args:
        client: The BEC client.
        scan_id (str): Its imported id.
        holder (object): Who kept it.
    """
    path = _path(client)
    if path is not None:
        path.let_go(scan_id, holder)


def imported_scan_item(
    client, scan_id: str | None, holder: object | None = None
) -> ImportedScanItem | None:
    """
    The stored data of an imported scan, as the history gives that of a scan of its own.

    Args:
        client: The BEC client.
        scan_id (str | None): The scan id.
        holder (object | None): The plot that reads it. It keeps the scan readable until it
            is closed, however it got the scan: from the viewer, the console or a profile.

    Returns:
        ImportedScanItem | None: The scan's data, or None for a scan that is not imported or
        not served.
    """
    if not is_imported(scan_id):
        return None
    path = _path(client)
    if path is None:
        return None
    scan = path.scan(scan_id) if holder is None else path.hold(scan_id, holder)
    return ImportedScanItem(scan) if scan is not None else None
