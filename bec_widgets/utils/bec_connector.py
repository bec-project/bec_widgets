# pylint: disable = no-name-in-module,missing-module-docstring
from __future__ import annotations

import os
import time
import traceback
import uuid
import weakref
from datetime import datetime
from typing import TYPE_CHECKING, Optional

import shiboken6 as shb
from bec_lib.logger import bec_logger
from bec_lib.utils.import_utils import lazy_import_from
from pydantic import BaseModel, Field, field_validator
from qtpy.QtCore import Property, QObject, QRunnable, QThreadPool, Signal
from qtpy.QtWidgets import QApplication

from bec_widgets.utils.error_popups import ErrorPopupUtility, SafeSlot
from bec_widgets.utils.name_utils import sanitize_namespace
from bec_widgets.utils.rpc_register import RPCRegister
from bec_widgets.utils.widget_io import WidgetHierarchy
from bec_widgets.utils.yaml_dialog import load_yaml, load_yaml_gui, save_yaml, save_yaml_gui

if TYPE_CHECKING:  # pragma: no cover
    from bec_widgets.utils.bec_dispatcher import BECDispatcher
else:
    BECDispatcher = lazy_import_from("bec_widgets.utils.bec_dispatcher", ("BECDispatcher",))

logger = bec_logger.logger


class ConnectionConfig(BaseModel):
    """Configuration for BECConnector mixin class"""

    widget_class: str = Field(default="NonSpecifiedWidget", description="The class of the widget.")
    gui_id: Optional[str] = Field(
        default=None, validate_default=True, description="The GUI ID of the widget."
    )
    model_config: dict = {"validate_assignment": True}

    @field_validator("gui_id")
    @classmethod
    def generate_gui_id(cls, v, values):
        """Generate a GUI ID if none is provided."""
        if v is None:
            widget_class = values.data["widget_class"]
            v = f"{widget_class}_{datetime.now().strftime('%Y_%m_%d_%H_%M_%S_%f')}"
        return v


class WorkerSignals(QObject):
    progress = Signal(dict)
    completed = Signal()
    failed = Signal(str)


class Worker(QRunnable):
    """
    Worker class to run a function in a separate thread.

    On success, ``signals.completed`` is emitted. If the function raises,
    the exception is logged and ``signals.failed`` is emitted with the
    formatted traceback instead; it never propagates into the thread pool.
    """

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.signals = WorkerSignals()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        """
        Run the specified function in the thread.
        """
        try:
            self.func(*self.args, **self.kwargs)
        except Exception:
            error_msg = traceback.format_exc()
            logger.error(
                f"Worker task {getattr(self.func, '__qualname__', self.func)} failed:\n{error_msg}"
            )
            self._emit_outcome(self.signals.failed, error_msg)
        else:
            self._emit_outcome(self.signals.completed)

    @staticmethod
    def _emit_outcome(signal, *args):
        """Emit the outcome signal, tolerating a signal source deleted mid-task.

        During application shutdown the Qt side of ``WorkerSignals`` can be destroyed
        while the task is still running; the late emit must not escape ``run`` as an
        unhandled exception in the thread pool.
        """
        try:
            signal.emit(*args)
        except RuntimeError:
            logger.debug("Worker outcome signal emitted after its source was deleted")


