"""Tenant-scoped persistent memory for local labs and single-node applications.

SQLite is used to keep the core dependency-free. For multi-node production
systems, implement the same interface with PostgreSQL and application-managed
authentication, encryption, backups, and retention controls.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator


_MEMORY_KINDS = {"conversation", "task", "semantic"}


@dataclass(frozen=True)
class PersistentMemoryEntry:
    memory_id: str
    tenant_id: str
    session_id: str
    kind: str
    role: str
    content: str
    metadata: dict[str, Any]
    created_at: str
    expires_at: str | None


class SQLiteMemoryStore:
    """A small persistent store with mandatory tenant and session scoping."""

    def __init__(self, database: str | Path) -> None:
        self.database = str(database)
        if self.database == ":memory:":
            raise ValueError("Use a file-backed database for persistent memory.")
        Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS agent_memories (
                    memory_id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_memory_scope_time
                ON agent_memories (tenant_id, session_id, created_at)
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_memory_expiry
                ON agent_memories (expires_at)
            """)

    @staticmethod
    def _now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _entry(row: sqlite3.Row) -> PersistentMemoryEntry:
        return PersistentMemoryEntry(
            memory_id=row["memory_id"],
            tenant_id=row["tenant_id"],
            session_id=row["session_id"],
            kind=row["kind"],
            role=row["role"],
            content=row["content"],
            metadata=json.loads(row["metadata_json"]),
            created_at=row["created_at"],
            expires_at=row["expires_at"],
        )

    def add(
        self,
        tenant_id: str,
        session_id: str,
        kind: str,
        role: str,
        content: str,
        metadata: dict[str, Any] | None = None,
        ttl_seconds: int | None = None,
    ) -> PersistentMemoryEntry:
        if not tenant_id.strip() or not session_id.strip() or not role.strip() or not content.strip():
            raise ValueError("tenant_id, session_id, role, and content are required.")
        if kind not in _MEMORY_KINDS:
            raise ValueError(f"kind must be one of {sorted(_MEMORY_KINDS)}")
        if ttl_seconds is not None and ttl_seconds < 1:
            raise ValueError("ttl_seconds must be positive.")
        metadata = metadata or {}
        if not isinstance(metadata, dict):
            raise ValueError("metadata must be a dictionary.")
        now = self._now()
        created_at = now.isoformat()
        expires_at = (
            (now + timedelta(seconds=ttl_seconds)).isoformat()
            if ttl_seconds is not None else None
        )
        entry = PersistentMemoryEntry(
            memory_id=str(uuid.uuid4()), tenant_id=tenant_id, session_id=session_id,
            kind=kind, role=role, content=content, metadata=metadata,
            created_at=created_at, expires_at=expires_at,
        )
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO agent_memories
                (memory_id, tenant_id, session_id, kind, role, content,
                 metadata_json, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (entry.memory_id, tenant_id, session_id, kind, role, content,
                 json.dumps(metadata, ensure_ascii=False), created_at, expires_at),
            )
        return entry

    def get_session(
        self, tenant_id: str, session_id: str, limit: int = 100
    ) -> list[PersistentMemoryEntry]:
        if not tenant_id.strip() or not session_id.strip():
            raise ValueError("tenant_id and session_id are required.")
        if limit < 1:
            raise ValueError("limit must be at least 1.")
        now = self._now().isoformat()
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT * FROM agent_memories
                WHERE tenant_id = ? AND session_id = ?
                AND (expires_at IS NULL OR expires_at > ?)
                ORDER BY created_at DESC LIMIT ?""",
                (tenant_id, session_id, now, limit),
            ).fetchall()
        return [self._entry(row) for row in reversed(rows)]

    def search(
        self, tenant_id: str, query: str, kinds: set[str] | None = None,
        limit: int = 10,
    ) -> list[PersistentMemoryEntry]:
        """Simple tenant-scoped token overlap search; not semantic retrieval."""
        if not tenant_id.strip() or not query.strip():
            raise ValueError("tenant_id and query are required.")
        if limit < 1:
            raise ValueError("limit must be at least 1.")
        if kinds is not None and not kinds.issubset(_MEMORY_KINDS):
            raise ValueError("Unsupported memory kind filter.")
        terms = {term.lower() for term in query.split() if term.strip()}
        now = self._now().isoformat()
        clauses = "tenant_id = ? AND (expires_at IS NULL OR expires_at > ?)"
        params: list[Any] = [tenant_id, now]
        if kinds:
            placeholders = ",".join("?" for _ in kinds)
            clauses += f" AND kind IN ({placeholders})"
            params.extend(sorted(kinds))
        with self._connect() as connection:
            rows = connection.execute(
                f"SELECT * FROM agent_memories WHERE {clauses} ORDER BY created_at DESC",
                params,
            ).fetchall()
        scored = []
        for row in rows:
            content_terms = set(row["content"].lower().split())
            score = len(terms & content_terms)
            if score:
                scored.append((score, row["created_at"], self._entry(row)))
        scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [item[2] for item in scored[:limit]]

    def delete_session(self, tenant_id: str, session_id: str) -> int:
        if not tenant_id.strip() or not session_id.strip():
            raise ValueError("tenant_id and session_id are required.")
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM agent_memories WHERE tenant_id = ? AND session_id = ?",
                (tenant_id, session_id),
            )
            return cursor.rowcount

    def delete_tenant(self, tenant_id: str) -> int:
        if not tenant_id.strip():
            raise ValueError("tenant_id is required.")
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM agent_memories WHERE tenant_id = ?", (tenant_id,)
            )
            return cursor.rowcount

    def prune_expired(self) -> int:
        now = self._now().isoformat()
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM agent_memories WHERE expires_at IS NOT NULL AND expires_at <= ?",
                (now,),
            )
            return cursor.rowcount
