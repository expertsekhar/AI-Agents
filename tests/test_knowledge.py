import pytest

from agent_core.knowledge import (
    HybridKnowledgeBase,
    KnowledgeDocument,
    build_grounded_prompt,
    chunk_text,
    ingest_documents,
)


class TinyEmbedder:
    def embed(self, texts):
        vectors = []
        for text in texts:
            lowered = text.lower()
            vectors.append([
                float("policy" in lowered or "compliance" in lowered),
                float("solar" in lowered or "energy" in lowered),
                float("security" in lowered or "access" in lowered),
            ])
        return vectors


def test_chunk_text_respects_bounds_and_overlap():
    text = " ".join(f"word{i}" for i in range(40))
    chunks = chunk_text(text, chunk_size=50, overlap=10)
    assert len(chunks) > 1
    assert all(len(chunk) <= 50 for chunk in chunks)
    with pytest.raises(ValueError):
        chunk_text(text, chunk_size=10, overlap=10)


def test_ingestion_preserves_metadata_and_creates_chunk_ids():
    docs = [KnowledgeDocument("policy", "Policy text " * 20, "policy.pdf",
                              "tenant-a", frozenset({"legal"}), {"version": "1"})]
    chunks = ingest_documents(docs, chunk_size=40, overlap=5)
    assert chunks
    assert chunks[0].tenant_id == "tenant-a"
    assert chunks[0].allowed_groups == frozenset({"legal"})
    assert chunks[0].metadata["version"] == "1"
    assert chunks[0].document.doc_id.startswith("policy::chunk-")


def test_hybrid_search_enforces_tenant_and_group_before_ranking():
    docs = [
        KnowledgeDocument("a", "Policy compliance requirements", "policy.pdf",
                          "tenant-a", frozenset({"legal"})),
        KnowledgeDocument("b", "Solar energy generation", "solar.pdf", "tenant-a"),
        KnowledgeDocument("c", "Policy compliance", "other-tenant.pdf", "tenant-b"),
    ]
    chunks = ingest_documents(docs)
    kb = HybridKnowledgeBase(chunks, TinyEmbedder())
    hits = kb.search("policy compliance", "tenant-a", groups={"legal"})
    assert hits
    assert all(hit.chunk.tenant_id == "tenant-a" for hit in hits)
    assert all(hit.chunk.allowed_groups in (frozenset(), frozenset({"legal"})) for hit in hits)
    assert all(hit.chunk.document.doc_id != "b::chunk-0" for hit in hits)
    assert all(hit.chunk.document.doc_id != "c::chunk-0" for hit in hits)


def test_grounded_prompt_contains_citation_and_no_evidence_fallback():
    kb = HybridKnowledgeBase(
        ingest_documents([KnowledgeDocument("a", "Access policy applies.", "access.md", "t")]),
        TinyEmbedder(),
    )
    hits = kb.search("access policy", "t")
    prompt = build_grounded_prompt("What is the policy?", hits)
    assert "[access.md#chunk-0]" in prompt
    assert "cite each factual claim" in prompt.lower()
    empty = build_grounded_prompt("Question?", [])
    assert "does not contain enough information" in empty


def test_duplicate_document_ids_rejected():
    doc = KnowledgeDocument("same", "Text", "a", "t")
    with pytest.raises(ValueError):
        ingest_documents([doc, doc])
