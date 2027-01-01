import keyring
import pytest
from keyring.backend import KeyringBackend


class MemoryKeyring(KeyringBackend):
    priority = 1  # type: ignore[assignment]

    def __init__(self):
        super().__init__()
        self.passwords = {}

    def get_password(self, service, username):
        return self.passwords.get((service, username))

    def set_password(self, service, username, password):
        self.passwords[service, username] = password

    def delete_password(self, service, username):
        del self.passwords[service, username]


@pytest.fixture(autouse=True)
def memory_keyring():
    # Applies to all tests and is never undone, so that no test touches
    # the real key store of the person who runs them.
    memory_keyring = MemoryKeyring()
    keyring.set_keyring(memory_keyring)
    return memory_keyring
