from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


class TestKnowledgeBase:
    @patch("mcp_agent.rag.knowledge_base.chromadb")
    @patch("mcp_agent.rag.knowledge_base.embedding_functions")
    def test_init(self, mock_embed, mock_chroma):
        from mcp_agent.rag.knowledge_base import KnowledgeBase

        mock_chroma.PersistentClient.return_value = MagicMock()

        kb = KnowledgeBase()
        assert kb.knowledge_dir == Path("data/knowledge")

    @patch("mcp_agent.rag.knowledge_base.chromadb")
    @patch("mcp_agent.rag.knowledge_base.embedding_functions")
    def test_load(self, mock_embed, mock_chroma):
        from mcp_agent.rag.knowledge_base import KnowledgeBase

        mock_client = MagicMock()
        mock_chroma.PersistentClient.return_value = mock_client

        kb = KnowledgeBase()
        result = kb.load()

        assert result == kb
        mock_client.get_or_create_collection.assert_called_once()

    @patch("mcp_agent.rag.knowledge_base.chromadb")
    @patch("mcp_agent.rag.knowledge_base.embedding_functions")
    def test_search(self, mock_embed, mock_chroma):
        from mcp_agent.rag.knowledge_base import KnowledgeBase

        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            "documents": [["Test content"]],
            "metadatas": [[{"source": "test", "section": 0}]],
            "distances": [[0.5]],
        }

        mock_client = MagicMock()
        mock_client.get_or_create_collection.return_value = mock_collection
        mock_chroma.PersistentClient.return_value = mock_client

        kb = KnowledgeBase()
        kb.load()
        results = kb.search("test query")

        assert len(results) == 1
        assert results[0]["content"] == "Test content"
        assert results[0]["source"] == "test"


@pytest.mark.integration
def test_index_and_search_real_knowledge_base(tmp_path):
    """Real ChromaDB + embedding model on the repository's policy files (network on first run)."""
    pytest.importorskip("chromadb")
    pytest.importorskip("sentence_transformers")
    from mcp_agent.rag.knowledge_base import KnowledgeBase

    kb = KnowledgeBase(knowledge_dir="data/knowledge", chroma_path=tmp_path / "chroma").load()
    n_sections = kb.index_documents()
    assert n_sections > 0

    results = kb.search("How long do I have to return an item?", n_results=3)
    assert len(results) == 3
    assert any(r["source"] in {"faq", "refund_policy"} for r in results)
