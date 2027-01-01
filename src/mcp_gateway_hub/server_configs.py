"""Encrypted storage of server configurations."""

__all__ = [
    "CONFIG_COLUMNS",
    "ServerConfig",
    "ServerConfigNotFoundError",
    "ServerConfigStore",
    "decrypt_config",
    "delete_config",
    "encrypt_config",
    "insert_config",
    "update_config",
]

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import (
    Connection,
    Engine,
    LargeBinary,
    Row,
    cast,
    delete,
    insert,
    select,
    update,
)

from mcp_gateway_hub.encryption import (
    Cipher,
    DecryptionError,
    load_cipher,
    load_or_create_cipher,
)
from mcp_gateway_hub.models import StoredServerConfig

# The columns for decrypt_config as raw bytes. As texts, a single
# damaged one would make reading all rows fail.
CONFIG_COLUMNS: tuple[Any, ...] = tuple(
    cast(column, LargeBinary).label(column.key)
    for column in (
        StoredServerConfig.command,
        StoredServerConfig.url,
        StoredServerConfig.arguments,
        StoredServerConfig.variables,
        StoredServerConfig.headers,
    )
)


@dataclass(frozen=True)
class ServerConfig:
    """Describes how to start or reach an MCP server.

    Everything except the command is secret and therefore missing from
    the repr, so that it does not end up in logs.
    """

    command: str | None = None
    url: str | None = field(default=None, repr=False)
    arguments: tuple[str, ...] = field(default=(), repr=False)
    variables: Mapping[str, str] = field(default_factory=dict, repr=False)
    headers: Mapping[str, str] = field(default_factory=dict, repr=False)


class ServerConfigNotFoundError(LookupError):
    """Raised when a server configuration does not exist."""

    def __init__(self, config_id: int) -> None:
        """Describe which configuration is missing."""
        super().__init__(
            f"The server configuration {config_id} does not exist."
        )


class ServerConfigStore:
    """Reads and changes the server configurations in the database."""

    def __init__(self, engine: Engine) -> None:
        """Use the database returned by open_database."""
        self._engine = engine

    def create(self, config: ServerConfig) -> int:
        """Save a configuration and return its ID."""
        values = encrypt_config(config)
        with self._engine.begin() as connection:
            return insert_config(connection, values)

    def get(self, config_id: int) -> ServerConfig:
        """Return a decrypted configuration."""
        with self._engine.connect() as connection:
            row = connection.execute(
                select(*CONFIG_COLUMNS).where(
                    StoredServerConfig.id == config_id
                )
            ).one_or_none()
        if row is None:
            raise ServerConfigNotFoundError(config_id)
        return decrypt_config(row, load_cipher())

    def replace(self, config_id: int, config: ServerConfig) -> None:
        """Replace all values of an existing configuration."""
        values = encrypt_config(config)
        with self._engine.begin() as connection:
            update_config(connection, config_id, values)

    def delete(self, config_id: int) -> None:
        """Delete a configuration, which does not require the key."""
        with self._engine.begin() as connection:
            delete_config(connection, config_id)


def insert_config(connection: Connection, values: Mapping[str, Any]) -> int:
    """Insert values from encrypt_config and return the new ID."""
    return connection.execute(
        insert(StoredServerConfig)
        .values(values)
        .returning(StoredServerConfig.id)
    ).scalar_one()


def update_config(
    connection: Connection, config_id: int, values: Mapping[str, Any]
) -> None:
    """Replace a configuration with values from encrypt_config."""
    result = connection.execute(
        update(StoredServerConfig)
        .where(StoredServerConfig.id == config_id)
        .values(values)
    )
    if result.rowcount == 0:
        raise ServerConfigNotFoundError(config_id)


def delete_config(connection: Connection, config_id: int) -> None:
    """Delete a configuration, which does not require the key."""
    result = connection.execute(
        delete(StoredServerConfig).where(StoredServerConfig.id == config_id)
    )
    if result.rowcount == 0:
        raise ServerConfigNotFoundError(config_id)


def encrypt_config(config: ServerConfig) -> dict[str, Any]:
    """Return the column values for a configuration.

    Only the command and the names of variables and headers stay
    readable. The key store may wait for the user, so call this before
    the database is locked.
    """
    cipher = load_or_create_cipher()
    return {
        "command": config.command,
        "url": None if config.url is None else cipher.encrypt(config.url),
        "arguments": cipher.encrypt(json.dumps(config.arguments)),
        "variables": json.dumps(_encrypt_values(config.variables, cipher)),
        "headers": json.dumps(_encrypt_values(config.headers, cipher)),
    }


def decrypt_config(row: Row[*tuple[Any, ...]], cipher: Cipher) -> ServerConfig:
    """Return the configuration from a row with CONFIG_COLUMNS.

    The key store may wait for the user, so load the cipher after the
    database connection is closed.
    """
    try:
        return ServerConfig(
            command=None if row.command is None else row.command.decode(),
            url=None if row.url is None else cipher.decrypt(row.url.decode()),
            arguments=tuple(
                json.loads(cipher.decrypt(row.arguments.decode()))
            ),
            variables=_decrypt_values(
                json.loads(row.variables.decode()), cipher
            ),
            headers=_decrypt_values(json.loads(row.headers.decode()), cipher),
        )
    # Damaged values can be invalid text or JSON, have the wrong type,
    # or be nested too deeply.
    except (
        AttributeError,
        RecursionError,
        TypeError,
        ValueError,
    ) as error:
        raise DecryptionError from error


def _encrypt_values(
    values: Mapping[str, str], cipher: Cipher
) -> dict[str, str]:
    # Encrypts the values and keeps the names.
    return {name: cipher.encrypt(value) for name, value in values.items()}


def _decrypt_values(
    tokens: Mapping[str, str], cipher: Cipher
) -> dict[str, str]:
    # Reverses _encrypt_values.
    return {name: cipher.decrypt(token) for name, token in tokens.items()}
