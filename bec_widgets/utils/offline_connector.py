"""Stand-in for the Redis connector of the BEC client while Redis does not answer.

The dispatcher puts it on the client when the app starts without Redis and when the connection is
lost later, so that widgets use ``client.connector`` the same way with and without a connection:

* reads answer at once and empty (``get`` -> None, ``xread`` -> [], ...), as Redis without BEC data;
* new subscriptions are kept and made on the real connector once Redis answers;
* writes raise ``BECNotConnectedError`` at once, instead of waiting for a server that is not there.

Whoever keeps a reference to it can go on using it: once connected, it passes every call on.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable

import redis
from bec_lib.logger import bec_logger

if TYPE_CHECKING:  # pragma: no cover
    from bec_lib.redis_connector import RedisConnector

logger = bec_logger.logger


class BECNotConnectedError(redis.exceptions.ConnectionError):
    """A write to Redis while the app runs without a connection to BEC."""


@dataclass
class _Registration:
    """One subscription kept while offline: a topic or a pattern, with its callback."""

    raw: str
    endpoint: Any
    cb: Callable
    is_pattern: bool
    kwargs: dict = field(default_factory=dict)


# reads answer as Redis without any BEC data
_EMPTY_READS: dict[str, Callable[..., Any]] = {
    "get": lambda *_a, **_k: None,
    "get_last": lambda *_a, **_k: None,
    "mget": lambda topics, *_a, **_k: [None] * len(topics),
    "lrange": lambda *_a, **_k: [],
    "llen": lambda *_a, **_k: 0,
    "keys": lambda *_a, **_k: [],
    "xread": lambda *_a, **_k: [],
    "raw_xread": lambda *_a, **_k: [],
    "xrange": lambda *_a, **_k: [],
    "xrevrange": lambda *_a, **_k: [],
    "get_set_members": lambda *_a, **_k: set(),
    "poll_messages": lambda *_a, **_k: None,
    "can_connect": lambda *_a, **_k: False,
    "redis_server_is_running": lambda *_a, **_k: False,
}

# taken from the real connector: these do not wait for Redis
_PASSTHROUGH = {
    "host",
    "port",
    "username",
    "connection_error_str",
    "extract_raw_endpoints_from_info",
    "set_retry_enabled",
    "shutdown",
    "_managed_connection",
}


class OfflineConnector:
    """The client's connector while Redis does not answer; see the module docstring.

    Args:
        connector (RedisConnector): The client's own connector, which has no connection.
    """

    def __init__(self, connector: RedisConnector):
        self._connector = connector
        self._connected = False
        self._registrations: list[_Registration] = []

    @property
    def connector(self) -> RedisConnector:
        """The real connector this one stands in for."""
        return self._connector

    def set_connector(self, connector: RedisConnector) -> None:
        """Stand in for another connector, e.g. the one of a failed reconnect."""
        self._connector = connector

    # -- subscriptions ---------------------------------------------------------------------------
    def _split(self, endpoints) -> list[tuple[str, Any]]:
        """Pairs of (raw endpoint string, endpoint as given) for one or several endpoints."""
        items = endpoints if isinstance(endpoints, (list, tuple)) else [endpoints]
        pairs = []
        for item in items:
            raw, _ = self._connector.extract_raw_endpoints_from_info(item)
            pairs.extend((r, item) for r in raw)
        return pairs

    def register(self, topics=None, patterns=None, cb=None, **kwargs) -> None:
        """Keep the subscription; it is made on the real connector once Redis answers."""
        if self._connected:
            self._connector.register(topics=topics, patterns=patterns, cb=cb, **kwargs)
            return
        for raw, endpoint in self._split(topics) if topics is not None else []:
            self._registrations.append(_Registration(raw, endpoint, cb, False, kwargs))
        for raw, endpoint in self._split(patterns) if patterns is not None else []:
            self._registrations.append(_Registration(raw, endpoint, cb, True, kwargs))

    def unregister(self, topics=None, patterns=None, cb=None) -> None:
        """Drop kept subscriptions and those made before the connection was lost."""
        try:
            self._connector.unregister(topics=topics, patterns=patterns, cb=cb)
        except (redis.exceptions.ConnectionError, redis.exceptions.TimeoutError):
            # the callback is gone, only Redis could not be told
            logger.debug("Unsubscribed without a connection to Redis")
        if topics is None and patterns is None:
            selected, is_pattern = None, None
        elif patterns is not None:
            selected, is_pattern = {raw for raw, _ in self._split(patterns)}, True
        else:
            selected, is_pattern = {raw for raw, _ in self._split(topics)}, False

        def matches(reg: _Registration) -> bool:
            if cb is not None and reg.cb != cb:
                return False
            if selected is None:
                return True
            return reg.is_pattern == is_pattern and reg.raw in selected

        self._registrations = [reg for reg in self._registrations if not matches(reg)]

    def any_stream_is_registered(self, topics, cb) -> bool:
        """Whether one of the topics is already subscribed or kept for this callback."""
        if self._connector.any_stream_is_registered(topics, cb):
            return True
        raws = {raw for raw, _ in self._split(topics)}
        return any(
            not reg.is_pattern and reg.cb == cb and reg.raw in raws for reg in self._registrations
        )

    def connect(self, connector: RedisConnector) -> int:
        """Make the kept subscriptions on the real connector and pass every call on from now on.

        Args:
            connector (RedisConnector): The connector of the client, which is connected.

        Returns:
            int: The number of subscriptions made.
        """
        self._connector = connector
        self._connected = True
        registrations, self._registrations = self._registrations, []
        for reg in registrations:
            target = {"patterns" if reg.is_pattern else "topics": reg.endpoint}
            try:
                connector.register(**target, cb=reg.cb, **reg.kwargs)
            except Exception:  # pylint: disable=broad-except
                # one bad subscription must not keep the others from being made
                logger.exception(f"Could not subscribe to {reg.raw}")
        return len(registrations)

    # -- everything else -------------------------------------------------------------------------
    def __getattr__(self, name: str):
        if name in _PASSTHROUGH or self._connected:
            return getattr(self._connector, name)
        if name in _EMPTY_READS:
            return _EMPTY_READS[name]
        if name.startswith("__"):
            raise AttributeError(name)

        def not_connected(*_args, **_kwargs):
            address = f"{self._connector.host}:{self._connector.port}"
            raise BECNotConnectedError(f"Not connected to BEC: Redis at {address} does not answer.")

        return not_connected
