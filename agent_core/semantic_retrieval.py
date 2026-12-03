"""Provider-neutral semantic retrieval primitives.

Supply an embedding function from a model provider and a vector store adapter.
The included in-memory store is for labs and small tests, not durable production use.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Protocol, Sequence

from .retrieval import Document


@dataclass(frozen=True)
class VectorRecord:
    document: Document
    embedding: tuple[float, ...]


@dataclass(frozen=True)
class SemanticSearchResult:
    document: Document
    score: float


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """Return one finite, non-empty vector per input text."""


class VectorStore(Protocol):
    def upsert(self, records: Sequence[VectorRecord]) -> None: ...
    def search(self, query_vector: Sequence[float], top_k: int) -> list[SemanticSearchResult]: ...


def _validate_vector(vector: Sequence[float]) -> tuple[float, ...]:
    values = tuple(float(value) for value in vector)
    if not values or any(not math.isfinite(value) for value in values):
        raise ValueError("Embedding vectors must be non-empty and finite.")
    return values


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    a, b = _validate_vector(left), _validate_vector(right)
    if len(a) != len(b):
        raise ValueError("Embedding dimensions do not match.")
    denominator = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    if denominator == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b, strict=True)) / denominator


class InMemoryVectorStore:
    """Simple exact cosine-search store intended for educational use."""

    def __init__(self) -> None:
        self._records: dict[str, VectorRecord] = {}
        self._dimension: int | None = None

    def upsert(self, records: Sequence[VectorRecord]) -> None:
        for record in records:
            vector = _validate_vector(record.embedding)
            if self._dimension is not None and len(vector) != self._dimension:
                raise ValueError("All vectors in a store must have the same dimension.")
            self._dimension = len(vector)
            self._records[record.document.doc_id] = VectorRecord(record.document, vector)

    def search(self, query_vector: Sequence[float], top_k: int) -> list[SemanticSearchResult]:
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        query = _validate_vector(query_vector)
        if self._dimension is not None and len(query) != self._dimension:
            raise ValueError("Query embedding dimension does not match the index.")
        results = [
            SemanticSearchResult(record.document, cosine_similarity(query, record.embedding))
            for record in self._records.values()
        ]
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]


class SemanticRetriever:
    """Embeds documents and queries, delegating vector persistence/search."""

    def __init__(
        self,
        documents: Sequence[Document],
        embedder: Embedder,
        vector_store: VectorStore | None = None,
    ) -> None:
        self.embedder = embedder
        self.vector_store = vector_store or InMemoryVectorStore()
        if documents:
            vectors = embedder.embed([doc.text for doc in documents])
            if len(vectors) != len(documents):
                raise ValueError("Embedder must return one vector per document.")
            records = [
                VectorRecord(doc, _validate_vector(vector))
                for doc, vector in zip(documents, vectors, strict=True)
            ]
            self.vector_store.upsert(records)

    def search(self, query: str, top_k: int = 3) -> list[SemanticSearchResult]:
        if not query.strip():
            raise ValueError("query must be non-empty")
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        vectors = self.embedder.embed([query])
        if len(vectors) != 1:
            raise ValueError("Embedder must return exactly one query vector.")
        return self.vector_store.search(_validate_vector(vectors[0]), top_k)


class FunctionEmbedder:
    """Adapter for a caller-supplied embedding function, useful in small labs."""

    def __init__(self, function: Callable[[Sequence[str]], list[list[float]]]) -> None:
        self.function = function

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        return self.function(texts)
