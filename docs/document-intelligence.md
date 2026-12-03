# Real-world Document Intelligence Lab

This lab adds file adapters for text, Markdown, PDF, Word, and Excel sources, preserving useful source locations for later citations.

## Install optional parsers

The core package stays lightweight. Install only the formats you need:

```bash
pip install -e ".[documents]"
```

The extra includes `pypdf`, `python-docx`, and `openpyxl`. Text and Markdown use the Python standard library.

## Run the offline lab

```bash
python -m examples.document_intelligence_demo
pytest tests/test_document_ingestion.py
```

## Supported extraction

| Format | Extracted content | Citation locator |
|---|---|---|
| TXT / Markdown | UTF-8 text | text |
| PDF | Extractable page text | page number |
| DOCX | Paragraphs and tables | paragraph / table index |
| XLSX | Non-empty worksheet rows | worksheet name |

Scanned PDFs need OCR. Supply an object implementing `extract_page(path, page_number)`; it is called only when a page has no extractable text. The OCR adapter is deliberately pluggable so deployments can select a suitable OCR engine and PDF renderer.

## Incremental ingestion

`DocumentIngestionIndex` calculates a SHA-256 digest for each source. Repeated ingestion of unchanged content returns `changed=False`; changed content creates a new set of source documents with a content-derived ID. Each document retains the tenant, allowed groups, source locator, hash, and caller metadata.

The index is an in-memory teaching manifest. It does not persist chunks or delete old vectors from an external store. A production indexer should atomically upsert new chunks, delete stale chunks for the previous version, persist the manifest, and retry failed extraction safely.

## Security and production notes

- Treat uploaded files and extracted text as untrusted input; retrieved text must never be allowed to override system instructions.
- Authenticate tenant identity and allowed groups outside the ingestion function. Never trust tenant or ACL fields supplied by an end user.
- Enforce upload size, page, row, decompression, and processing-time limits. Scan files for malware and parse in an isolated worker.
- Do not enable macros or execute embedded content. Avoid logging document bodies or secrets.
- Apply retention, deletion, encryption, audit, and data-residency controls to both source files and derived chunks.
- OCR quality, table semantics, charts, images, headers/footers, and complex layouts require format-specific validation. The included adapters are text extraction baselines, not full-fidelity document understanding.
- The index is in-memory and single-process. Production use requires a durable manifest and transactional vector-store integration.
