"""Encryption with a key from the key store of the operating system."""

__all__ = [
    "Cipher",
    "DecryptionError",
    "KeyStoreUnavailableError",
    "load_cipher",
    "load_or_create_cipher",
]

import keyring
from cryptography.fernet import Fernet, InvalidToken

_KEY_SERVICE = "mcp-gateway-hub"
_KEY_USERNAME = "encryption-key"


class KeyStoreUnavailableError(RuntimeError):
    """Raised when the key cannot be read from or saved to the store."""


class DecryptionError(ValueError):
    """Raised when stored values do not match the current key."""

    def __init__(self) -> None:
        """Describe the error without the affected value."""
        super().__init__("The stored values cannot be decrypted.")


class Cipher:
    """Encrypts and decrypts texts with one key."""

    def __init__(self, key: str) -> None:
        """Use a key created by Fernet."""
        self._fernet = Fernet(key)

    def encrypt(self, text: str) -> str:
        """Return the encrypted text."""
        return self._fernet.encrypt(text.encode()).decode("ascii")

    def decrypt(self, token: str) -> str:
        """Return the original text of an encrypted text."""
        try:
            return self._fernet.decrypt(token).decode()
        except InvalidToken as error:
            raise DecryptionError from error


def load_cipher() -> Cipher:
    """Return a cipher with the existing key.

    Without a key, nothing that was encrypted earlier can be read, so
    DecryptionError is raised.
    """
    key = _read_key()
    if key is None:
        raise DecryptionError
    return _build_cipher(key)


def load_or_create_cipher() -> Cipher:
    """Return a cipher and create the key if there is none yet.

    The caller must prevent concurrent calls. Otherwise, one of two new
    keys is lost together with everything encrypted with it.
    """
    key = _read_key()
    if key is None:
        key = Fernet.generate_key().decode("ascii")
        _save_key(key)
    return _build_cipher(key)


def _build_cipher(key: str) -> Cipher:
    # Reports a damaged key like a key that cannot be read.
    try:
        return Cipher(key)
    except ValueError as error:
        raise KeyStoreUnavailableError(
            "The encryption key in the key store is damaged."
        ) from error


def _read_key() -> str | None:
    # Returns None only if the key store works but contains no key.
    try:
        return keyring.get_password(_KEY_SERVICE, _KEY_USERNAME)
    # Backends also raise errors that are not a KeyringError.
    except Exception as error:
        raise KeyStoreUnavailableError(
            "The encryption key cannot be read from the key store."
        ) from error


def _save_key(key: str) -> None:
    # Saves the key and makes sure that the key store really kept it.
    message = "The encryption key cannot be saved to the key store."
    try:
        keyring.set_password(_KEY_SERVICE, _KEY_USERNAME, key)
    except Exception as error:
        raise KeyStoreUnavailableError(message) from error
    # The null backend discards passwords without an error.
    if _read_key() != key:
        raise KeyStoreUnavailableError(message)
