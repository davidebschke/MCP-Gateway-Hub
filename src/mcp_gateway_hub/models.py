"""Database tables of the hub."""

__all__ = ["DEFAULT_CATEGORY", "Base", "Category"]

from sqlalchemy import String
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
