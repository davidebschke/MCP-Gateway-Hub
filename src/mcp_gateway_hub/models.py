"""Database tables of the hub."""

__all__ = [
    "DEFAULT_CATEGORY",
    "Base",
    "Category",
    "StoredServer",
    "StoredServerConfig",
]

from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from mcp_gateway_hub.names import MAX_NAME_LENGTH

DEFAULT_CATEGORY = "general"


class Base(DeclarativeBase):
    """Base class of all database tables."""


class Category(Base):
    """A named group of MCP servers."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(MAX_NAME_LENGTH), unique=True)


class StoredServerConfig(Base):
    """A server configuration as stored, with encrypted secrets."""

    __tablename__ = "server_configs"
    # Never give the ID of a deleted configuration to a new one.
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    command: Mapped[str | None]
    # Encrypted.
    url: Mapped[str | None]
    # The whole list as one encrypted JSON text.
    arguments: Mapped[str]
    # Readable names with encrypted values.
    variables: Mapped[dict[str, str]] = mapped_column(JSON)
    headers: Mapped[dict[str, str]] = mapped_column(JSON)


class StoredServer(Base):
    """An MCP server with its category and configuration."""

    __tablename__ = "servers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(MAX_NAME_LENGTH), unique=True)
    enabled: Mapped[bool]
    category_id: Mapped[int] = mapped_column(ForeignKey(Category.id))
    config_id: Mapped[int] = mapped_column(
        ForeignKey(StoredServerConfig.id), unique=True
    )
