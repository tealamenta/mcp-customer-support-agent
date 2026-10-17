"""Populate the SQLite database with a small, deterministic demo dataset."""

import random
from datetime import UTC, datetime, timedelta

from mcp_agent.database.models import Customer, Order, Product, get_session, init_db

RANDOM_SEED = 42
N_ORDERS = 15


def seed_database(db_path=None, seed: int = RANDOM_SEED):
    engine = init_db(db_path)
    session = get_session(engine)
    rng = random.Random(seed)

    # Clear existing data
    session.query(Order).delete()
    session.query(Customer).delete()
    session.query(Product).delete()

    # Products
    products = [
        Product(id=1, name="Wireless Headphones", price=79.99, stock=50),
        Product(id=2, name="Smart Watch", price=199.99, stock=30),
        Product(id=3, name="Bluetooth Speaker", price=49.99, stock=100),
        Product(id=4, name="USB-C Hub", price=39.99, stock=75),
        Product(id=5, name="Laptop Stand", price=29.99, stock=60),
    ]
    session.add_all(products)

    # Customers
    customers = [
        Customer(id=1, email="alice@email.com", name="Alice Martin"),
        Customer(id=2, email="bob@email.com", name="Bob Dupont"),
        Customer(id=3, email="claire@email.com", name="Claire Bernard"),
        Customer(id=4, email="david@email.com", name="David Leroy"),
        Customer(id=5, email="emma@email.com", name="Emma Petit"),
    ]
    session.add_all(customers)

    # Orders
    statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    orders = []
    for i in range(1, N_ORDERS + 1):
        product = rng.choice(products)
        customer = rng.choice(customers)
        status = rng.choice(statuses)
        tracking = f"TRK{rng.randint(100000, 999999)}" if status in ["shipped", "delivered"] else None
        quantity = rng.randint(1, 3)

        orders.append(
            Order(
                id=i,
                customer_id=customer.id,
                product_id=product.id,
                quantity=quantity,
                total=round(product.price * quantity, 2),
                status=status,
                tracking_number=tracking,
                created_at=datetime.now(UTC) - timedelta(days=rng.randint(1, 30)),
            )
        )
    session.add_all(orders)

    session.commit()
    session.close()
    engine.dispose()
    print(f"Database seeded: {len(products)} products, {len(customers)} customers, {len(orders)} orders")


if __name__ == "__main__":
    seed_database()
