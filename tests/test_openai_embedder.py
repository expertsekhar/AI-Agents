from unittest.mock import MagicMock

import pytest

from agent_core.semantic_retrieval import OpenAIEmbedder


def test_openai_embedder_batches_and_orders_results(monkeypatch):
    pytest.importorskip("openai")
    import openai

    fake_client = MagicMock()
    fake_client.embeddings.create.side_effect = [
        MagicMock(data=[
            MagicMock(index=1, embedding=[0.0, 1.0]),
            MagicMock(index=0, embedding=[1.0, 0.0]),
        ]),
        MagicMock(data=[MagicMock(index=0, embedding=[0.5, 0.5])]),
    ]
    monkeypatch.setattr(openai, "OpenAI", MagicMock(return_value=fake_client))
    embedder = OpenAIEmbedder(api_key="test-key", batch_size=2)
    assert embedder.embed(["a", "b", "c"]) == [[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]]
    assert fake_client.embeddings.create.call_count == 2


def test_openai_embedder_rejects_invalid_batch_size():
    with pytest.raises(ValueError, match="batch_size"):
        OpenAIEmbedder.__new__(OpenAIEmbedder).__init__(batch_size=0)
