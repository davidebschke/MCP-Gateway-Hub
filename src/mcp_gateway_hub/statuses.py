"""Statuses that the hub reports for MCP servers."""

__all__ = ["ServerError", "ServerState", "ServerStatus"]

from dataclasses import dataclass
from enum import StrEnum


class ServerState(StrEnum):
    """Tells whether a server can be used."""

    STARTING = "starting"
    ONLINE = "online"
    ERROR = "error"
    OFF = "off"


class ServerError(StrEnum):
    """The kind of an error, which never contains secrets."""

    # The key is lost or the values are damaged. The configuration must
    # be entered again.
    DECRYPTION_FAILED = "decryption_failed"
    # The key may still exist, so new values would not help.
    KEY_STORE_UNAVAILABLE = "key_store_unavailable"


@dataclass(frozen=True)
class ServerStatus:
    """The state of a server and, for an error, its kind."""

    state: ServerState
    error: ServerError | None = None
