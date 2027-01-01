"""Naming rules shared by categories and servers."""

__all__ = ["MAX_NAME_LENGTH", "InvalidNameError", "validate_name"]

import re

MAX_NAME_LENGTH = 32

_NAME_PATTERN = re.compile(r"[a-z0-9-]+")


class InvalidNameError(ValueError):
    """Raised when a name breaks the naming rules."""


def validate_name(name: str) -> None:
    """Raise InvalidNameError with the reason if the name is invalid."""
    if not name:
        raise InvalidNameError("The name must not be empty.")
    if len(name) > MAX_NAME_LENGTH:
        raise InvalidNameError(
            f"The name must not be longer than {MAX_NAME_LENGTH} characters."
        )
    if _NAME_PATTERN.fullmatch(name) is None:
        raise InvalidNameError(
            "The name must contain only lowercase letters (a-z), digits, "
            "and hyphens."
        )
