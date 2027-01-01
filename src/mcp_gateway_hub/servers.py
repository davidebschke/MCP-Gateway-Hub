"""Persistent storage of MCP servers."""

__all__ = [
    "DuplicateServerError",
    "InvalidServerConfigError",
    "Server",
    "ServerNotFoundError",
    "ServerStore",
]

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from sqlalchemy import (
    Connection,
    Engine,
    Row,
    delete,
    insert,
    select,
    update,
)
from sqlalchemy.exc import IntegrityError

from mcp_gateway_hub.categories import CategoryNotFoundError
from mcp_gateway_hub.encryption import (
    Cipher,
    DecryptionError,
    KeyStoreUnavailableError,
    load_cipher,
)
from mcp_gateway_hub.models import (
    DEFAULT_CATEGORY,
    Category,
    StoredServer,
    StoredServerConfig,
)
from mcp_gateway_hub.names import validate_name
from mcp_gateway_hub.server_configs import (
    CONFIG_COLUMNS,
    ServerConfig,
    decrypt_config,
    delete_config,
    encrypt_config,
    insert_config,
    update_config,
)
from mcp_gateway_hub.statuses import ServerError, ServerState, ServerStatus


@dataclass(frozen=True)
class Server:
    """An MCP server without its configuration."""

    name: str
    category: str
    enabled: bool


class ServerNotFoundError(LookupError):
    """Raised when a server does not exist."""

    def __init__(self, name: str) -> None:
        """Describe which server is missing."""
        super().__init__(f"The server '{name}' does not exist.")


class DuplicateServerError(ValueError):
    """Raised when a server name is already taken."""

    def __init__(self, name: str) -> None:
        """Describe which name is taken."""
        super().__init__(f"The server '{name}' already exists.")


class InvalidServerConfigError(ValueError):
    """Raised when a server is neither clearly local nor remote."""

    def __init__(self) -> None:
        """Describe the rule without the affected values."""
        super().__init__("A server needs either a command or a URL.")


