"""Demonstrate durable, tenant-scoped memory and retention controls."""
import tempfile
from pathlib import Path

from agent_core.persistent_memory import SQLiteMemoryStore


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        store = SQLiteMemoryStore(Path(folder) / "agent-memory.db")
        store.add(
            tenant_id="demo-tenant",
            session_id="policy-assistant-session",
            kind="conversation",
            role="user",
            content="We need a policy assistant with retention controls.",
            metadata={"channel": "demo"},
        )
        store.add(
            tenant_id="demo-tenant",
            session_id="policy-assistant-session",
            kind="semantic",
            role="system",
            content="Policy assistant must respect document permissions.",
        )
        print("Session history:")
        for entry in store.get_session("demo-tenant", "policy-assistant-session"):
            print(f"- [{entry.kind}] {entry.role}: {entry.content}")
        print("\nSearch:")
        for entry in store.search("demo-tenant", "policy permissions"):
            print(f"- {entry.content}")
        print("\nDeleted records:", store.delete_session(
            "demo-tenant", "policy-assistant-session"
        ))


if __name__ == "__main__":
    main()
