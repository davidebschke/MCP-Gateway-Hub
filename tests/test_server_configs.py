import re
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import keyring
import pytest
from keyring.backends import fail, null
from keyring.errors import KeyringLocked

from mcp_gateway_hub.categories import CategoryStore
from mcp_gateway_hub.database import open_database
from mcp_gateway_hub.encryption import (
    DecryptionError,
    KeyStoreUnavailableError,
)
from mcp_gateway_hub.server_configs import (
    ServerConfig,
    ServerConfigNotFoundError,
    ServerConfigStore,
)

TOKEN = "s3cret-t0ken"
FULL_CONFIG = ServerConfig(
    command="npx",
    url=f"https://host.example/s/{TOKEN}/mcp?key={TOKEN}",
    arguments=("--token", TOKEN, "büro"),
    variables={"API_KEY": TOKEN, "EMPTY": ""},
    headers={"Authorization": f"Bearer {TOKEN}"},
)


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "hub.db"


@pytest.fixture
def store(database_path):
    engine = open_database(database_path)
    yield ServerConfigStore(engine)
    engine.dispose()


def break_reading(memory_keyring, monkeypatch):
    def raise_locked(*args):
        raise KeyringLocked

    monkeypatch.setattr(memory_keyring, "get_password", raise_locked)


def break_saving(memory_keyring, monkeypatch):
    # The Windows backend raises errors that are not a KeyringError.
    def raise_os_error(*args):
        raise OSError

    monkeypatch.setattr(memory_keyring, "set_password", raise_os_error)


def remove_backend(memory_keyring, monkeypatch):
    keyring.set_keyring(fail.Keyring())


def discard_passwords(memory_keyring, monkeypatch):
    keyring.set_keyring(null.Keyring())


@pytest.mark.parametrize(
    "config",
    [
        ServerConfig(url=f"https://host.example/{TOKEN}"),
        ServerConfig(command="npx", arguments=("--token", TOKEN)),
        ServerConfig(command="npx", variables={"API_KEY": TOKEN}),
        ServerConfig(url="https://a", headers={"Authorization": TOKEN}),
    ],
    ids=["url", "argument", "variable", "header"],
)
def test_token_is_not_in_database_file(store, database_path, config):
    config_id = store.create(config)
    assert TOKEN.encode() not in database_path.read_bytes()

    store.replace(config_id, config)
    assert TOKEN.encode() not in database_path.read_bytes()
    assert store.get(config_id) == config


def test_only_command_and_names_are_readable(store, database_path):
    store.create(FULL_CONFIG)

    content = database_path.read_bytes()

    for readable in (b"npx", b"API_KEY", b"EMPTY", b"Authorization"):
        assert readable in content
    for secret in (b"host.example", b"--token", b"Bearer"):
        assert secret not in content


def test_key_is_only_in_key_store(store, database_path, memory_keyring):
    store.create(FULL_CONFIG)
    store.create(FULL_CONFIG)

    (key,) = memory_keyring.passwords.values()

    assert key.encode() not in database_path.read_bytes()


def test_config_survives_reopening(store, database_path):
    config_id = store.create(FULL_CONFIG)

    engine = open_database(database_path)
    config = ServerConfigStore(engine).get(config_id)
    engine.dispose()

    assert config == FULL_CONFIG


def test_config_can_be_replaced_and_deleted(store):
    config_id = store.create(FULL_CONFIG)
    other_id = store.create(FULL_CONFIG)
    new_config = ServerConfig(command="uvx")

    store.replace(config_id, new_config)
    assert store.get(config_id) == new_config

    store.delete(config_id)
    with pytest.raises(ServerConfigNotFoundError):
        store.get(config_id)
    assert store.get(other_id) == FULL_CONFIG


def test_unknown_config_is_reported(store):
    with pytest.raises(ServerConfigNotFoundError, match="7"):
        store.get(7)
    with pytest.raises(ServerConfigNotFoundError, match="7"):
        store.replace(7, FULL_CONFIG)
    with pytest.raises(ServerConfigNotFoundError, match="7"):
        store.delete(7)


