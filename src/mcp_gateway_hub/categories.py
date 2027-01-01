"""Persistent storage of categories."""

__all__ = [
    "CategoryInUseError",
    "CategoryNotFoundError",
    "CategoryStore",
    "DuplicateCategoryError",
    "ProtectedCategoryError",
]

from sqlalchemy import Engine, delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from mcp_gateway_hub.models import DEFAULT_CATEGORY, Category
from mcp_gateway_hub.names import validate_name


class CategoryInUseError(ValueError):
    """Raised when a category with servers would be deleted."""

    def __init__(self, name: str) -> None:
        """Describe which category still contains servers."""
        super().__init__(f"The category '{name}' still contains servers.")


class CategoryNotFoundError(LookupError):
    """Raised when a category does not exist."""

    def __init__(self, name: str) -> None:
        """Describe which category is missing."""
        super().__init__(f"The category '{name}' does not exist.")


class DuplicateCategoryError(ValueError):
    """Raised when a category name is already taken."""

    def __init__(self, name: str) -> None:
        """Describe which name is taken."""
        super().__init__(f"The category '{name}' already exists.")


class ProtectedCategoryError(ValueError):
    """Raised when the default category would be changed."""

    def __init__(self) -> None:
        """Describe which category is protected."""
        super().__init__(
            f"The category '{DEFAULT_CATEGORY}' cannot be renamed or deleted."
        )


class CategoryStore:
    """Reads and changes the categories in the database."""

    def __init__(self, engine: Engine) -> None:
        """Use the database returned by open_database."""
        self._engine = engine

    def list_names(self) -> list[str]:
        """Return the names of all categories in alphabetical order."""
        with self._engine.connect() as connection:
            names = connection.scalars(
                select(Category.name).order_by(Category.name)
            )
            return list(names)

    def create(self, name: str) -> None:
        """Create a category."""
        validate_name(name)
        try:
            with self._engine.begin() as connection:
                connection.execute(insert(Category).values(name=name))
        except IntegrityError as error:
            raise DuplicateCategoryError(name) from error

    def rename(self, name: str, new_name: str) -> None:
        """Rename a category other than the default category."""
        if name == DEFAULT_CATEGORY:
            raise ProtectedCategoryError
        validate_name(new_name)
        try:
            with self._engine.begin() as connection:
                result = connection.execute(
                    update(Category)
                    .where(Category.name == name)
                    .values(name=new_name)
                )
        except IntegrityError as error:
            raise DuplicateCategoryError(new_name) from error
        if result.rowcount == 0:
            raise CategoryNotFoundError(name)

    def delete(self, name: str) -> None:
        """Delete an empty category other than the default category."""
        if name == DEFAULT_CATEGORY:
            raise ProtectedCategoryError
        try:
            with self._engine.begin() as connection:
                result = connection.execute(
                    delete(Category).where(Category.name == name)
                )
        except IntegrityError as error:
            raise CategoryInUseError(name) from error
        if result.rowcount == 0:
            raise CategoryNotFoundError(name)
