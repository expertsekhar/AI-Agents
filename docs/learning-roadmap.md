# Learning roadmap

1. Start with the deterministic example and run the tests.
2. Study the agent loop and action contract.
3. Add a new typed tool to the allowlist.
4. Experiment with bounded memory and explicit state.
5. Introduce a model-backed planner behind the Planner protocol.
6. Add retrieval with source attribution and document-level access control.
7. Add evaluation datasets, traces, and regression tests.
8. Add human approval for consequential actions.
9. Deploy behind authenticated APIs with monitoring and cost controls.
10. Complete the enterprise knowledge-and-action capstone.

Use the book's chapter sequence as the primary reading path. Chapter-specific material will be added as it is validated against the final book contents.

11. Compare keyword retrieval with the semantic retrieval adapter and evaluate recall@k.

12. Run the LLM-backed supervisor and specialist collaboration lab; inspect task validation and bounded context.

13. Explore the enterprise runtime lab: bounded parallel specialists, retries, approval checkpoints, workflow deadlines, and event tracing.

14. Implement and inspect tenant-scoped persistent memory, TTL retention, scoped retrieval, and deletion using the SQLite lab; then design a PostgreSQL-backed production adapter.

15. Build an access-aware hybrid RAG pipeline: chunking, lexical/vector score fusion, source citations, and tenant/group filtering.

16. Ingest real TXT, Markdown, PDF, DOCX, and XLSX sources; preserve page/sheet/paragraph locators, plug in OCR for scanned PDFs, and implement hash-based incremental re-indexing.

17. Replace toy embeddings with a real embedding provider, persist vectors in SQLite, enforce tenant/group filters at search time, and benchmark recall, MRR, citation quality, latency, and access-control isolation.
