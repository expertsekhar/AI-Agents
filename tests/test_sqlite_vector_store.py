import pytest

from agent_core.retrieval import Document
from agent_core.semantic_retrieval import SQLiteVectorStore, VectorRecord, cosine_similarity


def test_sqlite_store_persists_and_filters_access(tmp_path):
    database = tmp_path / "vectors.sqlite"
    with SQLiteVectorStore(database) as store:
        store.upsert([
            VectorRecord(Document("a", "Policy rules", "policy"), (1.0, 0.0),
                         "tenant-a", frozenset({"legal"})),
            VectorRecord(Document("b", "Solar energy", "solar"), (0.0, 1.0),
                         "tenant-a"),
            VectorRecord(Document("c", "Other tenant", "other"), (1.0, 0.0),
                         "tenant-b"),
        ])
        assert store.count() == 3
        assert [x.document.doc_id for x in store.search(
            (1.0, 0.0), 5, tenant_id="tenant-a", groups={"legal"}
        )] == ["a"]
    with SQLiteVectorStore(database) as reopened:
        assert reopened.count("tenant-a") == 2
        assert reopened.search((0.0, 1.0), 2, tenant_id="tenant-a")[0].document.doc_id == "b"


def test_sqlite_upsert_delete_and_dimension_validation(tmp_path):
    with SQLiteVectorStore(tmp_path / "vectors.sqlite") as store:
        store.upsert([VectorRecord(Document("a", "old", "s"), (1.0, 0.0), "t")])
        store.upsert([VectorRecord(Document("a", "new", "s"), (0.0, 1.0), "t")])
        assert store.count() == 1
        assert store.search((0.0, 1.0), 1)[0].document.text == "new"
        with pytest.raises(ValueError, match="dimension"):
            store.upsert([VectorRecord(Document("b", "bad", "s"), (1.0, 0.0, 0.0), "t")])
        assert store.delete(["a"]) == 1
        assert store.count() == 0


def test_cosine_similarity_orthogonal_vectors():
    assert cosine_similarity((1, 0), (0, 1)) == 0
