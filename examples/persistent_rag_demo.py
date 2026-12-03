"""Offline demonstration of persistent hybrid RAG."""
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_core.persistent_rag import PersistentRAGIndex


class DemoEmbedder:
    """Deterministic toy embedder; replace with OpenAIEmbedder for real semantics."""

    def embed(self, texts):
        return [
            [float("solar" in text.lower()), float("safety" in text.lower()),
             float("policy" in text.lower()), 1.0]
            for text in texts
        ]


def main():
    with TemporaryDirectory() as folder:
        root = Path(folder)
        source = root / "site-policy.md"
        source.write_text(
            "# Site Safety Policy\nSolar installation teams must follow the safety "
            "checklist and report hazards.", encoding="utf-8"
        )
        with PersistentRAGIndex(root / "knowledge.sqlite", DemoEmbedder()) as index:
            print("Ingestion:", index.ingest(source, "demo-tenant", frozenset({"operations"})))
            for hit in index.search("solar safety checklist", "demo-tenant", {"operations"}):
                print(f"{hit['score']:.3f} {hit['citation']} {hit['text']}")


if __name__ == "__main__":
    main()
