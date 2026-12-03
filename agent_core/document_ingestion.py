"""Optional file adapters and incremental ingestion for enterprise RAG."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

from .knowledge import KnowledgeDocument


class OCRAdapter(Protocol):
    """Plug-in contract for OCR engines; implementations own PDF rendering."""

    def extract_page(self, path: Path, page_number: int) -> str: ...


@dataclass(frozen=True)
class ExtractedSection:
    text: str
    locator: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class IngestionResult:
    source: str
    content_hash: str
    documents: tuple[KnowledgeDocument, ...]
    changed: bool


SUPPORTED_EXTENSIONS = {".txt", ".md", ".markdown", ".pdf", ".docx", ".xlsx"}


def _read_text(path: Path) -> list[ExtractedSection]:
    text = path.read_text(encoding="utf-8-sig")
    return [ExtractedSection(text, "text", {"format": path.suffix.lower().lstrip(".")})]


def _read_pdf(path: Path, ocr: OCRAdapter | None) -> list[ExtractedSection]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ImportError("PDF ingestion requires the optional 'pypdf' dependency.") from exc
    sections = []
    for page_number, page in enumerate(PdfReader(str(path)).pages, start=1):
        text = (page.extract_text() or "").strip()
        if not text and ocr is not None:
            text = ocr.extract_page(path, page_number).strip()
        if text:
            sections.append(ExtractedSection(
                text, f"page={page_number}",
                {"format": "pdf", "page": str(page_number)},
            ))
    return sections


def _read_docx(path: Path) -> list[ExtractedSection]:
    try:
        from docx import Document as DocxDocument
    except ImportError as exc:
        raise ImportError("DOCX ingestion requires the optional 'python-docx' dependency.") from exc
    document = DocxDocument(str(path))
    sections = []
    for index, paragraph in enumerate(document.paragraphs, start=1):
        text = paragraph.text.strip()
        if text:
            sections.append(ExtractedSection(
                text, f"paragraph={index}",
                {"format": "docx", "paragraph": str(index)},
            ))
    for table_index, table in enumerate(document.tables, start=1):
        rows = [" | ".join(cell.text.strip() for cell in row.cells) for row in table.rows]
        text = "\n".join(row for row in rows if row.strip(" |"))
        if text:
            sections.append(ExtractedSection(
                text, f"table={table_index}",
                {"format": "docx", "table": str(table_index)},
            ))
    return sections


def _read_xlsx(path: Path) -> list[ExtractedSection]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise ImportError("XLSX ingestion requires the optional 'openpyxl' dependency.") from exc
    workbook = load_workbook(path, read_only=True, data_only=True)
    sections = []
    try:
        for sheet in workbook.worksheets:
            rows = []
            for row in sheet.iter_rows(values_only=True):
                values = [str(value).strip() for value in row if value is not None and str(value).strip()]
                if values:
                    rows.append(" | ".join(values))
            if rows:
                sections.append(ExtractedSection(
                    "\n".join(rows), f"sheet={sheet.title}",
                    {"format": "xlsx", "sheet": sheet.title},
                ))
    finally:
        workbook.close()
    return sections


def extract_sections(path: str | Path, ocr: OCRAdapter | None = None) -> list[ExtractedSection]:
    """Extract text while retaining page, paragraph, table, or worksheet locators."""
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    suffix = source.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported document type: {suffix or '[no extension]'}")
    if suffix in {".txt", ".md", ".markdown"}:
        return _read_text(source)
    if suffix == ".pdf":
        return _read_pdf(source, ocr)
    if suffix == ".docx":
        return _read_docx(source)
    return _read_xlsx(source)


class DocumentIngestionIndex:
    """In-memory source manifest that skips unchanged files and replaces changed ones.

    Persist the manifest and chunks in a durable database/vector store for production.
    """

    def __init__(self) -> None:
        self._sources: dict[str, IngestionResult] = {}

    @staticmethod
    def _hash(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()

    def ingest(
        self,
        path: str | Path,
        tenant_id: str,
        allowed_groups: frozenset[str] = frozenset(),
        metadata: dict[str, str] | None = None,
        ocr: OCRAdapter | None = None,
    ) -> IngestionResult:
        source_path = Path(path)
        if not tenant_id.strip():
            raise ValueError("tenant_id is required.")
        source = str(source_path.resolve())
        content_hash = self._hash(source_path)
        previous = self._sources.get(source)
        if previous and previous.content_hash == content_hash:
            return IngestionResult(source, content_hash, previous.documents, False)

        sections = extract_sections(source_path, ocr)
        base_metadata = dict(metadata or {})
        documents = tuple(
            KnowledgeDocument(
                doc_id=f"{hashlib.sha256(source.encode()).hexdigest()[:8]}::{content_hash[:16]}::{index}",
                text=section.text,
                source=f"{source_path.name}#{section.locator}",
                tenant_id=tenant_id,
                allowed_groups=allowed_groups,
                metadata={
                    **base_metadata,
                    **section.metadata,
                    "content_sha256": content_hash,
                    "source_path": source,
                },
            )
            for index, section in enumerate(sections)
            if section.text.strip()
        )
        result = IngestionResult(source, content_hash, documents, True)
        self._sources[source] = result
        return result

    def remove(self, path: str | Path) -> bool:
        """Remove a source from this in-memory manifest; return whether it existed."""
        return self._sources.pop(str(Path(path).resolve()), None) is not None

    def list_sources(self) -> tuple[str, ...]:
        return tuple(sorted(self._sources))
