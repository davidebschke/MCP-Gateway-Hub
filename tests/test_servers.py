import keyring
import pytest
from keyring.backends import null
from sqlalchemy import func, select, text, update

from mcp_gateway_hub.categories import (
    CategoryInUseError,
    CategoryNotFoundError,
    CategoryStore,
)
from mcp_gateway_hub.database import open_database
from mcp_gateway_hub.encryption import (
    DecryptionError,
    KeyStoreUnavailableError,
)
from mcp_gateway_hub.models import StoredServerConfig
from mcp_gateway_hub.names import InvalidNameError
from mcp_gateway_hub.server_configs import ServerConfig
from mcp_gateway_hub.servers import (
    DuplicateServerError,
    InvalidServerConfigError,
    Server,
    ServerNotFoundError,
    ServerStore,
)
from mcp_gateway_hub.statuses import ServerError, ServerState, ServerStatus

TOKEN = "s3cret-t0ken"
LOCAL_CONFIG = ServerConfig(
    command="npx",
    arguments=("--token", TOKEN),
    variables={"API_KEY": TOKEN},
)
REMOTE_CONFIG = ServerConfig(
    url=f"https://host.example/{TOKEN}/mcp",
    headers={"Authorization": f"Bearer {TOKEN}"},
)

STARTING = ServerStatus(ServerState.STARTING)
OFF = ServerStatus(ServerState.OFF)
DECRYPTION_FAILED = ServerStatus(
    ServerState.ERROR, ServerError.DECRYPTION_FAILED
)
KEY_STORE_UNAVAILABLE = ServerStatus(
    ServerState.ERROR, ServerError.KEY_STORE_UNAVAILABLE
)


@pytest.fixture
def database_path(tmp_path):
    return tmp_path / "hub.db"


@pytest.fixture
def engine(database_path):
    engine = open_database(database_path)
    yield engine
    engine.dispose()


@pytest.fixture
def store(engine):
    return ServerStore(engine)


@pytest.fixture
def categories(engine):
    return CategoryStore(engine)


def count_configs(engine):
    with engine.connect() as connection:
        return connection.scalar(
            select(func.count()).select_from(StoredServerConfig)
        )


def test_new_database_contains_no_servers(store):
    assert store.list_servers() == []


@pytest.mark.parametrize(
    ("config", "new_config"),
    [(LOCAL_CONFIG, REMOTE_CONFIG), (REMOTE_CONFIG, LOCAL_CONFIG)],
    ids=["local", "remote"],
)
def test_server_can_be_created_changed_disabled_and_deleted(
    engine, store, categories, config, new_config
):
    categories.create("dev")

    store.create("files", config)
    assert store.list_servers() == [Server("files", "general", True)]
    assert store.get_config("files") == config

    store.update("files", new_name="docs", category="dev", config=new_config)
    assert store.list_servers() == [Server("docs", "dev", True)]
    assert store.get_config("docs") == new_config

    store.set_enabled("docs", False)
    assert store.list_servers() == [Server("docs", "dev", False)]
    store.set_enabled("docs", True)
    assert store.list_servers() == [Server("docs", "dev", True)]

    store.delete("docs")
    assert store.list_servers() == []
    assert count_configs(engine) == 0


def test_update_keeps_everything_that_is_not_given(store, categories):
    categories.create("dev")
    store.create("files", LOCAL_CONFIG, "dev")
    store.create("other", REMOTE_CONFIG)
    store.set_enabled("files", False)

    store.update("files")
    assert store.list_servers()[0] == Server("files", "dev", False)
    store.update("files", new_name="docs")
    assert store.list_servers()[0] == Server("docs", "dev", False)
    store.update("docs", category="general")
    assert store.list_servers()[0] == Server("docs", "general", False)
    assert store.get_config("docs") == LOCAL_CONFIG

    store.update("docs", config=REMOTE_CONFIG)
    assert store.list_servers() == [
        Server("docs", "general", False),
        Server("other", "general", True),
    ]


def test_servers_survive_reopening(store, categories, database_path):
    categories.create("dev")
    store.create("files", LOCAL_CONFIG, "dev")
    store.set_enabled("files", False)

    engine = open_database(database_path)
    reopened_store = ServerStore(engine)
    servers = reopened_store.list_servers()
    config = reopened_store.get_config("files")
    engine.dispose()

    assert servers == [Server("files", "dev", False)]
    assert config == LOCAL_CONFIG


@pytest.mark.parametrize("name", ["", "My_Server", "a" * 33])
def test_invalid_name_changes_nothing(engine, store, name):
    store.create("files", LOCAL_CONFIG)

    with pytest.raises(InvalidNameError):
        store.create(name, REMOTE_CONFIG)
    with pytest.raises(InvalidNameError):
        store.update("files", new_name=name, config=REMOTE_CONFIG)

    assert store.list_servers() == [Server("files", "general", True)]
    assert store.get_config("files") == LOCAL_CONFIG
    assert count_configs(engine) == 1


