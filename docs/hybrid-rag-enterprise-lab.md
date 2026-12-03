# Enterprise Hybrid RAG Lab

## Run

    pytest tests/test_knowledge.py
    python -m examples.hybrid_rag_demo

## Pipeline

1. Ingest source text with tenant, group ACL, source identifier, and metadata.
2. Split text into overlapping bounded chunks.
3. Generate one embedding per chunk through the Embedder protocol.
4. Filter chunks by tenant and authorized groups before retrieval.
5. Combine normalized lexical and cosine-similarity scores.
6. Build a grounded prompt that requires exact source citations and an insufficient-evidence response.

## Important scope

The demo uses deterministic toy vectors. It does not include a real embedding API, PDF/DOCX/XLSX file parsers, PostgreSQL/pgvector persistence, a reranker, or a complete answer-generation endpoint. Those require provider and storage adapters.

The included authorization filter is a teaching control, not a substitute for a trusted identity service. Tenant IDs and group memberships must come from authenticated server-side claims. Never accept them directly from a user prompt or client-controlled request body. Enforce document permissions at ingestion and again at retrieval in the production datastore.

Chunk IDs are derived from document IDs and chunk positions. Source citations are identifiers for retrieved passages; applications should resolve them to immutable source versions and page/section locations for auditable citations.

For production, add source hashing and versioning, parser sandboxing, malware scanning, prompt-injection defenses, metadata validation, token-aware chunking, a real vector database, hybrid reranking, freshness/deletion propagation, and retrieval evaluation.