@pytest.mark.parametrize(
    "break_key_store",
    [
        break_reading,
        break_saving,
        remove_backend,
        discard_passwords,
    ],
)
def test_nothing_is_saved_without_key_store(
    store, database_path, memory_keyring, monkeypatch, break_key_store
):
    config_id = store.create(ServerConfig(command="uvx"))
    memory_keyring.passwords.clear()
    content = database_path.read_bytes()
    break_key_store(memory_keyring, monkeypatch)

    with pytest.raises(KeyStoreUnavailableError) as create_error:
        store.create(FULL_CONFIG)
    with pytest.raises(KeyStoreUnavailableError):
        store.replace(config_id, FULL_CONFIG)

    assert TOKEN not in str(create_error.value)
    assert database_path.read_bytes() == content


def test_unavailable_key_store_is_reported_when_reading(
    store, memory_keyring, monkeypatch
):
    config_id = store.create(FULL_CONFIG)
    break_reading(memory_keyring, monkeypatch)

    with pytest.raises(KeyStoreUnavailableError):
        store.get(config_id)


@pytest.mark.parametrize("damaged_key", [None, "damaged"])
def test_lost_key_is_reported_and_replaced(store, memory_keyring, damaged_key):
    config_id = store.create(FULL_CONFIG)
    (entry,) = memory_keyring.passwords
    memory_keyring.passwords[entry] = damaged_key

    with pytest.raises(DecryptionError):
        store.get(config_id)

    # Saving creates a new key, which does not fit the old values.
    new_id = store.create(FULL_CONFIG)
    assert store.get(new_id) == FULL_CONFIG
    with pytest.raises(DecryptionError):
        store.get(config_id)
    store.replace(config_id, FULL_CONFIG)
    assert store.get(config_id) == FULL_CONFIG


def test_deleted_and_replaced_values_leave_database_file(store, database_path):
    fernet_prefix = b"gAAAAA"
    replaced_id = store.create(ServerConfig(headers={"Old": TOKEN}))
    (old_token,) = re.findall(rb'"Old": "([^"]+)"', database_path.read_bytes())
    store.replace(replaced_id, ServerConfig(command="uvx"))
    assert old_token not in database_path.read_bytes()

    store.delete(replaced_id)
    assert fernet_prefix not in database_path.read_bytes()


def test_deleted_id_is_not_reused(store):
    deleted_id = store.create(FULL_CONFIG)
    store.delete(deleted_id)

    assert store.create(FULL_CONFIG) != deleted_id


def test_lone_surrogate_is_preserved(store):
    config = ServerConfig(
        url=f"https://{TOKEN}/\ud800", headers={"Key": "\udfff"}
    )

    assert store.get(store.create(config)) == config


def test_database_is_writable_while_key_store_waits(
    store, database_path, memory_keyring, monkeypatch
):
    engine = open_database(database_path)
    categories = CategoryStore(engine)
    read_password = memory_keyring.get_password
    names = iter(["during-create", "during-replace"])

    def write_and_read(*args):
        categories.create(next(names))
        return read_password(*args)

    config_id = store.create(FULL_CONFIG)
    monkeypatch.setattr(memory_keyring, "get_password", write_and_read)
    store.create(FULL_CONFIG)
    store.replace(config_id, FULL_CONFIG)

    assert categories.list_names() == [
        "during-create",
        "during-replace",
        "general",
    ]
    engine.dispose()


@pytest.mark.parametrize("database_count", [1, 4])
def test_concurrent_first_saves_share_one_key(
    tmp_path, memory_keyring, monkeypatch, database_count
):
    saver_count = 4
    barrier = Barrier(saver_count)
    set_password = memory_keyring.set_password

    # Gives the other savers time to find no key yet.
    def set_password_slowly(*args):
        time.sleep(0.02)
        set_password(*args)

    monkeypatch.setattr(memory_keyring, "set_password", set_password_slowly)

    def save(path):
        engine = open_database(path)
        barrier.wait()
        config_id = ServerConfigStore(engine).create(FULL_CONFIG)
        engine.dispose()
        return config_id

    def load(path, config_id):
        engine = open_database(path)
        config = ServerConfigStore(engine).get(config_id)
        engine.dispose()
        return config

    with ThreadPoolExecutor(saver_count) as executor:
        for attempt in range(10):
            memory_keyring.passwords.clear()
            paths = [
                tmp_path / f"{attempt}-{saver % database_count}.db"
                for saver in range(saver_count)
            ]
            config_ids = list(executor.map(save, paths))

            configs = list(map(load, paths, config_ids))
            assert configs == [FULL_CONFIG] * saver_count


def test_repr_contains_no_secrets():
    text = repr(FULL_CONFIG)

    assert "npx" in text
    assert TOKEN not in text
    assert "host.example" not in text
