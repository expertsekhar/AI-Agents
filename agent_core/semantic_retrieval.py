"""Provider-neutral semantic retrieval with in-memory and SQLite vector stores."""
from __future__ import annotations

import json
import math
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from collections.abc import Callable, Sequence

from .retrieval import Document


@dataclass(frozen=True)
class VectorRecord:
    document: Document
    embedding: tuple[float, ...]
    tenant_id: str = ""
    allowed_groups: frozenset[str] = frozenset()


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
            self._records[record.document.doc_id] = VectorRecord(
                record.document, vector, record.tenant_id, record.allowed_groups
            )

    def search(
        self, query_vector: Sequence[float], top_k: int,
        tenant_id: str | None = None, groups: set[str] | None = None,
    ) -> list[SemanticSearchResult]:
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        query = _validate_vector(query_vector)
        if self._dimension is not None and len(query) != self._dimension:
            raise ValueError("Query embedding dimension does not match the index.")
        group_set = groups or set()
        results = []
        for record in self._records.values():
            if tenant_id is not None and record.tenant_id != tenant_id:
                continue
            if record.allowed_groups and not (record.allowed_groups & group_set):
                continue
            score = cosine_similarity(query, record.embedding)
            if score > 0:
                results.append(SemanticSearchResult(record.document, score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]


class SQLiteVectorStore:
    """Persistent exact-cosine vector store with tenant and group filtering.

    SQLite is suitable for local development and modest single-node workloads.
    Use a managed vector database for distributed/high-throughput deployments.
    """

    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        self._connection = sqlite3.connect(self.database)
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.execute(
            """CREATE TABLE IF NOT EXISTS vectors (
                doc_id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                source TEXT NOT NULL,
                embedding TEXT NOT NULL,
                tenant_id TEXT NOT NULL,
                allowed_groups TEXT NOT NULL
            )"""
        )
        self._connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_vectors_tenant ON vectors(tenant_id)"
        )
        self._connection.commit()

    def upsert(self, records: Sequence[VectorRecord]) -> None:
        rows = []
        for record in records:
            vector = _validate_vector(record.embedding)
            rows.append((
                record.document.doc_id, record.document.text, record.document.source,
                json.dumps(vector), record.tenant_id,
                json.dumps(sorted(record.allowed_groups)),
            ))
        if not rows:
            return
        dimensions = {len(json.loads(row[3])) for row in rows}
        if len(dimensions) != 1:
            raise ValueError("All vectors in a batch must have the same dimension.")
        existing = self._connection.execute(
            "SELECT embedding FROM vectors LIMIT 1"
        ).fetchone()
        if existing and len(json.loads(existing[0])) not in dimensions:
            raise ValueError("All vectors in a store must have the same dimension.")
        try:
            with self._connection:
                self._connection.executemany(
                    """INSERT INTO vectors(doc_id,text,source,embedding,tenant_id,allowed_groups)
                    VALUES(?,?,?,?,?,?) ON CONFLICT(doc_id) DO UPDATE SET
                    text=excluded.text, source=excluded.source, embedding=excluded.embedding,
                    tenant_id=excluded.tenant_id, allowed_groups=excluded.allowed_groups""",
                    rows,
                )
        except sqlite3.Error:
            raise

    def search(
        self, query_vector: Sequence[float], top_k: int,
        tenant_id: str | None = None, groups: set[str] | None = None,
    ) -> list[SemanticSearchResult]:
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        query = _validate_vector(query_vector)
        if tenant_id is None:
            rows = self._connection.execute(
                "SELECT doc_id,text,source,embedding,tenant_id,allowed_groups FROM vectors"
            ).fetchall()
        else:
            rows = self._connection.execute(
                "SELECT doc_id,text,source,embedding,tenant_id,allowed_groups FROM vectors WHERE tenant_id=?",
                (tenant_id,),
            ).fetchall()
        group_set = groups or set()
        results = []
        for doc_id, text, source, raw_vector, _tenant, raw_groups in rows:
            allowed_groups = set(json.loads(raw_groups))
            if allowed_groups and not allowed_groups.intersection(group_set):
                continue
            score = cosine_similarity(query, json.loads(raw_vector))
            if score > 0:
                results.append(SemanticSearchResult(Document(doc_id, text, source), score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]

    def delete(self, doc_ids: Sequence[str]) -> int:
        if not doc_ids:
            return 0
        with self._connection:
            cursor = self._connection.executemany(
                "DELETE FROM vectors WHERE doc_id=?", [(doc_id,) for doc_id in doc_ids]
            )
        return cursor.rowcount

    def count(self, tenant_id: str | None = None) -> int:
        if tenant_id is None:
            row = self._connection.execute("SELECT COUNT(*) FROM vectors").fetchone()
        else:
            row = self._connection.execute(
                "SELECT COUNT(*) FROM vectors WHERE tenant_id=?", (tenant_id,)
            ).fetchone()
        return int(row[0])

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> "SQLiteVectorStore":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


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


class OpenAIEmbedder:
    """Optional OpenAI embeddings adapter with bounded input batches."""

    def __init__(
        self, model: str = "text-embedding-3-small", api_key: str | None = None,
        batch_size: int = 64,
    ) -> None:
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("Install OpenAI support with: pip install -e '.[openai]'") from exc
        import os
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("Set OPENAI_API_KEY or pass api_key securely.")
        self._client = OpenAI(api_key=key)
        self.model = model
        self.batch_size = batch_size

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            batch = list(texts[start:start + self.batch_size])
            response = self._client.embeddings.create(model=self.model, input=batch)
            ordered = sorted(response.data, key=lambda item: item.index)
            vectors.extend([_validate_vector(item.embedding) for item in ordered])
        if len(vectors) != len(texts):
            raise ValueError("Embedding provider returned an unexpected vector count.")
        dimensions = {len(vector) for vector in vectors}
        if len(dimensions) > 1:
            raise ValueError("Embedding provider returned inconsistent dimensions.")
        return vectors
