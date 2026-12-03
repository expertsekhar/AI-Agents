"""Offline demo of chunking, hybrid retrieval, access checks, and citations."""
from agent_core.knowledge import (
    HybridKnowledgeBase,
    KnowledgeDocument,
    build_grounded_prompt,
    ingest_documents,
)


class DemoEmbedder:
    """Deterministic toy vectors for illustrating the embedder contract only."""
    def embed(self, texts):
        return [
            [float("policy" in text.lower()), float("security" in text.lower()),
             float("finance" in text.lower())]
            for text in texts
        ]


def main() -> None:
    docs = [
        KnowledgeDocument(
            "policy-001",
            "The information security policy requires access reviews every quarter. "
            "Privileged access must be approved by the designated owner.",
            "information-security-policy.pdf",
            "demo-company",
            frozenset({"security", "admin"}),
            {"version": "2.1"},
        ),
        KnowledgeDocument(
            "finance-001",
            "Finance teams reconcile approved invoices monthly and retain evidence.",
            "finance-controls.docx",
            "demo-company",
            frozenset({"finance"}),
        ),
    ]
    kb = HybridKnowledgeBase(ingest_documents(docs, chunk_size=120, overlap=20), DemoEmbedder())
    hits = kb.search(
        "Who approves privileged access?",
        tenant_id="demo-company",
        groups={"security"},
        top_k=3,
    )
    print(build_grounded_prompt("Who approves privileged access?", hits))


if __name__ == "__main__":
    main()