class ServerStore:
    """Reads and changes the servers in the database."""

    def __init__(self, engine: Engine) -> None:
        """Use the database returned by open_database."""
        self._engine = engine

    def list_servers(self) -> list[Server]:
        """Return all servers by name without requiring the key."""
        with self._engine.connect() as connection:
            rows = connection.execute(
                select(StoredServer.name, Category.name, StoredServer.enabled)
                .join(Category, StoredServer.category_id == Category.id)
                .order_by(StoredServer.name)
            )
            return [
                Server(name, category, enabled)
                for name, category, enabled in rows
            ]

    def list_statuses(self) -> dict[str, ServerStatus]:
        """Return the status of each server by name.

        Only the stored values are checked, not the connection, so an
        enabled server with readable values counts as starting.
        """
        with self._engine.connect() as connection:
            rows = connection.execute(
                select(
                    StoredServer.name,
                    StoredServer.enabled,
                    *CONFIG_COLUMNS,
                )
                .join(
                    StoredServerConfig,
                    StoredServer.config_id == StoredServerConfig.id,
                )
                .order_by(StoredServer.name)
            ).all()

        statuses = {
            row.name: ServerStatus(ServerState.OFF)
            for row in rows
            if not row.enabled
        }
        enabled_rows = [row for row in rows if row.enabled]
        if enabled_rows:
            statuses |= _check_configs(enabled_rows)
        return statuses

    def get_config(self, name: str) -> ServerConfig:
        """Return the decrypted configuration of a server."""
        with self._engine.connect() as connection:
            row = connection.execute(
                select(*CONFIG_COLUMNS)
                .join(
                    StoredServer,
                    StoredServer.config_id == StoredServerConfig.id,
                )
                .where(StoredServer.name == name)
            ).one_or_none()
        if row is None:
            raise ServerNotFoundError(name)
        return _read_config(row, load_cipher())

    def create(
        self,
        name: str,
        config: ServerConfig,
        category: str = DEFAULT_CATEGORY,
    ) -> None:
        """Create an enabled server."""
        validate_name(name)
        _validate_config(config)
        config_values = encrypt_config(config)
        try:
            with self._engine.begin() as connection:
                # Writing first locks the database, so that the category
                # cannot disappear before the server refers to it.
                config_id = insert_config(connection, config_values)
                connection.execute(
                    insert(StoredServer).values(
                        name=name,
                        enabled=True,
                        category_id=_find_category_id(connection, category),
                        config_id=config_id,
                    )
                )
        except IntegrityError as error:
            raise DuplicateServerError(name) from error

    def update(
        self,
        name: str,
        *,
        new_name: str | None = None,
        category: str | None = None,
        config: ServerConfig | None = None,
    ) -> None:
        """Change only the given properties of a server.

        A configuration replaces the old one completely.
        """
        if new_name is None:
            new_name = name
        else:
            validate_name(new_name)
        config_values = None
        if config is not None:
            _validate_config(config)
            config_values = encrypt_config(config)

        try:
            with self._engine.begin() as connection:
                # Writing first locks the database. See create.
                row = connection.execute(
                    update(StoredServer)
                    .where(StoredServer.name == name)
                    .values(name=new_name)
                    .returning(StoredServer.id, StoredServer.config_id)
                ).one_or_none()
                if row is None:
                    raise ServerNotFoundError(name)
                if category is not None:
                    category_id = _find_category_id(connection, category)
                    connection.execute(
                        update(StoredServer)
                        .where(StoredServer.id == row.id)
                        .values(category_id=category_id)
                    )
                if config_values is not None:
                    update_config(connection, row.config_id, config_values)
        except IntegrityError as error:
            raise DuplicateServerError(new_name) from error

    def set_enabled(self, name: str, enabled: bool) -> None:
        """Switch a server on or off, which does not require the key."""
        with self._engine.begin() as connection:
            result = connection.execute(
                update(StoredServer)
                .where(StoredServer.name == name)
                .values(enabled=enabled)
            )
        if result.rowcount == 0:
            raise ServerNotFoundError(name)

    def delete(self, name: str) -> None:
        """Delete a server together with its credentials."""
        with self._engine.begin() as connection:
            config_id = connection.execute(
                delete(StoredServer)
                .where(StoredServer.name == name)
                .returning(StoredServer.config_id)
            ).scalar_one_or_none()
            if config_id is None:
                raise ServerNotFoundError(name)
            delete_config(connection, config_id)


def _check_configs(
    rows: Sequence[Row[*tuple[Any, ...]]],
) -> dict[str, ServerStatus]:
    # Returns the status of each enabled server. Loads the key only
    # once, because the key store may ask the user.
    try:
        cipher = load_cipher()
    except DecryptionError:
        error = ServerError.DECRYPTION_FAILED
    except KeyStoreUnavailableError:
        error = ServerError.KEY_STORE_UNAVAILABLE
    else:
        return {row.name: _check_config(row, cipher) for row in rows}
    return {row.name: ServerStatus(ServerState.ERROR, error) for row in rows}


def _check_config(row: Row[*tuple[Any, ...]], cipher: Cipher) -> ServerStatus:
    # Reports whether the values of one enabled server are readable.
    try:
        _read_config(row, cipher)
    except DecryptionError:
        return ServerStatus(ServerState.ERROR, ServerError.DECRYPTION_FAILED)
    return ServerStatus(ServerState.STARTING)


def _read_config(row: Row[*tuple[Any, ...]], cipher: Cipher) -> ServerConfig:
    # Returns the decrypted configuration. One that could not have been
    # saved like this is damaged.
    config = decrypt_config(row, cipher)
    try:
        _validate_config(config)
    except InvalidServerConfigError as error:
        raise DecryptionError from error
    return config


def _validate_config(config: ServerConfig) -> None:
    # Makes sure that exactly one of command and URL is set and filled.
    targets = [
        target for target in (config.command, config.url) if target is not None
    ]
    if len(targets) != 1 or not targets[0].strip():
        raise InvalidServerConfigError


def _find_category_id(connection: Connection, name: str) -> int:
    # Returns the ID to which a server refers.
    category_id = connection.execute(
        select(Category.id).where(Category.name == name)
    ).scalar_one_or_none()
    if category_id is None:
        raise CategoryNotFoundError(name)
    return category_id
