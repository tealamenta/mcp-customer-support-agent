"""Refund / cancellation / notification actions, exposed as an in-process tool server."""

from datetime import UTC, datetime

from mcp_agent.mcp_servers.database_server import DatabaseMCPServer


class ActionsMCPServer:
    """Tool server for side-effecting actions (plain Python class, no MCP transport).

    ``db`` lets the orchestrator share one database session with this server, so that
    status updates made here are visible to subsequent lookups.
    """

    def __init__(self, db: DatabaseMCPServer | None = None):
        self.db = db if db is not None else DatabaseMCPServer()
        self.action_log: list[dict] = []

    def process_refund(self, order_id: int, reason: str = "") -> dict:
        """Process a refund for an order"""
        order = self.db.get_order_for_refund(order_id)

        if not order:
            return {"success": False, "error": "Order not found"}

        if not order["refund_eligible"]:
            return {"success": False, "error": f"Order not eligible for refund. Status: {order['status']}"}

        # Update order status
        self.db.update_order_status(order_id, "refunded")

        # Log action
        action = {
            "type": "refund",
            "order_id": order_id,
            "amount": order["refund_amount"],
            "reason": reason,
            "timestamp": datetime.now(UTC).isoformat(),
        }
        self.action_log.append(action)

        return {
            "success": True,
            "order_id": order_id,
            "refund_amount": order["refund_amount"],
            "customer_email": order["customer_email"],
            "message": f"Refund of ${order['refund_amount']:.2f} processed for order #{order_id}",
        }

    def cancel_order(self, order_id: int, reason: str = "") -> dict:
        """Cancel an order"""
        order = self.db.get_order(order_id)

        if not order:
            return {"success": False, "error": "Order not found"}

        if order["status"] in ["shipped", "delivered", "cancelled", "refunded"]:
            return {"success": False, "error": f"Cannot cancel order with status: {order['status']}"}

        self.db.update_order_status(order_id, "cancelled")

        action = {"type": "cancel", "order_id": order_id, "reason": reason, "timestamp": datetime.now(UTC).isoformat()}
        self.action_log.append(action)

        return {"success": True, "order_id": order_id, "message": f"Order #{order_id} has been cancelled"}

    def send_notification(self, email: str, subject: str, message: str) -> dict:
        """Record an email notification. Simulated: nothing is actually sent."""
        action = {"type": "email", "to": email, "subject": subject, "timestamp": datetime.now(UTC).isoformat()}
        self.action_log.append(action)

        return {"success": True, "message": f"Email sent to {email}: {subject}"}


# Tool schemas (documentation only, see database_server.py).
ACTIONS_TOOLS = [
    {
        "name": "process_refund",
        "description": "Process a refund for an order. Only use after confirming eligibility.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "integer", "description": "The order ID"},
                "reason": {"type": "string", "description": "Reason for refund"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "cancel_order",
        "description": "Cancel a pending or confirmed order",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "integer", "description": "The order ID"},
                "reason": {"type": "string", "description": "Reason for cancellation"},
            },
            "required": ["order_id"],
        },
    },
    {
        "name": "send_notification",
        "description": "Send email notification to customer",
        "parameters": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "description": "Customer email"},
                "subject": {"type": "string", "description": "Email subject"},
                "message": {"type": "string", "description": "Email body"},
            },
            "required": ["email", "subject", "message"],
        },
    },
]
