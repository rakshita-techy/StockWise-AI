
from database.db import get_connection


def add_product(
    product_name,
    category,
    purchase_price,
    selling_price,
    quantity,
    minimum_stock,
    supplier
):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO products (
                product_name,
                category,
                purchase_price,
                selling_price,
                quantity,
                minimum_stock,
                supplier
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                product_name,
                category,
                purchase_price,
                selling_price,
                quantity,
                minimum_stock,
                supplier
            )
        )

    return True