class BECConnector:
    """Connection mixin class to handle BEC client and device manager"""

    USER_ACCESS = ["_config_dict", "_get_all_rpc", "_rpc_id"]
    EXIT_HANDLERS = {}
    # widgets that use the BEC shortcuts (self.dev, self.scans, ...), refreshed on reconnect
    _SHORTCUT_USERS: weakref.WeakSet = weakref.WeakSet()
    widget_removed = Signal()
    name_established = Signal(str)

    def __init__(
        self,
        client=None,
        config: ConnectionConfig | None = None,
        gui_id: str | None = None,
        object_name: str | None = None,
        root_widget: bool = False,
        rpc_exposed: bool = True,
        rpc_passthrough_children: bool = True,
        **kwargs,
    ):
        """
        BECConnector mixin class to handle BEC client and device manager.

        Args:
            client(BECClient, optional): The BEC client.
            config(ConnectionConfig, optional): The connection configuration with specific gui id.
            gui_id(str, optional): The GUI ID.
            object_name(str, optional): The object name.
            root_widget(bool, optional): If set to True, the parent_id will be always set to None, thus enforcing that the widget is accessible as a root widget of the BECGuiClient object.
            rpc_exposed(bool, optional): If set to False, this instance is excluded from RPC registry broadcast and CLI namespace discovery.
            rpc_passthrough_children(bool, optional): Only relevant when ``rpc_exposed=False``.
                If True, RPC-visible children rebind to the next visible ancestor.
                If False (default), children stay hidden behind this widget.
            **kwargs:
        """
        # Extract object_name from kwargs to not pass it to Qt class
        object_name = object_name or kwargs.pop("objectName", None)
        if object_name is not None:
            object_name = sanitize_namespace(object_name)
        # Ensure the parent is always the first argument for QObject
        parent = kwargs.pop("parent", None)
        # This initializes the QObject or any qt related class BECConnector has to be used from this line down with QObject, otherwise hierarchy logic will not work
        super().__init__(parent=parent, **kwargs)

        assert isinstance(self, QObject), (
            "BECConnector must be used with a QObject or any qt related class."
        )

        # flag to check if the object was destroyed and its cleanup was called
        self._destroyed = False

        # BEC related connections
        self.bec_dispatcher = BECDispatcher(client=client)
        self.client = self.bec_dispatcher.client if client is None else client
        self.rpc_register = RPCRegister()

        if not self.client in BECConnector.EXIT_HANDLERS:
            # register function to clean connections at exit;
            # the function depends on BECClient, and BECDispatcher
            @SafeSlot()
            def terminate(client=self.client, dispatcher=self.bec_dispatcher):
                app = QApplication.instance()
                gui_server = getattr(app, "gui_server", None)
                if gui_server and hasattr(gui_server, "shutdown"):
                    gui_server.shutdown()
                logger.info("Disconnecting", repr(dispatcher))
                dispatcher.disconnect_all()
                dispatcher.stop_cli_server()

                try:  # shutdown ophyd threads if any
                    from ophyd._pyepics_shim import _dispatcher

                    _dispatcher.stop()
                    logger.info("Ophyd dispatcher shut down successfully.")
                except Exception as e:
                    logger.warning(
                        f"Error shutting down ophyd dispatcher: {e}\n{traceback.format_exc()}"
                    )

                logger.info("Shutting down BEC Client", repr(client))
                client.shutdown()

            # In our GUI processes a QApplication always exists by this point (and a
            # QWidget-based connector could not even be constructed without one - Qt
            # aborts first). The guard is defensive for QObject-only connectors, which
            # Qt happily creates standalone, e.g. in headless tests or plugin code.
            # Record the handler only once it is actually wired: otherwise the
            # EXIT_HANDLERS entry would suppress the registration of a later connector
            # created when an application does exist, silently losing client teardown.
            app = QApplication.instance()
            if app is not None:
                BECConnector.EXIT_HANDLERS[self.client] = terminate
                app.aboutToQuit.connect(terminate)
            else:
                logger.warning(
                    "No QApplication instance available; skipping aboutToQuit "
                    "registration for BEC client teardown handler."
                )

        if config:
            self.config = config
            self.config.widget_class = self.__class__.__name__
        else:
            logger.debug(
                f"No initial config found for {self.__class__.__name__}.\n"
                f"Initializing with default config."
            )
            self.config = ConnectionConfig(widget_class=self.__class__.__name__)

        # If the gui_id is passed, it should be respected. However, this should be revisited since
        # the gui_id has to be unique, and may no longer be.
        if gui_id:
            self.config.gui_id = gui_id
            self.gui_id: str = gui_id  # Keep namespace in sync
        else:
            self.gui_id: str = self.config.gui_id  # type: ignore

        if object_name is not None:
            self.setObjectName(object_name)

        # 1) If no objectName is set, set the initial name
        if not self.objectName():
            self.setObjectName(self.__class__.__name__)
        self.object_name = self.objectName()

        # 2) Enforce unique objectName among siblings with the same BECConnector parent
        self.setParent(parent)

        # Error popups
        self.error_utility = ErrorPopupUtility()

        self._thread_pool = QThreadPool.globalInstance()
        # Store references to running workers so they're not garbage collected prematurely.
        self._workers = []

        # If set to True, the parent_id will be always set to None, thus enforcing that the widget is accessible as a root widget of the BECGuiClient object.
        self.root_widget = root_widget
        # If set to False, this instance is not exposed through RPC at all.
        self.rpc_exposed = bool(rpc_exposed)
        # If True on a hidden parent (rpc_exposed=False), children can bubble up to
        # the next visible RPC ancestor.
        self.rpc_passthrough_children = bool(rpc_passthrough_children)

        self._update_object_name()

    @property
    def parent_id(self) -> str | None:
        try:
            if self.root_widget:
                return None
            connector_parent = self._get_rpc_parent_ancestor()
            return connector_parent.gui_id if connector_parent else None
        except Exception as e:
            logger.error(f"Error getting parent_id for {self.__class__.__name__}: {e}")
            return None

    def _get_rpc_parent_ancestor(self) -> BECConnector | None:
        """
        Find the nearest ancestor that is RPC-addressable.

        Rules:
          - If an ancestor has ``rpc_exposed=False``, it is an explicit visibility
            boundary unless ``rpc_passthrough_children=True``.
          - If an ancestor has ``RPC=False`` (but remains rpc_exposed), it is treated
            as structural and children continue to the next ancestor.
          - Lookup always happens through ``WidgetHierarchy.get_becwidget_ancestor``
            so plain ``QWidget`` nodes between connectors are ignored.
        """
        current = self
        while True:
            parent = WidgetHierarchy.get_becwidget_ancestor(current)
            if parent is None:
                return None

            if not getattr(parent, "rpc_exposed", True):
                if getattr(parent, "rpc_passthrough_children", False):
                    current = parent
                    continue
                return parent

            if getattr(parent, "RPC", True):
                return parent

            current = parent
        return None

    def change_object_name(self, name: str) -> None:
        """
        Change the object name of the widget. Unregister old name and register the new one.

        Args:
            name (str): The new object name.
        """
        self.rpc_register.remove_rpc(self)
        self.setObjectName(name.replace("-", "_").replace(" ", "_"))
        self._update_object_name()

    def _update_object_name(self) -> None:
        """
        Enforce a unique object name among siblings and register the object for RPC.
        This method is called through a single shot timer kicked off in the constructor.
        """
        # 1) Enforce unique objectName among siblings with the same BECConnector parent
        self._enforce_unique_sibling_name()
        # 2) Register the object for RPC unless instance-level exposure is disabled.
        if getattr(self, "rpc_exposed", True):
            self.rpc_register.add_rpc(self)
        try:
            self.name_established.emit(self.object_name)
        except RuntimeError as e:
            logger.warning(f"Error emitting name_established signal: {e}")
            return

    def _enforce_unique_sibling_name(self):
        """
        Enforce that this BECConnector has a unique objectName among its siblings.

        Sibling logic:
          - If there's a nearest BECConnector parent, only compare with children of that parent.
          - If parent is None (i.e., top-level object), compare with all other top-level BECConnectors.
        """
        if not shb.isValid(self):
            return

        parent_bec = WidgetHierarchy.get_becwidget_ancestor(self)

        if parent_bec:
            # We have a parent => only compare with siblings under that parent
            siblings = [sib for sib in parent_bec.findChildren(BECConnector) if shb.isValid(sib)]
        else:
            # No parent => treat all top-level BECConnectors as siblings
            # Use RPCRegister to avoid QApplication.allWidgets() during event processing.
            connections = self.rpc_register.list_all_connections().values()
            all_bec = [w for w in connections if isinstance(w, BECConnector) and shb.isValid(w)]
            siblings = [w for w in all_bec if WidgetHierarchy.get_becwidget_ancestor(w) is None]

        # Collect used names among siblings
        used_names = {sib.objectName() for sib in siblings if sib is not self}

        base_name = self.object_name
        if base_name not in used_names:
            # Name is already unique among siblings
            return

        # Need a suffix to avoid collision
        counter = 0
        while True:
            trial_name = f"{base_name}_{counter}"
            if trial_name not in used_names:
                self.setObjectName(trial_name)
                self.object_name = trial_name
                break
            counter += 1

    # pylint: disable=invalid-name
    def setObjectName(self, name: str) -> None:
        """
        Set the object name of the widget.

        Args:
            name (str): The new object name.
        """
        # sanitize before setting to avoid issues with Qt object names and RPC namespaces
        name = sanitize_namespace(name)
        super().setObjectName(name)
        self.object_name = name
        if self.rpc_register.object_is_registered(self):
            # A rename changes the serialized registry state.
            self.rpc_register.mark_broadcast_pending()
            self.rpc_register.broadcast()

    def submit_task(
        self, fn, *args, on_complete: SafeSlot = None, on_failed: SafeSlot = None, **kwargs
    ) -> Worker:
        """
        Submit a task to run in a separate thread. The task will run the specified
        function with the provided arguments and emit the completed signal when done.

        Use this method if you want to wait for a task to complete without blocking the
        main thread.

        Args:
            fn: Function to run in a separate thread.
            *args: Arguments for the function.
            on_complete: Slot to run when the task completes successfully.
            on_failed: Slot to run when the task raises; receives the formatted traceback
                string. Pass it here rather than connecting to ``worker.signals.failed``
                after this method returns: the worker starts before this method returns,
                so a late connection can miss the emission of a fast-failing task.
            **kwargs: Keyword arguments for the function.

        Returns:
            worker: The worker object that will run the task.

        Examples:
            >>> def my_function(a, b):
            >>>     print(a + b)
            >>> self.submit_task(my_function, 1, 2)

            >>> def my_function(a, b):
            >>>     print(a + b)
            >>> def on_complete():
            >>>     print("Task complete")
            >>> self.submit_task(my_function, 1, 2, on_complete=on_complete)
        """
        worker = Worker(fn, *args, **kwargs)
        if on_complete:
            worker.signals.completed.connect(on_complete)
        if on_failed:
            worker.signals.failed.connect(on_failed)
        # Keep a reference to the worker so it is not garbage collected.
        self._workers.append(worker)

        # When the worker is done (success or failure), remove it from our
        # list. The closure must disconnect itself from both signals before
        # returning: the Qt connection holds the closure strongly from C++,
        # and the closure captures self and worker — without the disconnect
        # this forms a reference cycle anchored in C++ that Python's GC
        # cannot break, keeping the owning widget alive forever.
        def _discard_worker(*_):
            for signal in (worker.signals.completed, worker.signals.failed):
                try:
                    signal.disconnect(_discard_worker)
                except (RuntimeError, TypeError):
                    pass
            try:
                self._workers.remove(worker)
            except ValueError:
                pass

        worker.signals.completed.connect(_discard_worker)
        worker.signals.failed.connect(_discard_worker)
        self._thread_pool.start(worker)
        return worker

    def _get_all_rpc(self) -> dict:
        """Get all registered RPC objects."""
        all_connections = self.rpc_register.list_all_connections()
        return dict(all_connections)

    @property
    def _rpc_id(self) -> str:
        """Get the RPC ID of the widget."""
        return self.gui_id

    @_rpc_id.setter
    def _rpc_id(self, rpc_id: str) -> None:
        """Set the RPC ID of the widget."""
        self.gui_id = rpc_id

    @property
    def _config_dict(self) -> dict:
        """
        Get the configuration of the widget.

        Returns:
            dict: The configuration of the widget.
        """
        return self.config.model_dump()

    @_config_dict.setter
    def _config_dict(self, config: BaseModel) -> None:
        """
        Set the configuration of the widget.

        Args:
            config (BaseModel): The new configuration model.
        """
        self.config = config

    # FIXME some thoughts are required to decide how this should work with rpc registry
    def apply_config(self, config: dict, generate_new_id: bool = True) -> None:
        """
        Apply the configuration to the widget.

        Args:
            config (dict): Configuration settings.
            generate_new_id (bool): If True, generate a new GUI ID for the widget.
        """
        self.config = ConnectionConfig(**config)
        if generate_new_id is True:
            gui_id = str(uuid.uuid4())
            self.rpc_register.remove_rpc(self)
            self._set_gui_id(gui_id)
            self.rpc_register.add_rpc(self)
        else:
            self.gui_id = self.config.gui_id

    # FIXME some thoughts are required to decide how this should work with rpc registry
    def load_config(self, path: str | None = None, gui: bool = False):
        """
        Load the configuration of the widget from YAML.

        Args:
            path (str | None): Path to the configuration file for non-GUI dialog mode.
            gui (bool): If True, use the GUI dialog to load the configuration file.
        """
        if gui is True:
            config = load_yaml_gui(self)
        else:
            config = load_yaml(path)

        if config is not None:
            if config.get("widget_class") != self.__class__.__name__:
                raise ValueError(
                    f"Configuration file is not for {self.__class__.__name__}. Got configuration for {config.get('widget_class')}."
                )
            self.apply_config(config)

    def save_config(self, path: str | None = None, gui: bool = False):
        """
        Save the configuration of the widget to YAML.

        Args:
            path (str | None): Path to save the configuration file for non-GUI dialog mode.
            gui (bool): If True, use the GUI dialog to save the configuration file.
        """
        if gui is True:
            save_yaml_gui(self, self._config_dict)
        else:
            if path is None:
                path = os.getcwd()
            file_path = os.path.join(path, f"{self.__class__.__name__}_config.yaml")
            save_yaml(file_path, self._config_dict)

    # @SafeSlot(str)
    def _set_gui_id(self, gui_id: str) -> None:
        """
        Set the GUI ID for the widget.

        Args:
            gui_id (str): GUI ID.
        """
        self.config.gui_id = gui_id
        self.gui_id = gui_id

    def get_obj_by_id(self, obj_id: str):
        if obj_id == self.gui_id:
            return self

    def get_bec_shortcuts(self):
        """Get BEC shortcuts for the widget.

        Without a connection to BEC the shortcuts are empty (no devices, no scans, no queue);
        they are filled in again once the client connects.
        """
        # pylint: disable=import-outside-toplevel
        from bec_lib.devicemanager import DeviceContainer

        device_manager = self.client.device_manager
        self.dev = device_manager.devices if device_manager is not None else DeviceContainer()
        self.scans = getattr(self.client, "scans", None)
        self.queue = getattr(self.client, "queue", None)
        self.scan_storage = self.queue.scan_storage if self.queue is not None else None
        self.dap = getattr(self.client, "dap", None)
        BECConnector._SHORTCUT_USERS.add(self)

    @classmethod
    def refresh_bec_shortcuts(cls) -> None:
        """Get the BEC shortcuts again for all widgets that use them, after the client connected."""
        for widget in list(cls._SHORTCUT_USERS):
            if shb.isValid(widget) and not widget._destroyed:
                widget.get_bec_shortcuts()

    def update_client(self, client) -> None:
        """Update the client and device manager from BEC and create object for BEC shortcuts.

        Args:
            client: BEC client.
        """
        self.client = client
        self.get_bec_shortcuts()

    @SafeSlot(ConnectionConfig)  # TODO can be also dict
    def on_config_update(self, config: ConnectionConfig | dict) -> None:
        """
        Update the configuration for the widget.

        Args:
            config (ConnectionConfig | dict): Configuration settings.
        """
        gui_id = getattr(config, "gui_id", None)
        if isinstance(config, dict):
            config = ConnectionConfig(**config)
        self.config = config
        if gui_id and config.gui_id != gui_id:  # Recreating config should not overwrite the gui_id
            self.config.gui_id = gui_id

    def remove(self):
        """Cleanup the BECConnector"""
        # If the widget is from Qt, trigger its close method.
        if hasattr(self, "close"):
            self.close()
        # If the widget is neither from a Dock nor from Qt, remove it from the RPC registry.
        # i.e. Curve Item from Waveform
        else:
            self.rpc_register.remove_rpc(self)
        self.widget_removed.emit()  # Emit the remove signal to notify listeners (eg docks in QtADS)

    def get_config(self, dict_output: bool = True) -> dict | BaseModel:
        """
        Get the configuration of the widget.

        Args:
            dict_output (bool): If True, return the configuration as a dictionary.
                                If False, return the configuration as a pydantic model.

        Returns:
            dict | BaseModel: The configuration of the widget.
        """
        if dict_output:
            return self.config.model_dump()
        else:
            return self.config

    def export_settings(self) -> dict:
        """
        Export the settings of the widget as dict.

        Returns:
            dict: The exported settings of the widget.
        """

        # We first get all qproperties that were defined in a bec_widgets class
        objs = self._get_bec_meta_objects()
        settings = {}
        for prop_name in objs.keys():
            try:
                prop_value = getattr(self, prop_name)
                settings[prop_name] = prop_value
            except Exception as e:
                logger.warning(
                    f"Could not export property '{prop_name}' from '{self.__class__.__name__}': {e}"
                )
        return settings

    def load_settings(self, settings: dict) -> None:
        """
        Load the settings of the widget from dict.

        Args:
            settings (dict): The settings to load into the widget.
        """
        objs = self._get_bec_meta_objects()
        for prop_name, prop_value in settings.items():
            if prop_name in objs:
                try:
                    setattr(self, prop_name, prop_value)
                except Exception as e:
                    logger.warning(
                        f"Could not load property '{prop_name}' into '{self.__class__.__name__}': {e}"
                    )

    def _get_bec_meta_objects(self) -> dict:
        """
        Get BEC meta objects for the widget.

        Returns:
            dict: BEC meta objects.
        """
        if not isinstance(self, QObject):
            return {}
        objects = {}
        for name, attr in vars(self.__class__).items():
            if isinstance(attr, Property):
                # Check if the property is a SafeProperty
                is_safe_property = getattr(attr.fget, "__is_safe_getter__", False)
                if is_safe_property:
                    objects[name] = attr
        return objects


# --- Example usage of BECConnector: running a simple task ---
if __name__ == "__main__":  # pragma: no cover
    import sys

    # Create a QApplication instance (required for QThreadPool)
    app = QApplication(sys.argv)

    connector = BECConnector()

    def print_numbers():
        """
        Task function that prints numbers 1 to 10 with a 0.5 second delay between each.
        """
        for i in range(1, 11):
            print(i)
            time.sleep(0.5)

    def task_complete():
        """
        Called when the task is complete.
        """
        print("Task complete")
        # Exit the application after the task completes.
        app.quit()

    # Submit the task using the connector's submit_task method.
    connector.submit_task(print_numbers, on_complete=task_complete)

    # Start the Qt event loop.
    sys.exit(app.exec_())
