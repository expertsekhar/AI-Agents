"""Persistent document-to-vector RAG pipeline with atomic source replacement."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Sequence

from .document_ingestion import OCRAdapter, extract_sections
from .knowledge import KnowledgeDocument, chunk_text
from .semantic_retrieval import Embedder, cosine_similarity


class PersistentRAGIndex:
    """SQLite-backed document ingestion, chunking, hybrid search, and source lifecycle.

    Embeddings are computed before the database transaction. A failed extraction or
    embedding therefore leaves the previously indexed source untouched. Vector rows
    and the source manifest are then replaced atomically in one SQLite transaction.
    """

    def __init__(
        self,
        database: str | Path,
        embedder: Embedder,
        chunk_size: int = 800,
        overlap: int = 120,
    ) -> None:
        if chunk_size < 1 or overlap < 0 or overlap >= chunk_size:
            raise ValueError("Require chunk_size > overlap >= 0.")
        self.database = str(database)
        self.embedder = embedder
        self.chunk_size = chunk_size
        self.overlap = overlap
        self._db = sqlite3.connect(self.database)
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS rag_sources (
                source_path TEXT PRIMARY KEY,
                content_hash TEXT NOT NULL,
                tenant_id TEXT NOT NULL,
                allowed_groups TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS rag_chunks (
                chunk_id TEXT PRIMARY KEY,
                source_path TEXT NOT NULL REFERENCES rag_sources(source_path) ON DELETE CASCADE,
                tenant_id TEXT NOT NULL,
                allowed_groups TEXT NOT NULL,
                text TEXT NOT NULL,
                citation TEXT NOT NULL,
                embedding TEXT NOT NULL,
                chunk_index INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_rag_chunks_tenant ON rag_chunks(tenant_id);
            """
        )
        self._db.commit()

    @staticmethod
    def _hash(path: Path) -> str:
        import hashlib
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    def ingest(
        self,
        path: str | Path,
        tenant_id: str,
        allowed_groups: frozenset[str] = frozenset(),
        ocr: OCRAdapter | None = None,
    ) -> dict[str, object]:
        source_file = Path(path)
        if not source_file.is_file():
            raise FileNotFoundError(source_file)
        if not tenant_id.strip():
            raise ValueError("tenant_id is required.")
        source_path = str(source_file.resolve())
        content_hash = self._hash(source_file)
        existing = self._db.execute(
            "SELECT content_hash, tenant_id, allowed_groups FROM rag_sources WHERE source_path=?",
            (source_path,),
        ).fetchone()
        groups_json = json.dumps(sorted(allowed_groups))
        if existing and existing == (content_hash, tenant_id, groups_json):
            count = self._db.execute(
                "SELECT COUNT(*) FROM rag_chunks WHERE source_path=?", (source_path,)
            ).fetchone()[0]
            return {"source": source_path, "changed": False, "chunks": int(count)}

        sections = extract_sections(source_file, ocr)
        chunks: list[tuple[str, str, str, int]] = []
        source_doc_id = source_file.name
        for section_index, section in enumerate(sections):
            doc = KnowledgeDocument(
                doc_id=f"{source_doc_id}-{section_index}",
                text=section.text,
                source=f"{source_file.name}#{section.locator}",
                tenant_id=tenant_id,
                allowed_groups=allowed_groups,
                metadata=section.metadata,
            )
            for chunk_index, text in enumerate(chunk_text(doc.text, self.chunk_size, self.overlap)):
                chunk_id = f"{hashlib.sha256(source_path.encode()).hexdigest()[:10]}-{content_hash[:16]}-{section_index}-{chunk_index}"
                chunks.append((chunk_id, text, doc.source, chunk_index))
        vectors = self.embedder.embed([item[1] for item in chunks]) if chunks else []
        if len(vectors) != len(chunks):
            raise ValueError("Embedder must return one vector per chunk.")
        dimensions = {len(vector) for vector in vectors}
        if len(dimensions) > 1:
            raise ValueError("Embedder returned inconsistent vector dimensions.")
        rows = []
        for item, vector in zip(chunks, vectors, strict=True):
            # Validate vector dimensions/finiteness via cosine against itself.
            cosine_similarity(vector, vector)
            rows.append((item[0], source_path, tenant_id, groups_json, item[1],
                         item[2] + f"#chunk-{item[3]}", json.dumps(vector), item[3]))
        with self._db:
            self._db.execute("DELETE FROM rag_sources WHERE source_path=?", (source_path,))
            self._db.execute(
                "INSERT INTO rag_sources(source_path,content_hash,tenant_id,allowed_groups) VALUES(?,?,?,?)",
                (source_path, content_hash, tenant_id, groups_json),
            )
            self._db.executemany(
                """INSERT INTO rag_chunks
                (chunk_id,source_path,tenant_id,allowed_groups,text,citation,embedding,chunk_index)
                VALUES(?,?,?,?,?,?,?,?)""", rows,
            )
        return {"source": source_path, "changed": True, "chunks": len(rows)}

    def remove(self, path: str | Path) -> bool:
        with self._db:
            cursor = self._db.execute(
                "DELETE FROM rag_sources WHERE source_path=?", (str(Path(path).resolve()),)
            )
        return cursor.rowcount > 0

    def search(
        self,
        query: str,
        tenant_id: str,
        groups: set[str] | None = None,
        top_k: int = 5,
        lexical_weight: float = 0.5,
        semantic_weight: float = 0.5,
    ) -> list[dict[str, object]]:
        if not query.strip() or not tenant_id.strip() or top_k < 1:
            raise ValueError("query, tenant_id, and positive top_k are required.")
        if lexical_weight < 0 or semantic_weight < 0 or lexical_weight + semantic_weight <= 0:
            raise ValueError("Retrieval weights must be non-negative and not both zero.")
        group_set = groups or set()
        rows = self._db.execute(
            """SELECT chunk_id,text,citation,embedding,allowed_groups FROM rag_chunks
            WHERE tenant_id=?""", (tenant_id,),
        ).fetchall()
        # Authorization filtering occurs before either lexical or semantic scoring.
        allowed = [row for row in rows
                   if not json.loads(row[4]) or set(json.loads(row[4])) & group_set]
        if not allowed:
            return []
        query_vector = self.embedder.embed([query])
        if len(query_vector) != 1:
            raise ValueError("Embedder must return one query vector.")
        terms = set(re.findall(r"\w+", query.lower()))
        raw_lexical = []
        raw_semantic = []
        for row in allowed:
            doc_terms = set(re.findall(r"\w+", row[1].lower()))
            raw_lexical.append(len(terms & doc_terms) / max(len(terms), 1))
            raw_semantic.append(max(0.0, cosine_similarity(query_vector[0], json.loads(row[3]))))
        max_lex = max(raw_lexical, default=0.0)
        max_sem = max(raw_semantic, default=0.0)
        hits = []
        for row, lex, sem in zip(allowed, raw_lexical, raw_semantic, strict=True):
            score = lexical_weight * (lex / max_lex if max_lex else 0.0)
            score += semantic_weight * (sem / max_sem if max_sem else 0.0)
            if score > 0:
                hits.append({"chunk_id": row[0], "text": row[1],
                             "citation": f"[{row[2]}]", "score": score})
        return sorted(hits, key=lambda hit: float(hit["score"]), reverse=True)[:top_k]

    def count(self, tenant_id: str | None = None) -> int:
        if tenant_id is None:
            row = self._db.execute("SELECT COUNT(*) FROM rag_chunks").fetchone()
        else:
            row = self._db.execute(
                "SELECT COUNT(*) FROM rag_chunks WHERE tenant_id=?", (tenant_id,)
            ).fetchone()
        return int(row[0])

    def close(self) -> None:
        self._db.close()

    def __enter__(self) -> "PersistentRAGIndex":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


def recall_at_k(ranked_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    """Fraction of known relevant items found in the first k results."""
    if k < 1 or not relevant_ids:
        raise ValueError("k and relevant_ids must be non-empty.")
    return len(set(ranked_ids[:k]) & relevant_ids) / len(relevant_ids)


def reciprocal_rank(ranked_ids: Sequence[str], relevant_ids: set[str]) -> float:
    """Reciprocal rank of the first relevant result; zero when none is found."""
    if not relevant_ids:
        raise ValueError("relevant_ids must be non-empty.")
    return next((1.0 / rank for rank, item in enumerate(ranked_ids, 1)
                 if item in relevant_ids), 0.0)


def ndcg_at_k(ranked_ids: Sequence[str], relevant_ids: set[str], k: int) -> float:
    """Binary-relevance normalized discounted cumulative gain at k."""
    import math
    if k < 1 or not relevant_ids:
        raise ValueError("k and relevant_ids must be non-empty.")
    dcg = sum(1.0 / math.log2(rank + 1)
              for rank, item in enumerate(ranked_ids[:k], 1) if item in relevant_ids)
    ideal_count = min(len(relevant_ids), k)
    ideal = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_count + 1))
    return dcg / ideal if ideal else 0.0
