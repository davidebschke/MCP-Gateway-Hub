import pytest
from sqlalchemy import func, select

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
