"""Tests against a real (temporary) SQLite database: seeding and the database/actions servers."""

import pytest

from mcp_agent.database.seed import N_ORDERS, seed_database
from mcp_agent.mcp_servers.actions_server import ActionsMCPServer
from mcp_agent.mcp_servers.database_server import DatabaseMCPServer


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "support.db"
    seed_database(db_path=path)
    return path


@pytest.fixture
def server(db_path):
    server = DatabaseMCPServer(db_path)
    yield server
    server.close()


def test_seed_is_deterministic(tmp_path):
    seed_database(db_path=tmp_path / "a.db")
    seed_database(db_path=tmp_path / "b.db")
    sa, sb = DatabaseMCPServer(tmp_path / "a.db"), DatabaseMCPServer(tmp_path / "b.db")
    a = [sa.get_order(i) for i in range(1, N_ORDERS + 1)]
    b = [sb.get_order(i) for i in range(1, N_ORDERS + 1)]
    sa.close()
    sb.close()
    for x, y in zip(a, b, strict=True):
        x.pop("created_at")
        y.pop("created_at")
    assert a == b


def test_seeded_orders_are_consistent(server):
    orders = [server.get_order(i) for i in range(1, N_ORDERS + 1)]
    assert all(o is not None for o in orders)
    assert server.get_order(N_ORDERS + 1) is None
    for order in orders:
        assert order["customer_email"].endswith("@email.com")
        has_tracking = order["tracking_number"] is not None
        assert has_tracking == (order["status"] in {"shipped", "delivered"})


def test_get_customer_orders(server):
    all_orders = [server.get_order(i) for i in range(1, N_ORDERS + 1)]
    email = all_orders[0]["customer_email"]
    expected = sorted(o["id"] for o in all_orders if o["customer_email"] == email)
    assert sorted(o["id"] for o in server.get_customer_orders(email)) == expected
    assert server.get_customer_orders("nobody@email.com") == []


def test_refund_is_visible_through_shared_session(server):
    actions = ActionsMCPServer(db=server)
    eligible = next(
        server.get_order_for_refund(i)
        for i in range(1, N_ORDERS + 1)
        if server.get_order_for_refund(i)["refund_eligible"]
    )

    result = actions.process_refund(eligible["id"], reason="test")

    assert result["success"]
    assert result["refund_amount"] == eligible["total"]
    assert server.get_order(eligible["id"])["status"] == "refunded"
    assert server.get_order_for_refund(eligible["id"])["refund_eligible"] is False


def test_cancel_pending_order(server):
    actions = ActionsMCPServer(db=server)
    pending = next(server.get_order(i) for i in range(1, N_ORDERS + 1) if server.get_order(i)["status"] == "pending")

    assert actions.cancel_order(pending["id"])["success"]
    assert server.get_order(pending["id"])["status"] == "cancelled"
    assert actions.cancel_order(pending["id"])["success"] is False
