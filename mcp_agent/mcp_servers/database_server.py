"""Order/customer lookups over SQLite, exposed as an in-process tool server."""

from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from mcp_agent.config.settings import CONFIG
from mcp_agent.database.models import Customer, Order


class DatabaseMCPServer:
    """Tool server for database operations (plain Python class, no MCP transport)."""

    def __init__(self, db_path: str | Path | None = None):
        self.engine = create_engine(f"sqlite:///{Path(db_path or CONFIG.db_path)}")
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def close(self) -> None:
        self.session.close()
        self.engine.dispose()

    def get_order(self, order_id: int) -> dict | None:
        """Get order by ID"""
        order = self.session.query(Order).filter(Order.id == order_id).first()
        if not order:
            return None

        return {
            "id": order.id,
            "customer_id": order.customer_id,
            "customer_name": order.customer.name if order.customer else None,
            "customer_email": order.customer.email if order.customer else None,
            "product_name": order.product.name if order.product else None,
            "quantity": order.quantity,
            "total": order.total,
            "status": order.status,
            "tracking_number": order.tracking_number,
            "created_at": order.created_at.isoformat() if order.created_at else None,
        }

    def get_customer_orders(self, customer_email: str) -> list[dict]:
        """Get all orders for a customer"""
        customer = self.session.query(Customer).filter(Customer.email == customer_email).first()
        if not customer:
            return []

        orders = []
        for order in customer.orders:
            orders.append(
                {
                    "id": order.id,
                    "product_name": order.product.name if order.product else None,
                    "total": order.total,
                    "status": order.status,
                    "tracking_number": order.tracking_number,
                    "created_at": order.created_at.isoformat() if order.created_at else None,
                }
            )
        return orders

    def update_order_status(self, order_id: int, new_status: str) -> bool:
        """Update order status"""
        order = self.session.query(Order).filter(Order.id == order_id).first()
        if not order:
            return False

        order.status = new_status
        self.session.commit()
        return True

    def get_order_for_refund(self, order_id: int) -> dict | None:
        """Check if order is eligible for refund"""
        order = self.get_order(order_id)
        if not order:
            return None

        # Check eligibility
        eligible = order["status"] in ["delivered", "shipped", "confirmed"]

        return {**order, "refund_eligible": eligible, "refund_amount": order["total"] if eligible else 0}


# Tool schemas (JSON-schema style, MCP/function-calling format). Documentation only:
# no LLM or MCP client consumes them in this repository.
DATABASE_TOOLS = [
    {
        "name": "get_order",
        "description": "Get order details by order ID",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "integer", "description": "The order ID"}},
            "required": ["order_id"],
        },
    },
    {
        "name": "get_customer_orders",
        "description": "Get all orders for a customer by email",
        "parameters": {
            "type": "object",
            "properties": {"customer_email": {"type": "string", "description": "Customer email"}},
            "required": ["customer_email"],
        },
    },
    {
        "name": "get_order_for_refund",
        "description": "Check if an order is eligible for refund",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "integer", "description": "The order ID"}},
            "required": ["order_id"],
        },
    },
]
