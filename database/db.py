
import sqlite3
from pathlib import Path

# Database file location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "stockwise.db"


# Connect to database
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# Create products table
def create_tables():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                purchase_price REAL NOT NULL DEFAULT 0,
                selling_price REAL NOT NULL DEFAULT 0,
                quantity INTEGER NOT NULL DEFAULT 0,
                minimum_stock INTEGER NOT NULL DEFAULT 5,
                supplier TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def insert_sample_products():
    sample_products = [
        ("Laptop", "Electronics", 40000, 45000, 25, 10, "Dell"),
        ("Mouse", "Accessories", 300, 500, 8, 15, "Logitech"),
        ("Keyboard", "Accessories", 500, 800, 40, 10, "HP"),
        ("Monitor", "Electronics", 6500, 8000, 5, 12, "Samsung"),
        ("Printer", "Electronics", 10000, 12000, 20, 5, "Canon")
    ]

    with get_connection() as connection:
        connection.executemany("""
            INSERT INTO products
            (product_name, category, purchase_price,
             selling_price, quantity, minimum_stock, supplier)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, sample_products)

def add_sample_products_if_empty():
    with get_connection() as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        if count == 0:
            insert_sample_products()

def get_all_products():
    with get_connection() as connection:
        products = connection.execute(
            "SELECT * FROM products"
        ).fetchall()

    return products

def add_more_sample_products():
    sample_products = [
        ("Rice", "Grocery", 50, 65, 100, 20, "ABC Foods"),
        ("Cooking Oil", "Grocery", 120, 150, 40, 10, "Fortune"),
        ("Wheat Flour", "Grocery", 35, 45, 60, 15, "Aashirvaad"),
        ("Sugar", "Grocery", 40, 50, 50, 10, "Local Supplier"),
        ("Toor Dal", "Grocery", 100, 125, 35, 10, "ABC Foods"),

        ("Notebook", "Stationery", 35, 50, 100, 20, "Classmate"),
        ("Pen", "Stationery", 5, 10, 200, 30, "Cello"),
        ("Pencil", "Stationery", 3, 5, 150, 25, "Nataraj"),
        ("School Bag", "Stationery", 400, 600, 25, 5, "Skybags"),
        ("Printer Paper", "Stationery", 180, 220, 30, 8, "JK Paper"),

        ("T-Shirt", "Clothing", 250, 400, 40, 10, "Fashion Hub"),
        ("Jeans", "Clothing", 700, 1000, 20, 5, "Denim Store"),
        ("Shirt", "Clothing", 500, 750, 30, 8, "Fashion Hub"),
        ("Saree", "Clothing", 900, 1300, 15, 5, "Silk House"),
        ("Jacket", "Clothing", 800, 1200, 12, 4, "Fashion Hub"),

        ("Office Chair", "Furniture", 2500, 3500, 10, 3, "Furni World"),
        ("Dining Table", "Furniture", 8000, 11000, 5, 2, "Furni World"),
        ("Bookshelf", "Furniture", 3000, 4200, 8, 2, "Wood House"),
        ("Study Table", "Furniture", 3500, 4800, 7, 2, "Wood House"),
        ("Sofa", "Furniture", 12000, 16000, 4, 1, "Furni World"),

        ("Pressure Cooker", "Home & Kitchen", 1200, 1600, 15, 4, "Prestige"),
        ("Water Bottle", "Home & Kitchen", 150, 220, 50, 10, "Milton"),
        ("Mixer Grinder", "Home & Kitchen", 2200, 3000, 8, 2, "Preethi"),
        ("Frying Pan", "Home & Kitchen", 450, 650, 20, 5, "Hawkins"),
        ("Storage Container", "Home & Kitchen", 200, 300, 35, 8, "Home Store")
    ]

    with get_connection() as connection:
        existing = {
            row["product_name"]
            for row in connection.execute(
                "SELECT product_name FROM products"
            ).fetchall()
        }

        new_products = [
            product for product in sample_products
            if product[0] not in existing
        ]

        connection.executemany("""
            INSERT INTO products
            (product_name, category, purchase_price,
             selling_price, quantity, minimum_stock, supplier)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, new_products)

