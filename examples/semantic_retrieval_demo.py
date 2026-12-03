"""Run with: python -m examples.semantic_retrieval_demo

This demo uses deterministic toy embeddings so it runs offline. Replace the
embedder with a model-backed implementation for genuine semantic retrieval.
"""
from agent_core.retrieval import Document
from agent_core.semantic_retrieval import SemanticRetriever


class DemoEmbedder:
    def embed(self, texts):
        vectors = []
        for text in texts:
            text = text.lower()
            if any(term in text for term in ("solar", "sun", "photovoltaic")):
                vectors.append([1.0, 0.0, 0.0])
            elif any(term in text for term in ("finance", "invoice", "payment")):
                vectors.append([0.0, 1.0, 0.0])
            else:
                vectors.append([0.0, 0.0, 1.0])
        return vectors


def main():
    documents = [
        Document("energy-1", "Photovoltaic solar panels convert sunlight into electricity.", "Energy Guide"),
        Document("finance-1", "Invoices and payments are reconciled by the finance team.", "Finance Guide"),
        Document("ops-1", "Operational teams maintain equipment and safety procedures.", "Operations Guide"),
    ]
    retriever = SemanticRetriever(documents, DemoEmbedder())
    for result in retriever.search("sunlight photovoltaic power", top_k=2):
        print(f"{result.score:.3f} | {result.document.source} | {result.document.text}")


if __name__ == "__main__":
    main()
