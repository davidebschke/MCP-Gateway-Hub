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
from filelock import FileLock
from keyring.backends import null

from mcp_gateway_hub.database import default_data_directory

_KEY_SERVICE = "mcp-gateway-hub"
_KEY_USERNAME = "encryption-key"
_LOCK_FILE_NAME = "encryption-key.lock"
_LOCK_TIMEOUT_SECONDS = 60
# Python strings can contain lone surrogates, for example from JSON. The
# error for them would contain the secret, so they are let through.
_ENCODING_ERRORS = "surrogatepass"


class KeyStoreUnavailableError(RuntimeError):
    """Raised when the key cannot be read from or saved to the store."""


class DecryptionError(ValueError):
    """Raised when stored values are damaged or need another key."""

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
        data = text.encode(errors=_ENCODING_ERRORS)
        return self._fernet.encrypt(data).decode("ascii")

    def decrypt(self, token: str) -> str:
        """Return the original text of an encrypted text."""
        try:
            data = self._fernet.decrypt(token)
        except InvalidToken as error:
            raise DecryptionError from error
        return data.decode(errors=_ENCODING_ERRORS)


def load_cipher() -> Cipher:
    """Return a cipher with the existing key.

    Without a usable key, nothing that was encrypted earlier can be
    read, so DecryptionError is raised.
    """
    cipher = _read_cipher()
    if cipher is None:
        raise DecryptionError
    return cipher


def load_or_create_cipher() -> Cipher:
    """Return a cipher and create the key if there is no usable one."""
    cipher = _read_cipher()
    if cipher is not None:
        return cipher

    try:
        data_directory = default_data_directory()
        data_directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        # All hubs of the user share one key. Without the lock, two of
        # them could each create one, and the first would be lost.
        with FileLock(
            data_directory / _LOCK_FILE_NAME, timeout=_LOCK_TIMEOUT_SECONDS
        ):
            return _read_cipher() or _create_cipher()
    except OSError as error:
        raise KeyStoreUnavailableError(
            "The encryption key cannot be created."
        ) from error


def _read_cipher() -> Cipher | None:
    # Returns None if there is no key or if it is damaged. A damaged key
    # cannot decrypt anything, so it is as good as lost.
    key = _read_key()
    if key is None:
        return None
    try:
        return Cipher(key)
    except ValueError:
        return None


def _create_cipher() -> Cipher:
    # Saves a new random key. The caller must hold the lock.
    key = Fernet.generate_key().decode("ascii")
    _save_key(key)
    return Cipher(key)


def _read_key() -> str | None:
    # Returns None only if the key store works but contains no key.
    message = "The encryption key cannot be read from the key store."
    try:
        # The null backend stores nothing, so the key is not lost.
        if isinstance(keyring.get_keyring(), null.Keyring):
            raise KeyStoreUnavailableError(message)
        return keyring.get_password(_KEY_SERVICE, _KEY_USERNAME)
    except KeyStoreUnavailableError:
        raise
    # Backends also raise errors that are not a KeyringError.
    except Exception as error:
        raise KeyStoreUnavailableError(message) from error


def _save_key(key: str) -> None:
    # Saves the key and makes sure that the key store really kept it.
    message = "The encryption key cannot be saved to the key store."
    try:
        keyring.set_password(_KEY_SERVICE, _KEY_USERNAME, key)
    except Exception as error:
        raise KeyStoreUnavailableError(message) from error
    # A backend could discard the key without an error.
    if _read_key() != key:
        raise KeyStoreUnavailableError(message)
