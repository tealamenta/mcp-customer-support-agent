from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from mcp_agent.agent.orchestrator import AgentResponse, Intent


class TestAPIImports:
    def test_app_import(self):
        from mcp_agent.api.app import app

        assert app.title == "MCP Customer Support Agent API"

    def test_root_response(self):
        from mcp_agent.api.app import root

        result = root()
        assert result["status"] == "ok"

    def test_metrics_response(self):
        from mcp_agent.api.app import metrics

        result = metrics()
        assert "stats" in result


class TestAPIHealth:
    def test_health_response(self):
        from mcp_agent.api.app import health

        result = health()
        assert "status" in result
        assert "total_requests" in result
        assert "avg_latency_ms" in result


def _fake_agent():
    agent = MagicMock()
    agent.process.return_value = AgentResponse(intent=Intent.CHECK_ORDER, response="Order #1: PENDING")
    agent.db_server.get_order.side_effect = lambda order_id: {"id": 1, "status": "pending"} if order_id == 1 else None
    return agent


class TestAPIEndpoints:
    """End-to-end HTTP tests with the orchestrator replaced by a mock (no database, no ChromaDB)."""

    def test_chat_endpoint(self):
        from mcp_agent.api import app as app_module

        with (
            patch("mcp_agent.agent.orchestrator.create_agent", return_value=_fake_agent()),
            TestClient(app_module.app) as client,
        ):
            r = client.post("/chat", json={"message": "order #1"})

        assert r.status_code == 200
        body = r.json()
        assert body["intent"] == "check_order"
        assert "PENDING" in body["response"]
        assert body["latency_ms"] >= 0

    def test_get_order_found_and_missing(self):
        from mcp_agent.api import app as app_module

        with (
            patch("mcp_agent.agent.orchestrator.create_agent", return_value=_fake_agent()),
            TestClient(app_module.app) as client,
        ):
            assert client.get("/orders/1").status_code == 200
            assert client.get("/orders/999").status_code == 404

    def test_chat_without_agent_returns_503(self):
        from mcp_agent.api import app as app_module

        app_module.agent = None
        client = TestClient(app_module.app)  # no lifespan: agent stays None
        assert client.post("/chat", json={"message": "hi"}).status_code == 503
