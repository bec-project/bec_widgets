from __future__ import annotations

import functools
import time
import traceback
import types
from contextlib import contextmanager
from typing import TYPE_CHECKING, Callable, Literal, TypeVar

from bec_lib.client import BECClient
from bec_lib.endpoints import MessageEndpoints
from bec_lib.logger import bec_logger
from bec_lib.utils.import_utils import lazy_import
from qtpy.QtCore import Qt, QThreadPool, QTimer
from qtpy.QtWidgets import QApplication, QWidget
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import RedisError
from redis.exceptions import TimeoutError as RedisTimeoutError

from bec_widgets.utils.bec_connection import ConnectionState
from bec_widgets.utils.bec_connector import BECConnector, Worker
from bec_widgets.utils.bec_dispatcher import BECDispatcher
from bec_widgets.utils.container_utils import WidgetContainerUtils
from bec_widgets.utils.error_popups import ErrorPopupUtility
from bec_widgets.utils.rpc_logging import elapsed_seconds, format_elapsed
from bec_widgets.utils.rpc_register import RPCRegister
from bec_widgets.utils.screen_utils import apply_window_geometry
from bec_widgets.widgets.containers.dock_area.dock_area import BECDockArea
from bec_widgets.widgets.containers.main_window.main_window import BECMainWindow, BECMainWindowNoRPC

if TYPE_CHECKING:  # pragma: no cover
    from bec_lib import messages
    from qtpy.QtCore import QObject
else:
    messages = lazy_import("bec_lib.messages")
logger = bec_logger.logger


T = TypeVar("T")


class RegistryNotReadyError(Exception):
    """Raised when trying to access an object from the RPC registry that is not yet registered."""


@contextmanager
def rpc_exception_hook(err_func):
    """This context replaces the popup message box for error display with a specific hook"""
    # get error popup utility singleton
    popup = ErrorPopupUtility()
    # save current setting
    old_exception_hook = popup.custom_exception_hook

    # install err_func, if it is a callable
    # IMPORTANT, Keep self here, because this method is overwriting the custom_exception_hook
    # of the ErrorPopupUtility (popup instance) class.
    def custom_exception_hook(self, exc_type, value, tb, **kwargs):
        err_func({"error": popup.get_error_message(exc_type, value, tb)})

    popup.custom_exception_hook = types.MethodType(custom_exception_hook, popup)

    try:
        yield popup
    finally:
        # restore state of error popup utility singleton
        popup.custom_exception_hook = old_exception_hook


class SingleshotRPCRepeat:
    def __init__(self, max_delay: int = 2000):
        self.max_delay = max_delay
        self.accumulated_delay = 0

    def __iadd__(self, delay: int):
        self.accumulated_delay += delay
        if self.accumulated_delay > self.max_delay:
            raise RegistryNotReadyError("Max delay exceeded for RPC singleshot repeat")
        return self


