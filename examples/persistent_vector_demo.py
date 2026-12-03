"""Small local demo of persistent vector storage using deterministic vectors."""
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_core.retrieval import Document
from agent_core.semantic_retrieval import FunctionEmbedder, SemanticRetriever, SQLiteVectorStore


def main() -> None:
    embedder = FunctionEmbedder(
        lambda texts: [
            [1.0, 0.0] if "policy" in text.lower() else [0.0, 1.0]
            for text in texts
        ]
    )
    docs = [
        Document("policy", "Privileged access requires approval.", "policy.md"),
        Document("energy", "Solar panels generate renewable energy.", "energy.md"),
    ]
    with TemporaryDirectory() as folder:
        with SQLiteVectorStore(Path(folder) / "vectors.sqlite") as store:
            retriever = SemanticRetriever(docs, embedder, store)
            for hit in retriever.search("access policy", top_k=2):
                print(f"{hit.document.source}: {hit.score:.3f} - {hit.document.text}")


if __name__ == "__main__":
    main()
