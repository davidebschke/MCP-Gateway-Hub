"""Location and setup of the SQLite database."""

__all__ = ["default_database_path", "open_database"]

from pathlib import Path

from platformdirs import user_data_path
from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.dialects.sqlite import insert

from mcp_gateway_hub.models import DEFAULT_CATEGORY, Base, Category

_APP_NAME = "mcp-gateway-hub"
_DATABASE_FILE_NAME = "hub.db"


def default_database_path() -> Path:
    """Return the database path in the data directory of the user."""
    data_directory = user_data_path(_APP_NAME, appauthor=False)
    return data_directory / _DATABASE_FILE_NAME


def open_database(path: Path | None = None) -> Engine:
    """Open the database and create whatever is missing.

    Without a path, the database in the data directory of the user is
    used. The default category exists afterwards.
    """
    if path is None:
        path = default_database_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # SQLite would create the file readable for other accounts.
    path.touch(mode=0o600)

    engine = create_engine(URL.create("sqlite", database=str(path)))
    with engine.begin() as connection:
        # Take the write lock first, so that two hubs that start at the
        # same time do not both create the tables.
        connection.exec_driver_sql("BEGIN IMMEDIATE")
        Base.metadata.create_all(connection)
        connection.execute(
            insert(Category)
            .values(name=DEFAULT_CATEGORY)
            .on_conflict_do_nothing()
        )
    return engine
