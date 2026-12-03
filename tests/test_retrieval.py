from agent_core.retrieval import Document, SimpleRetriever


def test_retriever_ranks_relevant_document():
    retriever = SimpleRetriever([
        Document("a", "Manager approval is required for sharing information.", "policy"),
        Document("b", "Backups are tested every month.", "operations"),
    ])
    results = retriever.search("approval for sharing information")
    assert results[0].document.doc_id == "a"


def test_retriever_rejects_invalid_top_k():
    import pytest
    with pytest.raises(ValueError):
        SimpleRetriever([]).search("anything", top_k=0)
