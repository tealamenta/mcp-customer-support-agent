"""Rule-based orchestrator: keyword intent classification, then routing to the tool servers.

There is no LLM in the loop: intents are matched on keywords (English and French) and the
responses are templated strings built from the tool results.
"""

import re
import time
from dataclasses import dataclass, field
from enum import Enum

from mcp_agent.config.logging_config import logger
from mcp_agent.config.tracking import tracker
from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
from mcp_agent.mcp_servers.database_server import DatabaseMCPServer
from mcp_agent.mcp_servers.rag_server import RAGMCPServer


class Intent(Enum):
    CHECK_ORDER = "check_order"
    TRACK_PACKAGE = "track_package"
    REQUEST_REFUND = "request_refund"
    CANCEL_ORDER = "cancel_order"
    GENERAL_QUESTION = "general_question"
    UNKNOWN = "unknown"


@dataclass
class AgentResponse:
    intent: Intent
    response: str
    actions_taken: list[dict] = field(default_factory=list)
    context: dict = field(default_factory=dict)


class CustomerSupportAgent:
    def __init__(self):
        logger.info("Initializing Customer Support Agent")
        self.db_server = DatabaseMCPServer()
        self.rag_server = RAGMCPServer()
        self.actions_server = ActionsMCPServer(db=self.db_server)
        self.conversation_history: list[dict] = []
        logger.info("Agent initialized successfully")

    def classify_intent(self, message: str) -> Intent:
        message_lower = message.lower()

        if any(word in message_lower for word in ["refund", "money back", "remboursement"]):
            return Intent.REQUEST_REFUND
        elif any(word in message_lower for word in ["cancel", "annuler"]):
            return Intent.CANCEL_ORDER
        elif any(
            word in message_lower
            for word in ["track", "where is", "shipping", "delivery", "où est", "ou est", "livraison"]
        ):
            return Intent.TRACK_PACKAGE
        elif any(word in message_lower for word in ["order", "commande", "status"]):
            return Intent.CHECK_ORDER
        elif any(word in message_lower for word in ["policy", "how", "what", "return", "question"]):
            return Intent.GENERAL_QUESTION
        else:
            return Intent.UNKNOWN

    def extract_order_id(self, message: str) -> int | None:
        patterns = [r"#(\d+)", r"order\s*(\d+)", r"commande\s*(\d+)", r"num[eé]ro\s*(\d+)"]
        for pattern in patterns:
            match = re.search(pattern, message.lower())
            if match:
                return int(match.group(1))
        return None

    def handle_check_order(self, message: str) -> AgentResponse:
        order_id = self.extract_order_id(message)

        if not order_id:
            return AgentResponse(
                intent=Intent.CHECK_ORDER,
                response=(
                    "I'd be happy to check your order status. "
                    "Could you please provide your order number? (e.g., #12345)"
                ),
            )

        order = self.db_server.get_order(order_id)

        if not order:
            return AgentResponse(
                intent=Intent.CHECK_ORDER,
                response=f"I couldn't find order #{order_id}. Please verify the order number and try again.",
            )

        response = f"""Here's the status of your order #{order_id}:

- Product: {order["product_name"]}
- Quantity: {order["quantity"]}
- Total: ${order["total"]:.2f}
- Status: {order["status"].upper()}
- Order Date: {order["created_at"][:10]}"""

        if order["tracking_number"]:
            response += f"\n- Tracking: {order['tracking_number']}"

        logger.info(f"Order lookup: #{order_id} - Status: {order['status']}")
        return AgentResponse(intent=Intent.CHECK_ORDER, response=response, context={"order": order})

    def handle_track_package(self, message: str) -> AgentResponse:
        order_id = self.extract_order_id(message)

        if not order_id:
            return AgentResponse(
                intent=Intent.TRACK_PACKAGE,
                response="To track your package, please provide your order number (e.g., #12345)",
            )

        order = self.db_server.get_order(order_id)

        if not order:
            return AgentResponse(
                intent=Intent.TRACK_PACKAGE,
                response=f"I couldn't find order #{order_id}. Please check the order number.",
            )

        if order["tracking_number"]:
            response = f"""Your order #{order_id} tracking information:

- Status: {order["status"].upper()}
- Tracking Number: {order["tracking_number"]}
- Track here: https://tracking.example.com/{order["tracking_number"]}"""
        elif order["status"] in ["pending", "confirmed"]:
            response = (
                f"Your order #{order_id} is being processed and hasn't shipped yet. "
                f"Status: {order['status'].upper()}. You'll receive a tracking number once it ships."
            )
        else:
            response = f"Order #{order_id} status: {order['status'].upper()}. No tracking information available."

        logger.info(f"Track package: #{order_id}")
        return AgentResponse(intent=Intent.TRACK_PACKAGE, response=response, context={"order": order})

    def handle_refund_request(self, message: str) -> AgentResponse:
        order_id = self.extract_order_id(message)

        if not order_id:
            policy = self.rag_server.search_policies("refund eligibility process", n_results=2)
            policy_text = policy[0]["content"][:300] if policy else ""
            return AgentResponse(
                intent=Intent.REQUEST_REFUND,
                response=(
                    "I can help you with a refund. Please provide your order number (e.g., #12345).\n\n"
                    f"Quick Policy Info:\n{policy_text}..."
                ),
            )

        order = self.db_server.get_order_for_refund(order_id)

        if not order:
            return AgentResponse(
                intent=Intent.REQUEST_REFUND,
                response=f"I couldn't find order #{order_id}. Please verify the order number.",
            )

        if not order["refund_eligible"]:
            return AgentResponse(
                intent=Intent.REQUEST_REFUND,
                response=(
                    f"Unfortunately, order #{order_id} is not eligible for refund. Current status: {order['status']}."
                ),
                context={"order": order},
            )

        result = self.actions_server.process_refund(order_id, reason="Customer requested")

        if result["success"]:
            self.actions_server.send_notification(
                email=order["customer_email"],
                subject=f"Refund Processed - Order #{order_id}",
                message=f"Your refund of ${result['refund_amount']:.2f} has been processed.",
            )

            response = f"""[REFUND PROCESSED]

- Order: #{order_id}
- Product: {order["product_name"]}
- Refund Amount: ${result["refund_amount"]:.2f}

The refund will appear on your original payment method within 5-7 business days.
A confirmation email has been sent to {order["customer_email"]}."""

            logger.info(f"Refund processed: #{order_id} - ${result['refund_amount']:.2f}")
            return AgentResponse(
                intent=Intent.REQUEST_REFUND,
                response=response,
                actions_taken=[{"action": "refund", "order_id": order_id, "amount": result["refund_amount"]}],
                context={"order": order},
            )
        else:
            logger.error(f"Refund failed: #{order_id} - {result['error']}")
            return AgentResponse(
                intent=Intent.REQUEST_REFUND,
                response=f"I encountered an issue processing your refund: {result['error']}.",
                context={"order": order, "error": result["error"]},
            )

    def handle_cancel_order(self, message: str) -> AgentResponse:
        order_id = self.extract_order_id(message)

        if not order_id:
            return AgentResponse(
                intent=Intent.CANCEL_ORDER,
                response="To cancel an order, please provide your order number (e.g., #12345)",
            )

        order = self.db_server.get_order(order_id)

        if not order:
            return AgentResponse(
                intent=Intent.CANCEL_ORDER,
                response=f"I couldn't find order #{order_id}. Please verify the order number.",
            )

        result = self.actions_server.cancel_order(order_id, reason="Customer requested")

        if result["success"]:
            self.actions_server.send_notification(
                email=order["customer_email"],
                subject=f"Order Cancelled - #{order_id}",
                message=f"Your order #{order_id} has been cancelled as requested.",
            )

            logger.info(f"Order cancelled: #{order_id}")
            return AgentResponse(
                intent=Intent.CANCEL_ORDER,
                response=(
                    f"[ORDER CANCELLED] Order #{order_id} has been cancelled. "
                    f"A confirmation email has been sent to {order['customer_email']}."
                ),
                actions_taken=[{"action": "cancel", "order_id": order_id}],
            )
        else:
            logger.warning(f"Cancel failed: #{order_id} - {result['error']}")
            return AgentResponse(
                intent=Intent.CANCEL_ORDER,
                response=(
                    f"I couldn't cancel order #{order_id}: {result['error']}. "
                    "If the order has already shipped, you can request a refund after delivery."
                ),
                context={"order": order, "error": result["error"]},
            )

    def handle_general_question(self, message: str) -> AgentResponse:
        results = self.rag_server.search_policies(message, n_results=3)

        if not results:
            return AgentResponse(
                intent=Intent.GENERAL_QUESTION,
                response="I couldn't find specific information about that. Could you please rephrase your question?",
            )

        context = "\n\n".join([f"[{r['source'].replace('_', ' ').title()}]\n{r['content']}" for r in results[:2]])

        logger.info(f"General question: {message[:50]}...")
        return AgentResponse(intent=Intent.GENERAL_QUESTION, response=f"Here's what I found:\n\n{context}")

    def process(self, message: str) -> AgentResponse:
        start_time = time.time()

        self.conversation_history.append({"role": "user", "content": message})
        intent = self.classify_intent(message)

        handlers = {
            Intent.CHECK_ORDER: self.handle_check_order,
            Intent.TRACK_PACKAGE: self.handle_track_package,
            Intent.REQUEST_REFUND: self.handle_refund_request,
            Intent.CANCEL_ORDER: self.handle_cancel_order,
            Intent.GENERAL_QUESTION: self.handle_general_question,
            Intent.UNKNOWN: self.handle_general_question,
        }

        handler = handlers.get(intent, self.handle_general_question)
        response = handler(message)

        self.conversation_history.append({"role": "assistant", "content": response.response})

        # Track metrics
        latency = time.time() - start_time
        tracker.log_request(
            intent=response.intent.value,
            message=message,
            response=response.response,
            latency=latency,
            actions=len(response.actions_taken) if response.actions_taken else 0,
        )

        return response


def create_agent() -> CustomerSupportAgent:
    return CustomerSupportAgent()
