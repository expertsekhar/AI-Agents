# AI Agents: A Practical Guide for Developers

**Author:** Satya Sekhar Das Mandal

This repository is the practical companion to the book *AI Agents: A Practical Guide for Developers*. It contains runnable examples, reference implementations, learning labs, applied projects, and an enterprise capstone.

## Learning objectives

- Understand agent architecture, reasoning loops, tools, memory, planning, and orchestration.
- Build and test bounded, reliable agents.
- Integrate a model provider behind a provider-neutral interface.
- Explore retrieval-augmented generation (RAG) and multi-agent workflows.
- Apply security, privacy, governance, and evaluation practices.

## Quick start

Python 3.11 or newer is required.

```bash
git clone https://github.com/expertsekhar/AI-Agents.git
cd AI-Agents
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m examples.simple_agent
pytest
```

## Learning labs

| Topic | Run |
|---|---|
| Deterministic agent and tool call | `python -m examples.simple_agent` |
| Retrieval baseline | `python -m examples.rag_demo` |
| Sequential multi-agent workflow | `python -m examples.multi_agent_demo` |

## Optional OpenAI integration

Install with `pip install -e ".[openai]"` and set `OPENAI_API_KEY` in your local environment. Never commit credentials. See [Provider Integration](docs/provider-integration.md).

## Repository areas

- `agent_core/` — agent runtime, memory, tools, providers, retrieval, orchestration
- `examples/` — runnable demonstrations
- `chapters/` — chapter-wise code and exercises (being aligned to the final book contents)
- `projects/` — applied project briefs
- `capstone/` — enterprise knowledge-and-action agent
- `docs/` — setup, architecture, provider, RAG, multi-agent, and security guides
- `diagrams/` — architecture diagrams
- `tests/` — automated tests

## Important scope note

The included retrieval engine is a transparent keyword-based teaching baseline, not a production vector database or semantic search system. The multi-agent lab demonstrates controlled sequential orchestration using Python functions; it is not an autonomous multi-agent framework. Production deployment requires additional security, access control, monitoring, evaluation, and operational engineering.

## Author

Satya Sekhar Das Mandal

## Reliability labs: approval, evaluation and observability

- Human-in-the-loop approval gate for protected side-effecting tools.
- A repeatable evaluation harness for status and answer-content regression checks.
- Structured event tracing with an in-memory sink for local experiments.

Run the combined demonstration:

```bash
python -m examples.approval_and_evaluation_demo
```

See [Human Approval, Evaluation and Observability](docs/human-approval-evaluation-observability.md). These are educational primitives; production systems still need authenticated approvers, durable audit storage, privacy controls, and operational monitoring.


## Semantic retrieval adapter lab

Run the offline vector-search example with `python -m examples.semantic_retrieval_demo`. It uses deterministic toy vectors to demonstrate the Embedder and VectorStore interfaces; it is not a learned embedding model. See [Semantic Retrieval Lab](docs/semantic-retrieval-lab.md) before connecting a real embedding provider or vector database.


## LLM-backed multi-agent collaboration

A bounded supervisor can now delegate a validated task sequence to registered LLM specialists. Run offline unit tests with `pytest tests/test_collaboration.py`. To run the model-backed example, install `.[openai]`, set `OPENAI_API_KEY`, then run `python -m examples.llm_multi_agent_demo`. Model calls may incur charges. See [LLM Multi-Agent Collaboration](docs/llm-multi-agent-collaboration.md).


## Enterprise Agent Runtime

The repository now includes a bounded parallel specialist runtime with worker limits, retry budgets, workflow deadlines, optional approval checkpoints, and structured event tracing. Run `pytest tests/test_runtime.py` and `python -m examples.enterprise_workflow_demo`. See [Enterprise Agent Runtime Lab](docs/enterprise-agent-runtime.md). Note: Python threads cannot be forcibly stopped; provider-level timeouts are also required.


## Persistent Memory Lab

Explore durable, tenant-scoped conversation, task, and semantic memory using SQLite. The lab includes session history, scoped search, TTL expiry, pruning, and deletion. Run `pytest tests/test_persistent_memory.py` and `python -m examples.persistent_memory_demo`. This is a local single-node teaching store; production PostgreSQL deployments need authenticated tenant context, row-level security, encryption, and audited retention. See [Persistent Memory Lab](docs/persistent-memory-lab.md).


## Enterprise Hybrid RAG

The knowledge lab adds overlapping chunking, tenant/group-aware retrieval filtering, lexical + embedding score fusion, and citation-grounded prompt construction. Run `pytest tests/test_knowledge.py` and `python -m examples.hybrid_rag_demo`. The included embedder is a deterministic teaching stub, not a real model. See [Enterprise Hybrid RAG Lab](docs/hybrid-rag-enterprise-lab.md).

## Real-world Document Intelligence

The document-ingestion lab extracts citation-locatable text from TXT, Markdown, PDF, DOCX, and XLSX files, supports a pluggable OCR adapter for scanned PDF pages, and skips unchanged sources using SHA-256 hashes. Install optional parsers with `pip install -e ".[documents]"`. Run `python -m examples.document_intelligence_demo` and `pytest tests/test_document_ingestion.py`. The included manifest is in-memory; see [Real-world Document Intelligence](docs/document-intelligence.md) for security and production limitations.

## Real Embeddings and Persistent Vector Search

Use `OpenAIEmbedder` for real model embeddings and `SQLiteVectorStore` for a persistent local vector index. Install `.[openai]`, set `OPENAI_API_KEY`, then run `python -m examples.persistent_vector_demo`. The SQLite store supports tenant/group filters, upserts, deletion, and counts; it is a single-node exact-search teaching adapter, not a distributed vector database. See [Persistent Vector Search](docs/persistent-vector-search.md).


## Persistent Hybrid RAG Pipeline

The end-to-end persistent RAG pipeline now connects document extraction, chunking, real or injected embeddings, SQLite persistence, tenant/group-filtered hybrid search, atomic source-version replacement, and retrieval-quality metrics (Recall@k, reciprocal rank, nDCG@k). Run `python -m examples.persistent_rag_demo` and `pytest tests/test_persistent_rag.py`. The offline demo uses deterministic toy vectors; use `OpenAIEmbedder` for real embeddings. SQLite exact search and token-overlap lexical scoring are teaching/single-node baselines, not a distributed vector engine or BM25. See [Persistent Hybrid RAG Pipeline](docs/persistent-hybrid-rag.md).
