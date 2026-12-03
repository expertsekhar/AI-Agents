from agent_core.persistent_rag import (
    PersistentRAGIndex, ndcg_at_k, recall_at_k, reciprocal_rank,
)


class TinyEmbedder:
    def __init__(self):
        self.fail = False

    def embed(self, texts):
        if self.fail:
            raise RuntimeError("embedding service unavailable")
        vectors = []
        for text in texts:
            lowered = text.lower()
            vectors.append([
                float("solar" in lowered),
                float("policy" in lowered),
                float("safety" in lowered),
                1.0,
            ])
        return vectors


def test_persistent_ingest_replace_delete_and_reopen(tmp_path):
    file = tmp_path / "guide.md"
    db = tmp_path / "rag.sqlite"
    file.write_text("Solar policy for clean energy.", encoding="utf-8")
    embedder = TinyEmbedder()
    with PersistentRAGIndex(db, embedder, chunk_size=100, overlap=10) as index:
        first = index.ingest(file, "tenant-a", frozenset({"engineering"}))
        assert first["changed"] is True
        assert first["chunks"] == 1
        assert index.ingest(file, "tenant-a", frozenset({"engineering"}))["changed"] is False
        assert index.search("solar policy", "tenant-a", {"engineering"})
        assert index.search("solar policy", "tenant-a", {"finance"}) == []
        assert index.search("solar policy", "tenant-b", {"engineering"}) == []
        file.write_text("Safety policy for site operations.", encoding="utf-8")
        second = index.ingest(file, "tenant-a", frozenset({"engineering"}))
        assert second["changed"] is True
        assert index.count("tenant-a") == 1
        hits = index.search("safety", "tenant-a", {"engineering"})
        assert "Safety policy" in hits[0]["text"]
        assert index.remove(file) is True
        assert index.count() == 0
    with PersistentRAGIndex(db, embedder) as reopened:
        assert reopened.count() == 0


def test_failed_embedding_keeps_previous_source_version(tmp_path):
    file = tmp_path / "policy.txt"
    file.write_text("First policy version.", encoding="utf-8")
    embedder = TinyEmbedder()
    with PersistentRAGIndex(tmp_path / "rag.sqlite", embedder) as index:
        index.ingest(file, "tenant-a")
        old_hits = index.search("policy", "tenant-a")
        file.write_text("Second safety version.", encoding="utf-8")
        embedder.fail = True
        try:
            index.ingest(file, "tenant-a")
        except RuntimeError:
            pass
        else:
            raise AssertionError("Expected embedding failure")
        embedder.fail = False
        hits = index.search("policy", "tenant-a")
        assert hits[0]["chunk_id"] == old_hits[0]["chunk_id"]
        assert index.count("tenant-a") == 1


def test_retrieval_quality_metrics():
    ranked = ["x", "b", "a", "c"]
    relevant = {"a", "b"}
    assert recall_at_k(ranked, relevant, 3) == 1.0
    assert reciprocal_rank(ranked, relevant) == 0.5
    assert 0.0 < ndcg_at_k(ranked, relevant, 3) <= 1.0