def test_duplicate_name_changes_nothing(engine, store, categories):
    categories.create("dev")
    store.create("files", LOCAL_CONFIG)
    store.create("other", REMOTE_CONFIG)

    with pytest.raises(DuplicateServerError, match="files"):
        store.create("files", REMOTE_CONFIG, "dev")
    with pytest.raises(DuplicateServerError, match="files"):
        store.update(
            "other", new_name="files", category="dev", config=LOCAL_CONFIG
        )

    assert store.list_servers() == [
        Server("files", "general", True),
        Server("other", "general", True),
    ]
    assert store.get_config("files") == LOCAL_CONFIG
    assert store.get_config("other") == REMOTE_CONFIG
    assert count_configs(engine) == 2


def test_unknown_category_changes_nothing(engine, store):
    store.create("files", LOCAL_CONFIG)

    with pytest.raises(CategoryNotFoundError, match="missing"):
        store.create("other", REMOTE_CONFIG, "missing")
    with pytest.raises(CategoryNotFoundError, match="missing"):
        store.update(
            "files", new_name="docs", category="missing", config=REMOTE_CONFIG
        )

    assert store.list_servers() == [Server("files", "general", True)]
    assert store.get_config("files") == LOCAL_CONFIG
    assert count_configs(engine) == 1


@pytest.mark.parametrize(
    "config",
    [
        ServerConfig(),
        ServerConfig(command=" "),
        ServerConfig(url=""),
        ServerConfig(command="npx", url=f"https://host.example/{TOKEN}"),
        ServerConfig(command="", url=f"https://host.example/{TOKEN}"),
    ],
    ids=["neither", "blank-command", "empty-url", "both", "empty-and-url"],
)
def test_server_needs_either_command_or_url(engine, store, config):
    store.create("files", LOCAL_CONFIG)

    with pytest.raises(InvalidServerConfigError) as create_error:
        store.create("other", config)
    with pytest.raises(InvalidServerConfigError):
        store.update("files", config=config)

    assert TOKEN not in str(create_error.value)
    assert store.get_config("files") == LOCAL_CONFIG
    assert count_configs(engine) == 1


def test_unknown_server_is_reported(store):
    with pytest.raises(ServerNotFoundError, match="missing"):
        store.get_config("missing")
    with pytest.raises(ServerNotFoundError, match="missing"):
        store.update("missing", new_name="other")
    with pytest.raises(ServerNotFoundError, match="missing"):
        store.set_enabled("missing", False)
    with pytest.raises(ServerNotFoundError, match="missing"):
        store.delete("missing")


def test_category_with_servers_cannot_be_deleted(store, categories):
    categories.create("dev")
    store.create("files", LOCAL_CONFIG, "dev")
    store.set_enabled("files", False)

    with pytest.raises(CategoryInUseError, match="dev"):
        categories.delete("dev")
    assert categories.list_names() == ["dev", "general"]
    assert store.list_servers() == [Server("files", "dev", False)]

    store.delete("files")
    categories.delete("dev")
    assert categories.list_names() == ["general"]


def test_servers_stay_in_renamed_category(store, categories):
    categories.create("dev")
    store.create("files", LOCAL_CONFIG, "dev")

    categories.rename("dev", "office")

    assert store.list_servers() == [Server("files", "office", True)]


def test_credentials_are_encrypted_and_leave_file_on_delete(
    store, database_path
):
    fernet_prefix = b"gAAAAA"
    store.create("files", LOCAL_CONFIG)
    store.create("other", REMOTE_CONFIG)
    store.update("files", config=REMOTE_CONFIG)
    content = database_path.read_bytes()
    assert TOKEN.encode() not in content
    assert b"host.example" not in content
    assert fernet_prefix in content

    store.delete("files")
    store.delete("other")
    assert fernet_prefix not in database_path.read_bytes()


def test_only_configs_require_the_key(store, memory_keyring):
    store.create("files", LOCAL_CONFIG)
    store.create("other", LOCAL_CONFIG)
    memory_keyring.passwords.clear()

    with pytest.raises(DecryptionError):
        store.get_config("files")
    store.set_enabled("files", False)
    store.update("files", new_name="docs")
    store.delete("other")
    assert store.list_servers() == [Server("docs", "general", False)]

    store.update("docs", config=REMOTE_CONFIG)
    assert store.get_config("docs") == REMOTE_CONFIG


def test_nothing_is_saved_without_key_store(
    engine, store, memory_keyring, monkeypatch
):
    def raise_os_error(*args):
        raise OSError

    store.create("files", LOCAL_CONFIG)
    with monkeypatch.context() as patch:
        patch.setattr(memory_keyring, "get_password", raise_os_error)
        with pytest.raises(KeyStoreUnavailableError):
            store.create("other", REMOTE_CONFIG)
        with pytest.raises(KeyStoreUnavailableError):
            store.update("files", new_name="docs", config=REMOTE_CONFIG)

    assert store.list_servers() == [Server("files", "general", True)]
    assert store.get_config("files") == LOCAL_CONFIG
    assert count_configs(engine) == 1


