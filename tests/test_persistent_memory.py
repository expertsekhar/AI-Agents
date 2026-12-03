import time

import pytest

from agent_core.persistent_memory import SQLiteMemoryStore


def test_persistence_and_session_order(tmp_path):
    database = tmp_path / "memory.db"
    store = SQLiteMemoryStore(database)
    store.add("tenant-a", "session-1", "conversation", "user", "hello")
    store.add("tenant-a", "session-1", "conversation", "assistant", "welcome")
    reopened = SQLiteMemoryStore(database)
    entries = reopened.get_session("tenant-a", "session-1")
    assert [entry.content for entry in entries] == ["hello", "welcome"]


def test_tenant_isolation_for_reads_and_search(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.db")
    store.add("tenant-a", "s1", "semantic", "user", "policy retention controls")
    store.add("tenant-b", "s2", "semantic", "user", "policy retention controls")
    assert len(store.get_session("tenant-a", "s1")) == 1
    assert len(store.search("tenant-a", "policy retention")) == 1
    assert store.get_session("tenant-a", "s2") == []


def test_expiry_and_pruning(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.db")
    store.add("t", "s", "task", "system", "temporary", ttl_seconds=1)
    time.sleep(1.05)
    assert store.get_session("t", "s") == []
    assert store.prune_expired() == 1


def test_delete_session_is_tenant_scoped(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.db")
    store.add("a", "same", "task", "user", "one")
    store.add("b", "same", "task", "user", "two")
    assert store.delete_session("a", "same") == 1
    assert len(store.get_session("b", "same")) == 1


def test_invalid_kind_and_ttl_rejected(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.db")
    with pytest.raises(ValueError):
        store.add("t", "s", "unknown", "user", "x")
    with pytest.raises(ValueError):
        store.add("t", "s", "task", "user", "x", ttl_seconds=0)


def test_delete_tenant(tmp_path):
    store = SQLiteMemoryStore(tmp_path / "memory.db")
    store.add("a", "s1", "task", "user", "one")
    store.add("a", "s2", "task", "user", "two")
    assert store.delete_tenant("a") == 2
    assert store.get_session("a", "s1") == []
