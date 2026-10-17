from mcp_agent.config.logging_config import LOG_DIR, setup_logging
from mcp_agent.config.settings import CONFIG, Config
from mcp_agent.config.tracking import AgentMetrics, MetricsTracker, RequestMetrics


class TestConfig:
    def test_config_defaults(self):
        config = Config()
        assert config.embedding_model == "all-MiniLM-L6-v2"
        assert config.api_port == 8000

    def test_config_reads_env(self, monkeypatch):
        monkeypatch.setenv("DB_PATH", "/tmp/other.db")
        monkeypatch.setenv("API_PORT", "9001")
        config = Config()
        assert str(config.db_path) == "/tmp/other.db"
        assert config.api_port == 9001

    def test_config_paths(self):
        config = Config()
        assert "support.db" in str(config.db_path)
        assert "knowledge" in str(config.knowledge_dir)

    def test_config_singleton(self):
        assert CONFIG.embedding_model == "all-MiniLM-L6-v2"


class TestLogging:
    def test_setup_logging(self):
        logger = setup_logging("test")
        assert logger.name == "test"

    def test_log_dir_exists(self):
        assert LOG_DIR.exists()


class TestMetricsTracker:
    def test_init(self):
        tracker = MetricsTracker()
        assert tracker.metrics.total_requests == 0
        assert tracker.metrics.errors == 0

    def test_log_request(self):
        tracker = MetricsTracker()
        tracker.log_request("check_order", "test", "response", 0.5, 0, True)
        assert tracker.metrics.total_requests == 1
        assert tracker.metrics.intents["check_order"] == 1

    def test_log_request_with_error(self):
        tracker = MetricsTracker()
        tracker.log_request("test", "msg", "resp", 0.1, 0, False)
        assert tracker.metrics.errors == 1

    def test_get_summary(self):
        tracker = MetricsTracker()
        tracker.log_request("test", "msg", "resp", 0.1)
        summary = tracker.get_summary()
        assert "metrics" in summary
        assert "stats" in summary
        assert summary["stats"]["total_requests"] == 1

    def test_request_metrics_dataclass(self):
        metric = RequestMetrics(
            timestamp="2024-01-01",
            intent="test",
            message_length=10,
            response_length=50,
            latency_ms=100.0,
            actions_taken=0,
            success=True,
        )
        assert metric.intent == "test"

    def test_agent_metrics_dataclass(self):
        metrics = AgentMetrics()
        assert metrics.total_requests == 0
        assert metrics.avg_latency_ms == 0.0
