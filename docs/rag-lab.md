# Lab: Retrieval-augmented generation (RAG)

## Goal
Retrieve relevant source passages before asking a model to answer.

## Run
```bash
python -m examples.rag_demo
pytest tests/test_retrieval.py
```

## Experiment
1. Add three documents with distinct subjects.
2. Change the query and observe ranking.
3. Compare exact keyword queries with paraphrases.
4. Record false positives and missed relevant documents.

## Discussion
The included retriever is deliberately simple and transparent. It is a teaching baseline, not a semantic embedding model, vector database, access-control layer, or production RAG stack. A production implementation needs document-level authorization, ingestion provenance, chunking strategy, embedding lifecycle, hybrid retrieval, reranking, freshness controls, and citation validation.

## Semantic retrieval adapter

The repository also includes a provider-neutral embedding and vector-store interface. Run `python -m examples.semantic_retrieval_demo` and read [Semantic Retrieval Lab](semantic-retrieval-lab.md). Its default embedder is deliberately deterministic and illustrative; connect a genuine embedding model for semantic search.


## Enterprise hybrid RAG extension

The [Enterprise Hybrid RAG Lab](hybrid-rag-enterprise-lab.md) demonstrates chunking, tenant and group authorization filters, combined lexical/embedding retrieval, and citation-grounded prompt construction. It uses toy embeddings and does not yet include production document parsers, a persistent vector database, or a real embedding API.