def test_enabled_server_is_starting_and_disabled_server_is_off(store):
    assert store.list_statuses() == {}
    store.create("files", LOCAL_CONFIG)
    store.create("other", REMOTE_CONFIG)
    store.set_enabled("other", False)

    assert store.list_statuses() == {"files": STARTING, "other": OFF}


@pytest.mark.parametrize("damaged_key", [None, "damaged"])
def test_lost_key_is_reported_until_server_is_entered_again(
    store, database_path, memory_keyring, damaged_key
):
    store.create("files", LOCAL_CONFIG)
    store.create("off", LOCAL_CONFIG)
    store.create("other", REMOTE_CONFIG)
    store.set_enabled("off", False)
    (entry,) = memory_keyring.passwords
    memory_keyring.passwords[entry] = damaged_key

    engine = open_database(database_path)
    reopened_store = ServerStore(engine)
    lost_statuses = reopened_store.list_statuses()
    reopened_store.update("files", config=LOCAL_CONFIG)
    # The new key does not fit the values of the other server.
    partly_restored_statuses = reopened_store.list_statuses()
    reopened_store.delete("other")
    reopened_store.create("other", REMOTE_CONFIG)
    restored_statuses = reopened_store.list_statuses()
    config = reopened_store.get_config("files")
    engine.dispose()

    assert lost_statuses == {
        "files": DECRYPTION_FAILED,
        "off": OFF,
        "other": DECRYPTION_FAILED,
    }
    assert partly_restored_statuses == {
        "files": STARTING,
        "off": OFF,
        "other": DECRYPTION_FAILED,
    }
    assert restored_statuses == {
        "files": STARTING,
        "off": OFF,
        "other": STARTING,
    }
    assert config == LOCAL_CONFIG


@pytest.mark.parametrize(
    "damaged_values",
    [
        {"variables": "oops"},
        {"variables": "null"},
        {"headers": '{"Authorization": 5}'},
        {"headers": '{"Authorization": "b\u00fcro"}'},
        {"arguments": "b\u00fcro"},
        {"url": "oops"},
        {"variables": text("CAST(x'ff41' AS TEXT)")},
        {"variables": text("CAST(x'7b22ff223a22227d' AS TEXT)")},
        {"command": text("CAST(x'ff41' AS TEXT)")},
        {"command": None},
        {"variables": "[" * 200_000},
    ],
    ids=[
        "no-json",
        "null",
        "number",
        "non-ascii",
        "arguments",
        "url",
        "non-utf-8",
        "non-utf-8-name",
        "non-utf-8-command",
        "no-command",
        "deeply-nested",
    ],
)
def test_damaged_values_affect_only_their_server(
    engine, store, damaged_values
):
    store.create("files", LOCAL_CONFIG)
    with engine.begin() as connection:
        connection.execute(update(StoredServerConfig).values(damaged_values))
    store.create("other", REMOTE_CONFIG)

    assert store.list_statuses() == {
        "files": DECRYPTION_FAILED,
        "other": STARTING,
    }
    with pytest.raises(DecryptionError):
        store.get_config("files")

    store.set_enabled("files", False)
    assert store.list_statuses() == {"files": OFF, "other": STARTING}

    store.update("files", config=LOCAL_CONFIG)
    store.set_enabled("files", True)
    assert store.list_statuses() == {"files": STARTING, "other": STARTING}


def test_unavailable_key_store_is_reported_until_it_works_again(
    store, memory_keyring, monkeypatch
):
    def raise_os_error(*args):
        raise OSError

    store.create("files", LOCAL_CONFIG)
    store.create("off", LOCAL_CONFIG)
    store.set_enabled("off", False)
    with monkeypatch.context() as patch:
        patch.setattr(memory_keyring, "get_password", raise_os_error)
        assert store.list_statuses() == {
            "files": KEY_STORE_UNAVAILABLE,
            "off": OFF,
        }

    assert store.list_statuses() == {"files": STARTING, "off": OFF}


def test_key_store_that_discards_everything_is_unavailable(
    store, memory_keyring
):
    store.create("files", LOCAL_CONFIG)

    keyring.set_keyring(null.Keyring())
    assert store.list_statuses() == {"files": KEY_STORE_UNAVAILABLE}

    keyring.set_keyring(memory_keyring)
    assert store.list_statuses() == {"files": STARTING}


def test_statuses_read_the_key_once_and_only_if_needed(
    store, memory_keyring, monkeypatch
):
    read_password = memory_keyring.get_password
    reads = []

    def count_read(*args):
        reads.append(args)
        return read_password(*args)

    store.create("files", LOCAL_CONFIG)
    store.create("other", REMOTE_CONFIG)
    monkeypatch.setattr(memory_keyring, "get_password", count_read)

    store.list_statuses()
    assert len(reads) == 1

    store.set_enabled("files", False)
    store.set_enabled("other", False)
    store.list_statuses()
    assert len(reads) == 1
