import pytest

from mcp_gateway_hub.categories import (
    CategoryNotFoundError,
    CategoryStore,
    DuplicateCategoryError,
    ProtectedCategoryError,
)
from mcp_gateway_hub.database import open_database
from mcp_gateway_hub.names import InvalidNameError


@pytest.fixture
def store(tmp_path):
    engine = open_database(tmp_path / "hub.db")
    yield CategoryStore(engine)
    engine.dispose()


def test_new_database_contains_only_general(store):
    assert store.list_names() == ["general"]


def test_category_can_be_created_renamed_and_deleted(store):
    store.create("dev")
    assert store.list_names() == ["dev", "general"]

    store.rename("dev", "office")
    assert store.list_names() == ["general", "office"]

    store.delete("office")
    assert store.list_names() == ["general"]


@pytest.mark.parametrize("name", ["", "My_Server", "a" * 33])
def test_invalid_name_changes_nothing(store, name):
    store.create("dev")

    with pytest.raises(InvalidNameError):
        store.create(name)
    with pytest.raises(InvalidNameError):
        store.rename("dev", name)

    assert store.list_names() == ["dev", "general"]


@pytest.mark.parametrize("name", ["dev", "general"])
def test_duplicate_name_changes_nothing(store, name):
    store.create("dev")
    store.create("office")

    with pytest.raises(DuplicateCategoryError, match=name):
        store.create(name)
    with pytest.raises(DuplicateCategoryError, match=name):
        store.rename("office", name)

    assert store.list_names() == ["dev", "general", "office"]


def test_general_cannot_be_renamed_or_deleted(store):
    with pytest.raises(ProtectedCategoryError, match="general"):
        store.rename("general", "other")
    with pytest.raises(ProtectedCategoryError, match="general"):
        store.delete("general")

    assert store.list_names() == ["general"]


def test_unknown_category_is_reported(store):
    with pytest.raises(CategoryNotFoundError, match="missing"):
        store.rename("missing", "other")
    with pytest.raises(CategoryNotFoundError, match="missing"):
        store.delete("missing")


def test_categories_survive_reopening(tmp_path):
    path = tmp_path / "hub.db"
    engine = open_database(path)
    CategoryStore(engine).create("dev")
    engine.dispose()

    engine = open_database(path)
    names = CategoryStore(engine).list_names()
    engine.dispose()

    assert names == ["dev", "general"]
