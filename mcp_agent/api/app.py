from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict
from contextlib import asynccontextmanager

agent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
    from mcp_agent.agent.orchestrator import create_agent
    from mcp_agent.config.logging_config import logger
    logger.info("Starting MCP Customer Support Agent API")
    agent = create_agent()
    yield
    from mcp_agent.config.tracking import tracker
    tracker.save()
    logger.info("Shutting down API")


app = FastAPI(
    title="MCP Customer Support Agent API",
    version="1.0.0",
    lifespan=lifespan
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    intent: str
    response: str
    actions_taken: Optional[List[Dict]] = None
    latency_ms: Optional[float] = None


@app.get("/")
def root():
    return {"status": "ok", "service": "mcp-customer-support-agent"}


@app.get("/health")
def health():
    from mcp_agent.config.tracking import tracker
    return {
        "status": "healthy",
        "agent_loaded": agent is not None,
        "total_requests": tracker.metrics.total_requests,
        "avg_latency_ms": round(tracker.metrics.avg_latency_ms, 2),
        "error_rate": round(tracker.metrics.errors / max(1, tracker.metrics.total_requests), 4)
    }


@app.get("/metrics")
def metrics():
    from mcp_agent.config.tracking import tracker
    return tracker.get_summary()


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not loaded")
    
    import time
    start = time.time()
    result = agent.process(request.message)
    latency = (time.time() - start) * 1000
    
    return ChatResponse(
        intent=result.intent.value,
        response=result.response,
        actions_taken=result.actions_taken,
        latency_ms=round(latency, 2)
    )


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not loaded")
    
    order = agent.db_server.get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order
