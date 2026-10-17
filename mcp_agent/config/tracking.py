"""In-memory request metrics, dumped to ``metrics/metrics_<date>.json`` on API shutdown."""

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

METRICS_DIR = Path(os.getenv("METRICS_DIR", "metrics"))
METRICS_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class RequestMetrics:
    timestamp: str
    intent: str
    message_length: int
    response_length: int
    latency_ms: float
    actions_taken: int
    success: bool


@dataclass
class AgentMetrics:
    total_requests: int = 0
    avg_latency_ms: float = 0.0
    intents: dict[str, int] = field(default_factory=dict)
    actions_executed: int = 0
    errors: int = 0


class MetricsTracker:
    def __init__(self):
        self.history: list[RequestMetrics] = []
        self.metrics = AgentMetrics()
        self.metrics_file = METRICS_DIR / f"metrics_{datetime.now(UTC).strftime('%Y%m%d')}.json"

    def log_request(
        self, intent: str, message: str, response: str, latency: float, actions: int = 0, success: bool = True
    ):
        metric = RequestMetrics(
            timestamp=datetime.now(UTC).isoformat(),
            intent=intent,
            message_length=len(message),
            response_length=len(response),
            latency_ms=latency * 1000,
            actions_taken=actions,
            success=success,
        )
        self.history.append(metric)

        # Update aggregates
        self.metrics.total_requests += 1
        self.metrics.intents[intent] = self.metrics.intents.get(intent, 0) + 1
        self.metrics.actions_executed += actions
        if not success:
            self.metrics.errors += 1

        # Update avg latency
        total_latency = sum(m.latency_ms for m in self.history)
        self.metrics.avg_latency_ms = total_latency / len(self.history)

    def get_summary(self) -> dict:
        return {
            "metrics": asdict(self.metrics),
            "recent_requests": [asdict(m) for m in self.history[-10:]],
            "stats": {
                "total_requests": self.metrics.total_requests,
                "error_rate": self.metrics.errors / max(1, self.metrics.total_requests),
                "avg_latency_ms": round(self.metrics.avg_latency_ms, 2),
                "top_intents": dict(sorted(self.metrics.intents.items(), key=lambda x: -x[1])[:5]),
            },
        }

    def save(self):
        with open(self.metrics_file, "w") as f:
            json.dump(self.get_summary(), f, indent=2)


tracker = MetricsTracker()
