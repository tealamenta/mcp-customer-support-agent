import pytest
from unittest.mock import MagicMock, patch


class TestDatabaseMCPServer:
    @patch('mcp_agent.mcp_servers.database_server.create_engine')
    @patch('mcp_agent.mcp_servers.database_server.sessionmaker')
    def test_init(self, mock_sessionmaker, mock_engine):
        from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
        server = DatabaseMCPServer()
        assert server is not None
    
    @patch('mcp_agent.mcp_servers.database_server.create_engine')
    @patch('mcp_agent.mcp_servers.database_server.sessionmaker')
    def test_get_order_not_found(self, mock_sessionmaker, mock_engine):
        from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
        
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_sessionmaker.return_value.return_value = mock_session
        
        server = DatabaseMCPServer()
        result = server.get_order(999)
        assert result is None
    
    @patch('mcp_agent.mcp_servers.database_server.create_engine')
    @patch('mcp_agent.mcp_servers.database_server.sessionmaker')
    def test_get_customer_orders_not_found(self, mock_sessionmaker, mock_engine):
        from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
        
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_sessionmaker.return_value.return_value = mock_session
        
        server = DatabaseMCPServer()
        result = server.get_customer_orders("notfound@email.com")
        assert result == []
    
    @patch('mcp_agent.mcp_servers.database_server.create_engine')
    @patch('mcp_agent.mcp_servers.database_server.sessionmaker')
    def test_update_order_status_success(self, mock_sessionmaker, mock_engine):
        from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
        
        mock_order = MagicMock()
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = mock_order
        mock_sessionmaker.return_value.return_value = mock_session
        
        server = DatabaseMCPServer()
        result = server.update_order_status(1, "shipped")
        
        assert result == True
        assert mock_order.status == "shipped"
    
    @patch('mcp_agent.mcp_servers.database_server.create_engine')
    @patch('mcp_agent.mcp_servers.database_server.sessionmaker')
    def test_update_order_status_not_found(self, mock_sessionmaker, mock_engine):
        from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
        
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_sessionmaker.return_value.return_value = mock_session
        
        server = DatabaseMCPServer()
        result = server.update_order_status(999, "shipped")
        assert result == False
    
    @patch('mcp_agent.mcp_servers.database_server.create_engine')
    @patch('mcp_agent.mcp_servers.database_server.sessionmaker')
    def test_get_order_for_refund_not_found(self, mock_sessionmaker, mock_engine):
        from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
        
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_sessionmaker.return_value.return_value = mock_session
        
        server = DatabaseMCPServer()
        server.get_order = MagicMock(return_value=None)
        
        result = server.get_order_for_refund(999)
        assert result is None


class TestRAGMCPServer:
    @patch('mcp_agent.mcp_servers.rag_server.KnowledgeBase')
    def test_init(self, mock_kb):
        from mcp_agent.mcp_servers.rag_server import RAGMCPServer
        server = RAGMCPServer()
        assert server is not None
    
    @patch('mcp_agent.mcp_servers.rag_server.KnowledgeBase')
    def test_search_policies(self, mock_kb_class):
        mock_kb = MagicMock()
        mock_kb.search.return_value = [{"content": "Test", "source": "test", "distance": 0.1}]
        mock_kb_class.return_value = mock_kb
        
        from mcp_agent.mcp_servers.rag_server import RAGMCPServer
        server = RAGMCPServer()
        results = server.search_policies("refund")
        
        assert len(results) > 0
    
    @patch('mcp_agent.mcp_servers.rag_server.KnowledgeBase')
    def test_get_refund_policy(self, mock_kb_class):
        mock_kb = MagicMock()
        mock_kb.search.return_value = [{"content": "Refund policy content", "source": "policy"}]
        mock_kb_class.return_value = mock_kb
        
        from mcp_agent.mcp_servers.rag_server import RAGMCPServer
        server = RAGMCPServer()
        result = server.get_refund_policy()
        
        assert "Refund" in result
    
    @patch('mcp_agent.mcp_servers.rag_server.KnowledgeBase')
    def test_get_shipping_info(self, mock_kb_class):
        mock_kb = MagicMock()
        mock_kb.search.return_value = [{"content": "Shipping info", "source": "shipping"}]
        mock_kb_class.return_value = mock_kb
        
        from mcp_agent.mcp_servers.rag_server import RAGMCPServer
        server = RAGMCPServer()
        result = server.get_shipping_info()
        
        assert "Shipping" in result


class TestActionsMCPServer:
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_init(self, mock_db):
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        assert server.action_log == []
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_send_notification(self, mock_db):
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        
        result = server.send_notification("test@email.com", "Subject", "Message")
        
        assert result["success"] == True
        assert len(server.action_log) == 1
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_process_refund_not_found(self, mock_db_class):
        mock_db = MagicMock()
        mock_db.get_order_for_refund.return_value = None
        mock_db_class.return_value = mock_db
        
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        result = server.process_refund(999)
        
        assert result["success"] == False
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_process_refund_not_eligible(self, mock_db_class):
        mock_db = MagicMock()
        mock_db.get_order_for_refund.return_value = {"refund_eligible": False, "status": "cancelled"}
        mock_db_class.return_value = mock_db
        
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        result = server.process_refund(1)
        
        assert result["success"] == False
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_process_refund_success(self, mock_db_class):
        mock_db = MagicMock()
        mock_db.get_order_for_refund.return_value = {
            "id": 1, "customer_email": "t@e.com",
            "refund_eligible": True, "refund_amount": 50.0, "status": "delivered"
        }
        mock_db.update_order_status.return_value = True
        mock_db_class.return_value = mock_db
        
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        result = server.process_refund(1)
        
        assert result["success"] == True
        assert result["refund_amount"] == 50.0
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_cancel_order_not_found(self, mock_db_class):
        mock_db = MagicMock()
        mock_db.get_order.return_value = None
        mock_db_class.return_value = mock_db
        
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        result = server.cancel_order(999)
        
        assert result["success"] == False
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_cancel_order_already_shipped(self, mock_db_class):
        mock_db = MagicMock()
        mock_db.get_order.return_value = {"id": 1, "status": "shipped"}
        mock_db_class.return_value = mock_db
        
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        result = server.cancel_order(1)
        
        assert result["success"] == False
    
    @patch('mcp_agent.mcp_servers.actions_server.DatabaseMCPServer')
    def test_cancel_order_success(self, mock_db_class):
        mock_db = MagicMock()
        mock_db.get_order.return_value = {"id": 1, "status": "pending"}
        mock_db.update_order_status.return_value = True
        mock_db_class.return_value = mock_db
        
        from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
        server = ActionsMCPServer()
        result = server.cancel_order(1)
        
        assert result["success"] == True
