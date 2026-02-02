# MCP Customer Support Agent

Autonomous customer support agent using MCP (Model Context Protocol), RAG, and Agentic AI.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Tests](https://img.shields.io/badge/Tests-70%20passed-green.svg)
![Coverage](https://img.shields.io/badge/Coverage-80%25-green.svg)

## Results

| Metric | Value |
|--------|-------|
| Tests | 70 passed |
| Coverage | 80% |
| Intents | 6 (check_order, track, refund, cancel, general, unknown) |
| MCP Servers | 3 (Database, RAG, Actions) |

## Architecture
```
User Message
     │
     ▼
┌─────────────────────────────────────────────────┐
│              Agent Orchestrator                  │
│         (Intent Classification + Routing)        │
└─────────────────────────────────────────────────┘
     │              │              │
     ▼              ▼              ▼
┌─────────┐  ┌─────────┐  ┌─────────┐
│   MCP   │  │   MCP   │  │   MCP   │
│Database │  │   RAG   │  │ Actions │
│ Server  │  │ Server  │  │ Server  │
└─────────┘  └─────────┘  └─────────┘
     │              │              │
     ▼              ▼              ▼
  SQLite      ChromaDB      Refund/Cancel
  Orders      Policies      Notifications
```

## Features

| Feature | Description |
|---------|-------------|
| Check Order | Query order status by ID |
| Track Package | Get tracking information |
| Request Refund | Process refunds with eligibility check |
| Cancel Order | Cancel pending orders |
| General Questions | RAG-powered FAQ answers |
| Monitoring | Latency, requests, error tracking |

## Installation
```bash
git clone https://github.com/yourusername/mcp-customer-support-agent.git
cd mcp-customer-support-agent
pip install -e .
```

## Quick Start
```bash
# 1. Seed database
python run.py seed

# 2. Index knowledge base
python run.py index

# 3. Run demo
python run.py demo
```

## Usage

### Interactive Demo
```
$ python run.py demo

You: What's the status of order #5?
Agent [check_order]:
Here's the status of your order #5:
- Product: Laptop Stand
- Total: $89.97
- Status: DELIVERED

You: I want a refund for order #3
Agent [request_refund]:
[REFUND PROCESSED]
- Order: #3
- Refund Amount: $79.99
```

### API Server
```bash
python run.py api
```

**Endpoints:**

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Status |
| GET | `/health` | Health + metrics |
| GET | `/metrics` | Full metrics |
| POST | `/chat` | Send message |
| GET | `/orders/{id}` | Get order |

### Docker
```bash
docker-compose up
```

## MCP Servers

### Database Server
- `get_order(order_id)` - Get order details
- `get_customer_orders(email)` - Get all customer orders
- `update_order_status(order_id, status)` - Update status
- `get_order_for_refund(order_id)` - Check refund eligibility

### RAG Server
- `search_policies(query)` - Search knowledge base
- `get_refund_policy()` - Get refund policy
- `get_shipping_info()` - Get shipping info

### Actions Server
- `process_refund(order_id)` - Execute refund
- `cancel_order(order_id)` - Cancel order
- `send_notification(email, subject, message)` - Send email

## Project Structure
```
mcp-customer-support-agent/
├── mcp_agent/
│   ├── agent/
│   │   └── orchestrator.py      # Main agent logic
│   ├── api/
│   │   └── app.py               # FastAPI endpoints
│   ├── config/
│   │   ├── settings.py          # Configuration
│   │   ├── logging_config.py    # Logging
│   │   └── tracking.py          # Metrics
│   ├── database/
│   │   ├── models.py            # SQLAlchemy models
│   │   └── seed.py              # Sample data
│   ├── mcp_servers/
│   │   ├── database_server.py   # DB operations
│   │   ├── rag_server.py        # RAG operations
│   │   └── actions_server.py    # Action execution
│   └── rag/
│       └── knowledge_base.py    # ChromaDB + embeddings
├── data/
│   ├── database/                # SQLite DB
│   └── knowledge/               # Markdown policies
├── tests/                       # 70 tests, 80% coverage
├── Dockerfile
├── docker-compose.yml
├── Makefile
└── run.py
```

## Testing
```bash
# Run tests
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=mcp_agent --cov-report=term-missing
```

## Tech Stack

| Component | Technology |
|-----------|------------|
| Agent | Custom orchestrator |
| Database | SQLite + SQLAlchemy |
| RAG | ChromaDB + Sentence-Transformers |
| API | FastAPI |
| Monitoring | Custom metrics + logging |

## References

- [MCP Protocol](https://modelcontextprotocol.io/)
- [ChromaDB](https://www.trychroma.com/)
- [Sentence-Transformers](https://www.sbert.net/)

## License

MIT

## Author

tealamenta. - AI/ML Engineer
