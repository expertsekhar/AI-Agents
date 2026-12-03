"""A tiny retrieval-augmented generation retrieval demonstration."""

from agent_core.retrieval import Document, SimpleRetriever


def main() -> None:
    knowledge = [
        Document("policy-1", "Employees must obtain manager approval before external data sharing.", "Information Security Policy"),
        Document("policy-2", "Production services require monitoring, backups, and incident escalation.", "Operations Standard"),
        Document("guide-1", "A retrieval system indexes documents and ranks relevant passages for a query.", "RAG Guide"),
    ]
    retriever = SimpleRetriever(knowledge)
    for hit in retriever.search("approval for sharing data externally", top_k=2):
        print(f"{hit.score:.3f} | {hit.document.source} | {hit.document.text}")


if __name__ == "__main__":
    main()
