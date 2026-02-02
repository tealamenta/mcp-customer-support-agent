import pytest
from unittest.mock import MagicMock, patch
from mcp_agent.agent.orchestrator import CustomerSupportAgent, Intent, AgentResponse, create_agent


class TestIntentClassification:
    def test_refund_intent(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.classify_intent("I want a refund") == Intent.REQUEST_REFUND
        assert agent.classify_intent("money back please") == Intent.REQUEST_REFUND
        assert agent.classify_intent("remboursement") == Intent.REQUEST_REFUND
    
    def test_cancel_intent(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.classify_intent("cancel my order") == Intent.CANCEL_ORDER
        assert agent.classify_intent("annuler") == Intent.CANCEL_ORDER
    
    def test_track_intent(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.classify_intent("where is my package") == Intent.TRACK_PACKAGE
        assert agent.classify_intent("track order") == Intent.TRACK_PACKAGE
        assert agent.classify_intent("shipping status") == Intent.TRACK_PACKAGE
        assert agent.classify_intent("delivery info") == Intent.TRACK_PACKAGE
    
    def test_check_order_intent(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.classify_intent("order status") == Intent.CHECK_ORDER
        assert agent.classify_intent("my commande") == Intent.CHECK_ORDER
    
    def test_general_question_intent(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.classify_intent("what is your return policy") == Intent.GENERAL_QUESTION
        assert agent.classify_intent("how do I") == Intent.GENERAL_QUESTION
    
    def test_unknown_intent(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.classify_intent("hello there") == Intent.UNKNOWN


class TestOrderIdExtraction:
    def test_extract_with_hash(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.extract_order_id("order #12345") == 12345
    
    def test_extract_without_hash(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.extract_order_id("order 12345") == 12345
    
    def test_extract_commande(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.extract_order_id("commande 999") == 999
    
    def test_extract_numero(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.extract_order_id("numero 123") == 123
    
    def test_extract_none(self):
        agent = CustomerSupportAgent.__new__(CustomerSupportAgent)
        assert agent.extract_order_id("I need help") is None


class TestAgentResponse:
    def test_agent_response_defaults(self):
        response = AgentResponse(intent=Intent.CHECK_ORDER, response="test")
        assert response.actions_taken == []
        assert response.context == {}


class TestAgentHandlers:
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_check_order_no_id(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_check_order("check my order")
        
        assert "provide" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_check_order_found(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 5, "product_name": "Test", "quantity": 1,
            "total": 99.99, "status": "delivered",
            "tracking_number": "TRK123", "created_at": "2024-01-15T10:00:00"
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_check_order("order #5")
        
        assert "99.99" in response.response
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_check_order_not_found(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = None
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_check_order("order #999")
        
        assert "couldn't find" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_track_package_no_id(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_track_package("track my package")
        
        assert "provide" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_track_with_tracking(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 5, "status": "shipped", "tracking_number": "TRK999"
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_track_package("track #5")
        
        assert "TRK999" in response.response
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_track_pending(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 5, "status": "pending", "tracking_number": None
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_track_package("track #5")
        
        assert "hasn't shipped" in response.response
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_track_other_status(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 5, "status": "cancelled", "tracking_number": None
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_track_package("track #5")
        
        assert "CANCELLED" in response.response
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_refund_no_id(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag_instance = MagicMock()
        mock_rag_instance.search_policies.return_value = [{"content": "30 days refund"}]
        mock_rag.return_value = mock_rag_instance
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_refund_request("I want refund")
        
        assert "provide" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_refund_success(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order_for_refund.return_value = {
            "id": 3, "customer_email": "test@email.com",
            "product_name": "Test", "status": "delivered",
            "refund_eligible": True, "refund_amount": 79.99
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions_instance = MagicMock()
        mock_actions_instance.process_refund.return_value = {"success": True, "refund_amount": 79.99}
        mock_actions.return_value = mock_actions_instance
        
        agent = CustomerSupportAgent()
        response = agent.handle_refund_request("refund #3")
        
        assert "REFUND PROCESSED" in response.response
        assert len(response.actions_taken) > 0
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_refund_not_eligible(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order_for_refund.return_value = {
            "id": 3, "status": "cancelled", "refund_eligible": False
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_refund_request("refund #3")
        
        assert "not eligible" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_refund_failed(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order_for_refund.return_value = {
            "id": 3, "customer_email": "t@e.com", "product_name": "T",
            "status": "delivered", "refund_eligible": True, "refund_amount": 50
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions_instance = MagicMock()
        mock_actions_instance.process_refund.return_value = {"success": False, "error": "Failed"}
        mock_actions.return_value = mock_actions_instance
        
        agent = CustomerSupportAgent()
        response = agent.handle_refund_request("refund #3")
        
        assert "issue" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_cancel_no_id(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_cancel_order("cancel order")
        
        assert "provide" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_cancel_success(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 2, "customer_email": "test@email.com", "status": "pending"
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions_instance = MagicMock()
        mock_actions_instance.cancel_order.return_value = {"success": True}
        mock_actions.return_value = mock_actions_instance
        
        agent = CustomerSupportAgent()
        response = agent.handle_cancel_order("cancel #2")
        
        assert "CANCELLED" in response.response
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_cancel_failed(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 2, "customer_email": "t@e.com", "status": "shipped"
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions_instance = MagicMock()
        mock_actions_instance.cancel_order.return_value = {"success": False, "error": "Shipped"}
        mock_actions.return_value = mock_actions_instance
        
        agent = CustomerSupportAgent()
        response = agent.handle_cancel_order("cancel #2")
        
        assert "couldn't cancel" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_general_found(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag_instance = MagicMock()
        mock_rag_instance.search_policies.return_value = [
            {"content": "Return within 30 days", "source": "policy"}
        ]
        mock_rag.return_value = mock_rag_instance
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_general_question("return policy")
        
        assert "30 days" in response.response
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_handle_general_not_found(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag_instance = MagicMock()
        mock_rag_instance.search_policies.return_value = []
        mock_rag.return_value = mock_rag_instance
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.handle_general_question("aliens?")
        
        assert "couldn't find" in response.response.lower()
    
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_process_routes_correctly(self, mock_actions, mock_rag, mock_db):
        mock_db_instance = MagicMock()
        mock_db_instance.get_order.return_value = {
            "id": 1, "product_name": "Test", "quantity": 1,
            "total": 50, "status": "pending",
            "tracking_number": None, "created_at": "2024-01-01T00:00:00"
        }
        mock_db.return_value = mock_db_instance
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = CustomerSupportAgent()
        response = agent.process("order #1")
        
        assert response.intent == Intent.CHECK_ORDER


class TestCreateAgent:
    @patch('mcp_agent.agent.orchestrator.DatabaseMCPServer')
    @patch('mcp_agent.agent.orchestrator.RAGMCPServer')
    @patch('mcp_agent.agent.orchestrator.ActionsMCPServer')
    def test_create_agent(self, mock_actions, mock_rag, mock_db):
        mock_db.return_value = MagicMock()
        mock_rag.return_value = MagicMock()
        mock_actions.return_value = MagicMock()
        
        agent = create_agent()
        assert agent is not None