class RPCServer:
    client: BECClient

    def __init__(
        self,
        gui_id: str,
        dispatcher: BECDispatcher | None = None,
        client: BECClient | None = None,
        config=None,
        gui_class_id: str = "bec",
    ) -> None:
        self.status = messages.BECStatus.BUSY
        self.dispatcher = BECDispatcher(config=config) if dispatcher is None else dispatcher
        self.client = self.dispatcher.client if client is None else client
        self.client.start()
        self.gui_id = gui_id
        # register broadcast callback
        self.rpc_register = RPCRegister()
        self.rpc_register.add_callback(self.broadcast_registry_update)

        self.dispatcher.connect_slot(
            self.on_rpc_update, MessageEndpoints.gui_instructions(self.gui_id)
        )

        # Setup QTimer for heartbeat
        self._heartbeat_timer = QTimer()
        self._heartbeat_worker: Worker | None = None
        self._heartbeat_timer.timeout.connect(self.emit_heartbeat)
        self._heartbeat_timer.start(200)
        self._broadcasted_data = {}
        self._rpc_singleshot_repeats: dict[str, SingleshotRPCRepeat] = {}

        self.status = messages.BECStatus.RUNNING
        logger.success(f"Server started with gui_id: {self.gui_id}")

    def on_rpc_update(self, msg: dict, metadata: dict):
        request_id = metadata.get("request_id")
        if request_id is None:
            logger.error("Received RPC instruction without request_id")
            return
        method = msg.get("action")
        parameter = msg.get("parameter", {})
        args = parameter.get("args", [])
        kwargs = parameter.get("kwargs", {})
        target_gui_id = parameter.get("gui_id")
        sent_at = metadata.get("sent_at")
        deadline = metadata.get("deadline")
        timeout = metadata.get("timeout")
        received_at = time.time()
        receive_latency = elapsed_seconds(sent_at, received_at)
        stale_on_receive = deadline is not None and received_at > deadline
        logger.info(
            "GUI RPC server received request "
            f"request_id={request_id} method={method} gui_id={self.gui_id} "
            f"target_gui_id={target_gui_id} timeout={timeout} "
            f"receive_latency_s={format_elapsed(receive_latency)} "
            f"stale_on_receive={stale_on_receive}"
        )
        if stale_on_receive:
            logger.warning(
                "GUI RPC server received request after client timeout deadline "
                f"request_id={request_id} method={method} gui_id={self.gui_id} "
                f"target_gui_id={target_gui_id} timeout={timeout} "
                f"receive_latency_s={format_elapsed(receive_latency)}"
            )
        logger.debug(f"Received RPC instruction: {msg}, metadata: {metadata}")

        # Shutdown must acknowledge before teardown starts. The generic RPC path
        # below publishes successful responses through QTimer.singleShot(0);
        # for system.shutdown that would race with the queued app quit and
        # dispatcher shutdown scheduled by _shutdown_gui_server().
        if method == "system.shutdown":
            execution_start = time.perf_counter()
            try:
                self.run_system_rpc(method, args, kwargs)
            except Exception:
                execution_duration = time.perf_counter() - execution_start
                content = traceback.format_exc()
                logger.error(
                    "GUI RPC server shutdown request failed "
                    f"request_id={request_id} method={method} gui_id={self.gui_id} "
                    f"execution_duration_s={execution_duration:.3f}\n{content}"
                )
                self.send_response(request_id, False, {"error": content})
            else:
                execution_duration = time.perf_counter() - execution_start
                logger.info(
                    "GUI RPC server acknowledged shutdown request "
                    f"request_id={request_id} method={method} gui_id={self.gui_id} "
                    f"execution_duration_s={execution_duration:.3f}"
                )
                self.send_response(request_id, True, {"result": None})
            return

        execution_start = time.perf_counter()
        with rpc_exception_hook(functools.partial(self.send_response, request_id, False)):
            try:
                if method.startswith("system."):
                    res = self.run_system_rpc(method, args, kwargs)
                else:
                    obj = self.get_object_from_config(parameter)
                    res = self.run_rpc(obj, method, args, kwargs)
            except Exception:
                execution_duration = time.perf_counter() - execution_start
                content = traceback.format_exc()
                logger.error(
                    "GUI RPC server execution failed "
                    f"request_id={request_id} method={method} gui_id={self.gui_id} "
                    f"target_gui_id={target_gui_id} execution_duration_s={execution_duration:.3f}\n"
                    f"{content}"
                )
                self.send_response(request_id, False, {"error": content})
            else:
                execution_duration = time.perf_counter() - execution_start
                response_stale = deadline is not None and time.time() > deadline
                logger.info(
                    "GUI RPC server executed request "
                    f"request_id={request_id} method={method} gui_id={self.gui_id} "
                    f"target_gui_id={target_gui_id} execution_duration_s={execution_duration:.3f} "
                    f"response_after_client_deadline={response_stale}"
                )
                if response_stale:
                    logger.warning(
                        "GUI RPC server response is late for client timeout "
                        f"request_id={request_id} method={method} gui_id={self.gui_id} "
                        f"target_gui_id={target_gui_id} timeout={timeout} "
                        f"execution_duration_s={execution_duration:.3f}"
                    )
                logger.debug(f"RPC instruction executed successfully: {res}")
                self._rpc_singleshot_repeats[request_id] = SingleshotRPCRepeat()
                QTimer.singleShot(0, lambda: self.serialize_result_and_send(request_id, res))

    def send_response(self, request_id: str, accepted: bool, msg: dict):
        log_message = (
            "GUI RPC server publishing response "
            f"request_id={request_id} gui_id={self.gui_id} accepted={accepted}"
        )
        if accepted:
            logger.info(log_message)
        else:
            logger.error(log_message)
        self.client.connector.set_and_publish(
            MessageEndpoints.gui_instruction_response(request_id),
            messages.RequestResponseMessage(accepted=accepted, message=msg),
            expire=60,
        )

    def get_object_from_config(self, config: dict):
        gui_id = config.get("gui_id")
        obj = self.rpc_register.get_rpc_by_id(gui_id)
        if obj is None:
            raise ValueError(f"Object with gui_id {gui_id} not found")
        return obj

    def run_rpc(self, obj, method, args, kwargs):
        # Run with rpc registry broadcast, but only once
        with RPCRegister.delayed_broadcast():
            logger.debug(f"Running RPC instruction: {method} with args: {args}, kwargs: {kwargs}")
            if method == "raise" and hasattr(
                obj, "setWindowState"
            ):  # special case for raising windows, should work even if minimized
                # this is a special case for raising windows for gnome on Red Hat (RHEL) 9 systems where changing focus is suppressed by default
                # The procedure is as follows:
                # 1. Get the current window state to check if the window is minimized and remove minimized flag
                # 2. Then in order to force gnome to raise the window, we set the window to stay on top temporarily
                #    and call raise_() and activateWindow()
                #    This forces gnome to raise the window even if focus stealing is prevented
                # 3. Flag for stay on top is removed again to restore the original window state
                # 4. Finally, we call show() to ensure the window is visible

                state = getattr(obj, "windowState", lambda: Qt.WindowNoState)()
                target_state = state | Qt.WindowActive
                if state & Qt.WindowMinimized:
                    target_state &= ~Qt.WindowMinimized
                obj.setWindowState(target_state)
                if hasattr(obj, "showNormal") and state & Qt.WindowMinimized:
                    obj.showNormal()
                if hasattr(obj, "raise_"):
                    obj.setWindowFlags(obj.windowFlags() | Qt.WindowStaysOnTopHint)
                    obj.raise_()
                if hasattr(obj, "activateWindow"):
                    obj.activateWindow()
                obj.setWindowFlags(obj.windowFlags() & ~Qt.WindowStaysOnTopHint)
                obj.show()
                res = None
            else:
                target_obj, method_obj = self._resolve_rpc_target(obj, method)
                # check if the method accepts args and kwargs
                if not callable(method_obj):
                    if not args:
                        res = method_obj
                    else:
                        setattr(target_obj, method, args[0])
                        res = None
                else:
                    res = method_obj(*args, **kwargs)
        return res

    def _resolve_rpc_target(self, obj, method: str) -> tuple[object, object]:
        """
        Resolve a method/property access target for RPC execution.

        Primary target is the object itself. If not found there and the class defines
        ``RPC_CONTENT_CLASS``, unresolved method names can be delegated to the content
        widget referenced by ``RPC_CONTENT_ATTR`` (default ``content``), but only when
        the method is explicitly listed in the content class ``USER_ACCESS``.
        """
        if hasattr(obj, method):
            return obj, getattr(obj, method)

        content_cls = getattr(type(obj), "RPC_CONTENT_CLASS", None)
        if content_cls is None:
            raise AttributeError(f"{type(obj).__name__} has no attribute '{method}'")

        content_user_access = set()
        for entry in getattr(content_cls, "USER_ACCESS", []):
            if entry.endswith(".setter"):
                content_user_access.add(entry.split(".setter")[0])
            else:
                content_user_access.add(entry)

        if method not in content_user_access:
            raise AttributeError(f"{type(obj).__name__} has no attribute '{method}'")

        content_attr = getattr(type(obj), "RPC_CONTENT_ATTR", "content")
        target_obj = getattr(obj, content_attr, None)
        if target_obj is None:
            raise AttributeError(
                f"{type(obj).__name__} has no content target '{content_attr}' for RPC delegation"
            )
        if not isinstance(target_obj, content_cls):
            raise AttributeError(
                f"{type(obj).__name__}.{content_attr} is not instance of {content_cls.__name__}"
            )
        if not hasattr(target_obj, method):
            raise AttributeError(f"{content_cls.__name__} has no attribute '{method}'")
        return target_obj, getattr(target_obj, method)

    def run_system_rpc(self, method: str, args: list, kwargs: dict):
        if method == "system.launch_dock_area":
            return self._launch_dock_area(*args, **kwargs)
        if method == "system.shutdown":
            return self._shutdown_gui_server()
        if method == "system.list_capabilities":
            return {"system.launch_dock_area": True, "system.shutdown": True}
        raise ValueError(f"Unknown system RPC method: {method}")

    @staticmethod
    def _shutdown_gui_server() -> None:
        app = QApplication.instance()
        if app is None:
            return
        gui_server = getattr(app, "gui_server", None)
        if gui_server is not None and hasattr(gui_server, "request_shutdown"):
            QTimer.singleShot(0, gui_server.request_shutdown)
            return
        QTimer.singleShot(0, app.quit)

    @staticmethod
    def _launch_dock_area(
        name: str | None = None,
        geometry: tuple[int, int, int, int] | None = None,
        startup_profile: str | Literal["restore", "skip"] | None = None,
    ) -> QWidget | None:
        from bec_widgets.applications import bw_launch

        with RPCRegister.delayed_broadcast() as rpc_register:
            existing_dock_areas = rpc_register.get_names_of_rpc_by_class_type(BECDockArea)
            if name is not None:
                WidgetContainerUtils.raise_for_invalid_name(name)
                if name in existing_dock_areas:
                    name = WidgetContainerUtils.generate_unique_name(name, existing_dock_areas)
            else:
                name = WidgetContainerUtils.generate_unique_name("dock_area", existing_dock_areas)

            result_widget = bw_launch.dock_area(object_name=name, startup_profile=startup_profile)
            result_widget.window().setWindowTitle(f"BEC - {name}")

            if isinstance(result_widget, BECMainWindow):
                apply_window_geometry(result_widget, geometry)
                result_widget.show()
            else:
                window = BECMainWindowNoRPC()
                window.setCentralWidget(result_widget)
                window.setWindowTitle(f"BEC - {result_widget.objectName()}")
                apply_window_geometry(window, geometry)
                window.show()
            return result_widget

    def serialize_result_and_send(self, request_id: str, res: object):
        """
        Serialize the result of an RPC call and send it back to the client.

        Note: If the object is not yet registered in the RPC registry, this method
        will retry serialization after a short delay, up to a maximum delay. In order
        to avoid processEvents calls in the middle of serialization, QTimer.singleShot is used.
        This allows the target event to 'float' to the next event loop iteration until the
        object is registered.
        The 'jump' to the next event loop is indicated by raising a RegistryNotReadyError, see
        _serialize_bec_connector.

        Args:
            request_id (str): The ID of the request.
            res (object): The result of the RPC call.
        """
        retry_delay = 100
        try:
            if isinstance(res, list):
                res = [self.serialize_object(obj) for obj in res]
            elif isinstance(res, dict):
                res = {key: self.serialize_object(val) for key, val in res.items()}
            else:
                res = self.serialize_object(res)
        except RegistryNotReadyError:
            try:
                repeat = self._rpc_singleshot_repeats[request_id]
                repeat += retry_delay
                logger.warning(
                    "GUI RPC result serialization delayed; retrying "
                    f"request_id={request_id} retry_delay_ms={retry_delay} "
                    f"accumulated_delay_ms={repeat.accumulated_delay} "
                    f"max_delay_ms={repeat.max_delay}"
                )
                QTimer.singleShot(
                    retry_delay, lambda: self.serialize_result_and_send(request_id, res)
                )
            except RegistryNotReadyError:
                logger.error(
                    f"Max delay exceeded for RPC request {request_id}, sending error response"
                )
                self.send_response(
                    request_id,
                    False,
                    {
                        "error": f"Max delay exceeded for RPC request {request_id}, object not registered in time."
                    },
                )
                self._rpc_singleshot_repeats.pop(request_id, None)
            return
        except Exception as exc:
            logger.error(f"Error while serializing RPC result: {exc}")
            self.send_response(
                request_id,
                False,
                {"error": f"Error while serializing RPC result: {exc}\n{traceback.format_exc()}"},
            )
        else:
            self.send_response(request_id, True, {"result": res})
        self._rpc_singleshot_repeats.pop(request_id, None)

    def serialize_object(self, obj: T) -> None | dict | T:
        """
        Serialize all BECConnector objects.

        Args:
            obj: The object to be serialized.

        Returns:
            None | dict | T: The serialized object or None if the object is not a BECConnector.
        """
        if not isinstance(obj, BECConnector):
            return obj
        # Respect RPC = False
        if getattr(obj, "RPC", True) is False:
            return None
        # Respect rpc_exposed = False
        if getattr(obj, "rpc_exposed", True) is False:
            return None
        return self._serialize_bec_connector(obj, wait=True)

    def emit_heartbeat(self) -> None:
        """
        Emit a heartbeat message to the GUI server.
        This method is called periodically to indicate that the server is still running.

        The write runs on the thread pool, one at a time: while Redis does not answer, the
        client retries for minutes, which must not freeze the GUI. Beats are skipped meanwhile.
        """
        if self._heartbeat_worker is not None or not self._redis_answers():
            return
        self._heartbeat_worker = Worker(self._write_heartbeat)
        self._heartbeat_worker.signals.completed.connect(self._on_heartbeat_written)
        self._heartbeat_worker.signals.failed.connect(self._on_heartbeat_written)
        QThreadPool.globalInstance().start(self._heartbeat_worker)

    def _redis_answers(self) -> bool:
        return self.dispatcher.connection.state == ConnectionState.CONNECTED

    def _on_heartbeat_written(self, *_args) -> None:
        self._heartbeat_worker = None

    def _write_heartbeat(self) -> None:
        """Write the heartbeat message to Redis."""
        logger.trace(f"Emitting heartbeat for {self.gui_id}")
        try:
            self.client.connector.set(
                MessageEndpoints.gui_heartbeat(self.gui_id),
                messages.StatusMessage(name=self.gui_id, status=self.status, info={}),
                expire=10,
            )
        except RedisError as exc:
            logger.error(f"Error while emitting heartbeat: {exc}")

    def broadcast_registry_update(self, connections: dict) -> None:
        """
        Broadcast the registry update to all the callbacks.
        This method is called whenever the registry is updated.
        """
        data = {}
        for key, val in connections.items():
            if not isinstance(val, BECConnector):
                continue
            if not getattr(val, "RPC", True):
                continue
            if not getattr(val, "rpc_exposed", True):
                continue
            data[key] = self._serialize_bec_connector(val)
        if self._broadcasted_data == data:
            return

        logger.debug(f"Broadcasting registry update: {data} for {self.gui_id}")
        try:
            self.client.connector.xadd(
                MessageEndpoints.gui_registry_state(self.gui_id),
                msg_dict={"data": messages.GUIRegistryStateMessage(state=data)},
                max_size=1,
                expire=3600,
            )
        except (RedisConnectionError, RedisTimeoutError) as exc:
            # widgets open and close without Redis too; sent again by resend_registry
            logger.warning(f"Registry update not sent: {exc}")
            self._broadcasted_data = {}
            return
        self._broadcasted_data = data

    def resend_registry(self) -> None:
        """Send the registry again after Redis did not answer for a while."""
        self._broadcasted_data = {}
        self.rpc_register.mark_broadcast_pending()
        self.rpc_register.broadcast()

    def _serialize_bec_connector(self, connector: BECConnector, wait=False) -> dict:
        """
        Create the serialization dict for a single BECConnector.

        Args:
            connector (BECConnector): The BECConnector to serialize.
            wait (bool): If True, wait until the object is registered in the RPC register.

        Returns:
            dict: The serialized BECConnector object.
        """

        config_dict = connector.config.model_dump()
        config_dict["parent_id"] = getattr(connector, "parent_id", None)

        try:
            parent = connector.parent()
            if isinstance(parent, BECMainWindow):
                container_proxy = parent.gui_id
            else:
                container_proxy = None
        except Exception as e:
            container_proxy = None
            logger.error(f"Error while serializing RPC result: {e}")

        if wait and not self.rpc_register.object_is_registered(connector):
            raise RegistryNotReadyError(f"Connector {connector} not registered yet")

        widget_class = getattr(connector, "rpc_widget_class", None)
        if not widget_class:
            widget_class = connector.__class__.__name__

        return {
            "gui_id": connector.gui_id,
            "object_name": connector.object_name or connector.__class__.__name__,
            "widget_class": widget_class,
            "config": config_dict,
            "container_proxy": container_proxy,
            "__rpc__": getattr(connector, "rpc_exposed", True),
        }

    def shutdown(self):
        """
        Shut the RPC server down: stop the heartbeat, release the dispatcher
        subscription and the registry callback. Safe to call multiple times.

        The BEC client is intentionally NOT shut down here: it is shared with the
        dispatcher (and, in the companion app, with the exit ``terminate`` handler).
        Shutting it down here would stop the connector's listener thread, so a later
        ``dispatcher.disconnect_all()`` (which routes through
        ``ManagedRedisConnection.unregister``) would early-return and silently leave
        subscriptions alive. Client teardown is left to ``BECConnector.terminate`` /
        the dispatcher fixture, which own the client lifecycle.
        """
        self.status = messages.BECStatus.IDLE
        self._heartbeat_timer.stop()
        if self._heartbeat_worker is None and self._redis_answers():
            # the last beat says IDLE; skipped while Redis does not answer, not to block the exit
            self._write_heartbeat()
        self.dispatcher.disconnect_slot(
            self.on_rpc_update, MessageEndpoints.gui_instructions(self.gui_id)
        )
        self.rpc_register.remove_callback(self.broadcast_registry_update)
        logger.info("Succeeded in shutting down CLI server")
