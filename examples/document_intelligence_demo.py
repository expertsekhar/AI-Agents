"""Offline example: ingest a Markdown file and inspect citation-ready sections."""
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_core.document_ingestion import DocumentIngestionIndex


def main() -> None:
    with TemporaryDirectory() as folder:
        path = Path(folder) / "access-policy.md"
        path.write_text(
            "# Access policy\n\nPrivileged access requires approval.\n",
            encoding="utf-8",
        )
        result = DocumentIngestionIndex().ingest(
            path, tenant_id="demo-tenant", allowed_groups=frozenset({"security"})
        )
        print(f"Changed: {result.changed}; SHA-256: {result.content_hash}")
        for document in result.documents:
            print(f"Source: {document.source}")
            print(f"Tenant: {document.tenant_id}; groups: {sorted(document.allowed_groups)}")
            print(document.text)


if __name__ == "__main__":
    main()
