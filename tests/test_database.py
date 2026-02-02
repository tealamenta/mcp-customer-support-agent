import pytest
from mcp_agent.database.models import Customer, Product, Order, Base, init_db, get_session


class TestModels:
    def test_customer_model(self):
        customer = Customer(id=1, email="test@email.com", name="Test User")
        assert customer.email == "test@email.com"
        assert customer.name == "Test User"
    
    def test_product_model(self):
        product = Product(id=1, name="Test Product", price=99.99, stock=10)
        assert product.name == "Test Product"
        assert product.price == 99.99
    
    def test_order_model(self):
        order = Order(id=1, customer_id=1, product_id=1, quantity=2, total=199.98, status="pending")
        assert order.quantity == 2
        assert order.status == "pending"
    
    def test_base_metadata(self):
        assert Base.metadata is not None
