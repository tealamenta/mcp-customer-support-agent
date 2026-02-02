import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path


class TestKnowledgeBase:
    @patch('mcp_agent.rag.knowledge_base.chromadb')
    @patch('mcp_agent.rag.knowledge_base.embedding_functions')
    def test_init(self, mock_embed, mock_chroma):
        from mcp_agent.rag.knowledge_base import KnowledgeBase
        
        mock_chroma.PersistentClient.return_value = MagicMock()
        
        kb = KnowledgeBase()
        assert kb.knowledge_dir == Path("data/knowledge")
    
    @patch('mcp_agent.rag.knowledge_base.chromadb')
    @patch('mcp_agent.rag.knowledge_base.embedding_functions')
    def test_load(self, mock_embed, mock_chroma):
        from mcp_agent.rag.knowledge_base import KnowledgeBase
        
        mock_client = MagicMock()
        mock_chroma.PersistentClient.return_value = mock_client
        
        kb = KnowledgeBase()
        result = kb.load()
        
        assert result == kb
        mock_client.get_or_create_collection.assert_called_once()
    
    @patch('mcp_agent.rag.knowledge_base.chromadb')
    @patch('mcp_agent.rag.knowledge_base.embedding_functions')
    def test_search(self, mock_embed, mock_chroma):
        from mcp_agent.rag.knowledge_base import KnowledgeBase
        
        mock_collection = MagicMock()
        mock_collection.query.return_value = {
            "documents": [["Test content"]],
            "metadatas": [[{"source": "test", "section": 0}]],
            "distances": [[0.5]]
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
