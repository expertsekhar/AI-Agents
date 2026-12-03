# Persistent Memory Lab

## What this adds

The SQLiteMemoryStore persists three explicitly named memory categories:

- conversation: message history for a session
- task: task-specific notes or state
- semantic: durable facts intended for later retrieval

Every read, search, and deletion requires a tenant identifier. Session history additionally requires a session identifier. Optional TTL values support expiry, and prune_expired removes expired rows physically.

## Run

    pytest tests/test_persistent_memory.py
    python -m examples.persistent_memory_demo

## Search behaviour

The included search is a deliberately simple token-overlap baseline. It is not semantic search and should not be confused with the embedding/vector-store adapter in the semantic retrieval lab. Connect a real embedding model and a tenant-aware vector database for semantic memory.

## Privacy and operational boundaries

- Tenant IDs must come from authenticated server-side identity, never directly from untrusted user input.
- This teaching store does not encrypt content, implement row-level security, or authenticate callers.
- TTL filtering hides expired rows from reads; run prune_expired regularly to physically delete them.
- Backups, database file permissions, encryption at rest, audit trails, legal holds, and deletion propagation need application-level design.
- SQLite is suitable for local learning and small single-node demonstrations. It is not a multi-node PostgreSQL replacement.
- Do not store credentials, secrets, or sensitive personal data in prompts or memory without an approved data-protection design.

For production multi-tenant deployments, implement the same interface over PostgreSQL with authenticated tenant context, row-level security, encrypted storage, retention jobs, and audited deletion workflows.
