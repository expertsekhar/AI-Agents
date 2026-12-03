from pathlib import Path

import pytest

from agent_core.document_ingestion import DocumentIngestionIndex, extract_sections


def test_text_ingestion_retains_tenant_metadata_and_hash(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text("# Access Policy\nOnly approved users.", encoding="utf-8")
    result = DocumentIngestionIndex().ingest(
        path, "tenant-1", frozenset({"security"}), {"owner": "risk"}
    )
    assert result.changed is True
    assert len(result.documents) == 1
    doc = result.documents[0]
    assert doc.tenant_id == "tenant-1"
    assert doc.allowed_groups == frozenset({"security"})
    assert doc.metadata["owner"] == "risk"
    assert doc.metadata["content_sha256"] == result.content_hash
    assert doc.source == "policy.md#text"


def test_unchanged_file_is_skipped_and_changed_file_replaced(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("first version", encoding="utf-8")
    index = DocumentIngestionIndex()
    first = index.ingest(path, "tenant-a")
    second = index.ingest(path, "tenant-a")
    assert first.changed is True
    assert second.changed is False
    assert second.content_hash == first.content_hash
    path.write_text("second version", encoding="utf-8")
    third = index.ingest(path, "tenant-a")
    assert third.changed is True
    assert third.content_hash != first.content_hash
    assert third.documents[0].doc_id != first.documents[0].doc_id


def test_unsupported_extension_and_missing_file_are_clear(tmp_path):
    unknown = tmp_path / "data.csv"
    unknown.write_text("a,b", encoding="utf-8")
    with pytest.raises(ValueError, match="Unsupported"):
        extract_sections(unknown)
    with pytest.raises(FileNotFoundError):
        extract_sections(tmp_path / "missing.txt")


def test_tenant_is_required(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("text", encoding="utf-8")
    with pytest.raises(ValueError, match="tenant_id"):
        DocumentIngestionIndex().ingest(path, " ")
