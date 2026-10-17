"""Policy retrieval over the ChromaDB knowledge base, exposed as an in-process tool server."""

from mcp_agent.rag.knowledge_base import KnowledgeBase


class RAGMCPServer:
    """Tool server for retrieval operations (plain Python class, no MCP transport)."""

    def __init__(self):
        self.kb = KnowledgeBase()
        self.kb.load()

    def search_policies(self, query: str, n_results: int = 3) -> list[dict]:
        """Search company policies and FAQ"""
        return self.kb.search(query, n_results)

    def get_refund_policy(self) -> str:
        """Get full refund policy"""
        results = self.kb.search("refund policy eligibility", n_results=5)
        return "\n\n".join([r["content"] for r in results])

    def get_shipping_info(self) -> str:
        """Get shipping information"""
        results = self.kb.search("shipping delivery tracking", n_results=3)
        return "\n\n".join([r["content"] for r in results])


# Tool schemas (documentation only, see database_server.py).
RAG_TOOLS = [
    {
        "name": "search_policies",
        "description": "Search company policies, FAQ, and documentation",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search query"}},
            "required": ["query"],
        },
    },
    {
        "name": "get_refund_policy",
        "description": "Get the company refund policy",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "name": "get_shipping_info",
        "description": "Get shipping and delivery information",
        "parameters": {"type": "object", "properties": {}},
    },
]
