import os
import sys
from pathlib import Path

import pytest

from mcp_gateway_hub.database import default_database_path, open_database


@pytest.fixture
def user_data_directory(tmp_path, monkeypatch):
    # Redirects the data directory so that tests never touch the
    # real database of the person who runs them.
    if sys.platform == "win32":
        monkeypatch.setenv("WIN_PD_OVERRIDE_LOCAL_APPDATA", str(tmp_path))
        return tmp_path
    if sys.platform == "darwin":
        monkeypatch.setenv("HOME", str(tmp_path))
        monkeypatch.delenv("XDG_DATA_HOME", raising=False)
        return tmp_path / "Library" / "Application Support"
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    return tmp_path


@pytest.mark.skipif(sys.platform != "win32", reason="Windows location")
def test_default_path_on_windows_is_in_local_app_data():
    local_app_data = Path(os.environ["LOCALAPPDATA"])

    assert default_database_path() == (
        local_app_data / "mcp-gateway-hub" / "hub.db"
    )


@pytest.mark.skipif(sys.platform != "linux", reason="Linux location")
def test_default_path_on_linux_is_in_local_share(monkeypatch):
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)

    assert default_database_path() == (
        Path.home() / ".local" / "share" / "mcp-gateway-hub" / "hub.db"
    )


def test_database_is_created_in_user_data_directory(
    user_data_directory, tmp_path, monkeypatch
):
    working_directory = tmp_path / "work"
    working_directory.mkdir()
    monkeypatch.chdir(working_directory)
    expected_path = user_data_directory / "mcp-gateway-hub" / "hub.db"
    assert not expected_path.exists()

    open_database().dispose()

    assert expected_path.read_bytes().startswith(b"SQLite format 3\x00")
    assert list(tmp_path.rglob("*.db")) == [expected_path]


def test_explicit_path_is_used_instead_of_default(
    user_data_directory, tmp_path
):
    path = tmp_path / "missing" / "büro #1" / "hub.db"

    open_database(path).dispose()

    assert path.is_file()
    assert not (user_data_directory / "mcp-gateway-hub").exists()
