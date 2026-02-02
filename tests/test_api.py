import pytest
from mcp_agent.config.tracking import MetricsTracker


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
