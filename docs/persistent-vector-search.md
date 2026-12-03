# Persistent Vector Search and Real Embeddings

## Install

```bash
pip install -e ".[openai]"
```

Set `OPENAI_API_KEY` in the process environment. Never commit keys. The default model is `text-embedding-3-small`; configure another compatible model when constructing `OpenAIEmbedder`. API calls incur provider charges.

## Use real embeddings with SQLite

```python
from agent_core.retrieval import Document
from agent_core.semantic_retrieval import OpenAIEmbedder, SQLiteVectorStore, SemanticRetriever

embedder = OpenAIEmbedder(batch_size=64)
documents = [Document("policy-1", "Privileged access requires approval.", "policy.pdf#page=4")]
with SQLiteVectorStore("knowledge.sqlite") as store:
    retriever = SemanticRetriever(documents, embedder, store)
    for hit in retriever.search("Who approves privileged access?", top_k=3):
        print(hit.document.source, hit.score, hit.document.text)
```

`SQLiteVectorStore` persists embeddings and source text, supports upsert/delete/count, and filters by tenant and allowed groups when those filters are passed to `search`. Pass tenant/group metadata on each `VectorRecord` when indexing. The basic `SemanticRetriever` convenience wrapper is intentionally unscoped; use the store's filtered search directly in multi-tenant services, or wrap it in an authenticated repository layer.

## Operations and limitations

- SQLite performs exact cosine similarity in Python; it scans candidate rows and is intended for local, low-to-moderate-volume deployments, not distributed high-throughput search.
- The database contains source text and embeddings. Protect it with filesystem permissions, encryption at rest, backups, retention, and tenant isolation.
- Authenticate tenant and group claims server-side. A caller must not be able to choose another tenant ID or grant itself a group.
- Re-indexing changed files requires deleting stale document IDs for the prior source version after the replacement is safely written. Keep this operation transactional in production.
- Embedding model and dimensions must remain consistent within an index. Use a separate database/index when changing embedding model or dimensions.
- Production deployments should evaluate a managed vector engine, connection pooling, monitoring, backup/restore, rate limits, retry/backoff, and data residency.

## Reranking and evaluation

Use hybrid lexical/vector retrieval as a candidate generator, then evaluate relevance on a labeled query set before adding a learned reranker. Track recall@k, MRR, citation correctness, access-control leakage, and latency. A higher similarity score is not proof of answer correctness.
