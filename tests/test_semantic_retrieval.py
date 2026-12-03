import pytest

from agent_core.retrieval import Document
from agent_core.semantic_retrieval import (
    FunctionEmbedder,
    InMemoryVectorStore,
    SemanticRetriever,
    VectorRecord,
    cosine_similarity,
)


class TinyEmbedder:
    """Deterministic vectors to test retrieval plumbing without an API."""

    def embed(self, texts):
        vectors = []
        for text in texts:
            lowered = text.lower()
            vectors.append([1.0, 0.0] if "solar" in lowered or "sun" in lowered else [0.0, 1.0])
        return vectors


def test_semantic_retriever_ranks_by_embedding_similarity():
    docs = [
        Document("a", "Solar energy from the sun", "energy"),
        Document("b", "Monthly payroll processing", "finance"),
    ]
    results = SemanticRetriever(docs, TinyEmbedder()).search("sunlight power")
    assert results[0].document.doc_id == "a"
    assert results[0].score == pytest.approx(1.0)


def test_vector_store_rejects_dimension_mismatch():
    store = InMemoryVectorStore()
    store.upsert([VectorRecord(Document("a", "text", "source"), (1.0, 0.0))])
    with pytest.raises(ValueError, match="dimension"):
        store.search([1.0, 0.0, 0.0], 1)


def test_cosine_similarity_rejects_non_finite_values():
    with pytest.raises(ValueError, match="finite"):
        cosine_similarity([float("nan")], [1.0])


def test_retriever_rejects_empty_query():
    retriever = SemanticRetriever([], TinyEmbedder())
    with pytest.raises(ValueError, match="non-empty"):
        retriever.search("  ")


def test_function_embedder_adapter():
    embedder = FunctionEmbedder(lambda texts: [[1.0, 0.0] for _ in texts])
    assert embedder.embed(["hello"]) == [[1.0, 0.0]]
