# Persistent Hybrid RAG Pipeline

This milestone connects document extraction to a persistent SQLite vector index. It provides an end-to-end local reference implementation:

1. Extract TXT, Markdown, PDF, DOCX, or XLSX text using the existing document adapters.
2. Chunk extracted sections while retaining page/paragraph/table/worksheet citations.
3. Generate embeddings through an injected embedder (for example, `OpenAIEmbedder`).
4. Persist chunks, vectors, tenant/group ACL metadata, and a source manifest.
5. Search with lexical + cosine-similarity score fusion.
6. Replace changed sources atomically and remove stale chunks.
7. Evaluate ranked retrieval with Recall@k, reciprocal rank, and nDCG@k.

## Run offline

```bash
pip install -e ".[dev,documents]"
python -m examples.persistent_rag_demo
pytest tests/test_persistent_rag.py
```

The demo uses deterministic toy vectors so it requires no API key. For real embeddings:

```bash
pip install -e ".[openai,documents]"
export OPENAI_API_KEY="..."
```

Then construct `OpenAIEmbedder()` and pass it to `PersistentRAGIndex("knowledge.sqlite", embedder)`. Keep secrets in a secret manager or environment, never in source control.

## Atomic replacement and access control

Text extraction and embedding finish before the database transaction starts. If either fails, the previous source version remains searchable. The transaction then replaces the source manifest and its chunk rows together; SQLite foreign-key cascade removes stale chunks. A repeated ingest with the same content hash, tenant, and group ACL is skipped.

Search requires a tenant ID and applies tenant and group filters before lexical or semantic scoring. Supply tenant identity and groups from authenticated server-side authorization context—not from a user prompt or untrusted request body.

## Evaluation

The metric helpers use binary relevance labels:
- Recall@k: fraction of relevant documents retrieved in the first k.
- Reciprocal rank: inverse rank of the first relevant result.
- nDCG@k: ranking-sensitive normalized discounted gain.

Create a small, representative query set with manually reviewed relevant chunk IDs. Track these metrics across changes to chunking, embedding models, prompts, and retrieval weights.

## Production boundaries

SQLite uses exact cosine scoring in-process and is intended for local development, teaching, and modest single-node workloads. It is not a distributed vector database. Production systems should consider a managed vector database or PostgreSQL with vector indexing, encryption, backups, connection pooling, migrations, observability, rate limits, and tenant-aware operational controls. Add deletion workflows for source files and derived caches, retention policies, malware scanning, parser sandboxing, and document-level authorization. OCR remains an optional adapter supplied by the deployment.

The included lexical scorer is intentionally lightweight token overlap, not BM25. Score fusion is a baseline, not a learned reranker. Benchmark and tune it on domain-specific evaluation data before production use.
