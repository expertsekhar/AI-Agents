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
