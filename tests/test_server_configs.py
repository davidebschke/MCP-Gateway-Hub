from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import keyring
import pytest
from keyring.backends import fail, null
from keyring.errors import KeyringLocked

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

    memory_keyring.passwords.clear()
    monkeypatch.setattr(memory_keyring, "set_password", raise_os_error)


def remove_backend(memory_keyring, monkeypatch):
    keyring.set_keyring(fail.Keyring())


def discard_passwords(memory_keyring, monkeypatch):
    keyring.set_keyring(null.Keyring())


def damage_key(memory_keyring, monkeypatch):
    for entry in memory_keyring.passwords:
        memory_keyring.passwords[entry] = "damaged"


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
        damage_key,
    ],
)
def test_nothing_is_saved_without_key_store(
    store, database_path, memory_keyring, monkeypatch, break_key_store
):
    config_id = store.create(ServerConfig(command="uvx"))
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


def test_lost_key_is_reported_when_reading(store, memory_keyring):
    config_id = store.create(FULL_CONFIG)
    memory_keyring.passwords.clear()

    with pytest.raises(DecryptionError):
        store.get(config_id)

    # Saving creates a new key, which does not fit the old values.
    new_id = store.create(FULL_CONFIG)
    assert store.get(new_id) == FULL_CONFIG
    with pytest.raises(DecryptionError):
        store.get(config_id)


def test_concurrent_first_saves_share_one_key(tmp_path, memory_keyring):
    saver_count = 4
    barrier = Barrier(saver_count)

    def save(path):
        engine = open_database(path)
        barrier.wait()
        config_id = ServerConfigStore(engine).create(FULL_CONFIG)
        engine.dispose()
        return config_id

    with ThreadPoolExecutor(saver_count) as executor:
        for attempt in range(10):
            memory_keyring.passwords.clear()
            path = tmp_path / f"{attempt}.db"
            config_ids = list(executor.map(save, [path] * saver_count))

            engine = open_database(path)
            store = ServerConfigStore(engine)
            configs = [store.get(config_id) for config_id in config_ids]
            engine.dispose()
            assert configs == [FULL_CONFIG] * saver_count


def test_repr_contains_no_secrets():
    text = repr(FULL_CONFIG)

    assert "npx" in text
    assert TOKEN not in text
    assert "host.example" not in text
