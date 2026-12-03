# Lab: Semantic Retrieval with Embeddings

## What this adds

The agent_core.semantic_retrieval module separates three responsibilities:

- **Embedder:** converts document text and queries into numeric vectors.
- **VectorStore:** stores vectors and performs similarity search.
- **SemanticRetriever:** coordinates ingestion, embedding, and query retrieval.

The included InMemoryVectorStore performs exact cosine similarity. It is intentionally small and is not a persistent or horizontally scalable vector database.

## Run the offline lab

    python -m examples.semantic_retrieval_demo
    pytest tests/test_semantic_retrieval.py

The demonstration uses deterministic toy vectors to validate the interface. It does **not** demonstrate learned semantic understanding. Replace DemoEmbedder with a model-backed embedder for real semantic retrieval.

## Connect a real embedding provider

Implement the Embedder protocol. Its embed(texts) method must return one finite, non-empty vector per input text, consistently using the same model and dimensions for ingestion and queries. Keep credentials in environment variables or a secrets manager.

A production vector-store adapter should implement upsert(records) and search(query_vector, top_k). Consider a managed or self-hosted vector database only after evaluating workload size, latency, backup, access control, and operational ownership.

## Production considerations

- Apply document-level authorization before returning passages; filtering only after retrieval can leak snippets.
- Store source identifiers, tenant boundaries, timestamps, and content hashes with each vector.
- Version embedding models and re-embed when the model or dimensions change.
- Define chunking, deduplication, deletion propagation, freshness, and retention.
- Add hybrid lexical/vector retrieval and reranking where evaluation demonstrates value.
- Measure recall@k, precision@k, latency, cost, and citation correctness on a representative test set.
- Treat retrieved text as untrusted input; it must not override system or developer instructions.

This lab is an adapter architecture and local teaching implementation, not a claim of production readiness.
