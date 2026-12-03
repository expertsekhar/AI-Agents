"""Small dependency-free retrieval primitives for teaching RAG concepts."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from collections import Counter


@dataclass(frozen=True)
class Document:
    doc_id: str
    text: str
    source: str


@dataclass(frozen=True)
class SearchResult:
    document: Document
    score: float


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class SimpleRetriever:
    """A transparent TF-style baseline, not a production vector database."""

    def __init__(self, documents: list[Document]) -> None:
        self.documents = documents
        self._vectors = [Counter(_tokens(doc.text)) for doc in documents]

    def search(self, query: str, top_k: int = 3) -> list[SearchResult]:
        if top_k < 1:
            raise ValueError("top_k must be at least 1")
        q = Counter(_tokens(query))
        q_norm = math.sqrt(sum(value * value for value in q.values())) or 1.0
        results: list[SearchResult] = []
        for doc, vector in zip(self.documents, self._vectors, strict=True):
            denominator = q_norm * math.sqrt(sum(value * value for value in vector.values()))
            dot = sum(q[token] * vector[token] for token in q)
            score = dot / denominator if denominator else 0.0
            if score > 0:
                results.append(SearchResult(doc, score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]
