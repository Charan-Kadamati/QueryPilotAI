"""Deterministic database generator for QueryPilot AI.

Creates the production SQLite database (`backend/data/querypilot.db`) and
optionally regenerates `database/mysql_seed.sql` with identical synthetic data.
"""

from __future__ import annotations

import argparse
import os
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BASE_DIR.parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "querypilot.db"
DEFAULT_MYSQL_SEED_PATH = REPO_ROOT / "database" / "mysql_seed.sql"

FIRST_NAMES = [
    "Aarav", "Aditi", "Ananya", "Arjun", "Bhavna", "Chirag", "Deepak", "Divya",
    "Elena", "Farhan", "Gaurav", "Hannah", "Ishaan", "Jaya", "Kabir", "Kavya",
    "Liam", "Maya", "Nikhil", "Nisha", "Oliver", "Pallavi", "Pranav", "Priya",
    "Rahul", "Rhea", "Rohan", "Sanya", "Siddharth", "Sophia", "Tanvi", "Varun",
    "Vikram", "Zara", "Meera", "Karan", "Sneha", "Neha", "Dev", "Tara",
]

LAST_NAMES = [
    "Sharma", "Patel", "Reddy", "Nair", "Verma", "Iyer", "Mehta", "Gupta",
    "Rao", "Kulkarni", "Menon", "Singh", "Kapoor", "Joshi", "Bhat", "Desai",
    "Chen", "Kim", "Walker", "Bennett", "Hayes", "Brooks", "Foster", "Reed",
    "Morris", "Cooper", "Morgan", "Hughes", "Sullivan", "Carter",
]

CITIES_AND_COUNTRIES = [
    ("Bengaluru", "India"),
    ("Mumbai", "India"),
    ("Hyderabad", "India"),
    ("Pune", "India"),
    ("Chennai", "India"),
    ("New Delhi", "India"),
    ("New York", "USA"),
    ("Austin", "USA"),
    ("Seattle", "USA"),
    ("San Jose", "USA"),
    ("London", "UK"),
    ("Manchester", "UK"),
    ("Toronto", "Canada"),
    ("Singapore", "Singapore"),
    ("Berlin", "Germany"),
    ("Sydney", "Australia"),
]

CATEGORIES = [
    "Electronics",
    "Home & Kitchen",
    "Apparel",
    "Sports & Outdoors",
    "Books & Media",
    "Beauty & Personal Care",
    "Office Supplies",
    "Toys & Games",
    "Automotive",
    "Health & Wellness",
]

PRODUCT_TEMPLATES: dict[str, list[tuple[str, float]]] = {
    "Electronics": [
        ("Wireless Noise-Cancelling Headphones", 149.99),
        ("USB-C Mechanical Keyboard", 89.50),
        ("4K Ultra HD Webcam", 119.00),
        ("Portable SSD 1TB", 109.99),
        ("Smart Fitness Watch", 199.00),
        ("Bluetooth Travel Speaker", 59.99),
        ("GaN Fast Charger 65W", 39.99),
        ("Ergonomic Wireless Mouse", 49.50),
        ("27-Inch IPS Monitor", 279.00),
        ("Smart Home Wi-Fi Plug Set", 34.99),
    ],
    "Home & Kitchen": [
        ("Stainless Steel Pour-Over Kettle", 44.99),
        ("Digital Air Fryer 5L", 119.95),
        ("Ceramic Nonstick Skillet", 54.00),
        ("HEPA Air Purifier", 159.00),
        ("Bamboo Cutting Board Set", 29.99),
        ("Espresso Milk Frother", 24.50),
        ("Insulated French Press", 38.00),
        ("Cast Iron Dutch Oven", 89.99),
        ("LED Desk Ambient Lamp", 42.00),
        ("Vacuum Food Sealer", 69.99),
    ],
    "Apparel": [
        ("Merino Wool Crewneck Sweater", 78.00),
        ("Waterproof Commuter Jacket", 129.00),
        ("Organic Cotton Chino Pants", 64.50),
        ("Breathable Running T-Shirt", 28.00),
        ("Classic Denim Jacket", 94.00),
        ("Thermal Fleece Pullover", 52.00),
        ("Linen Casual Button-Down", 49.99),
        ("Athletic Compression Socks 3-Pack", 19.99),
        ("UV-Protected Polarized Sunglasses", 65.00),
        ("Everyday Canvas Backpack", 58.00),
    ],
    "Sports & Outdoors": [
        ("Non-Slip Natural Rubber Yoga Mat", 46.00),
        ("Adjustable Dumbbell Pair 20kg", 169.00),
        ("Insulated Stainless Water Bottle 1L", 27.50),
        ("Ultralight Camping Tent 2-Person", 189.00),
        ("Carbon Trekking Poles", 59.00),
        ("Resistance Bands Pro Set", 29.99),
        ("Trail Running Hydration Vest", 74.00),
        ("Rechargeable Bike Headlight", 32.00),
        ("Foam Muscle Recovery Roller", 26.50),
        ("Foldable Camp Chair", 49.00),
    ],
    "Books & Media": [
        ("Practical SQL & Data Modeling", 44.00),
        ("Designing Distributed Systems", 52.00),
        ("Python Engineering Handbook", 48.50),
        ("Modern UI Architecture Guide", 39.00),
        ("Applied Machine Learning Foundations", 56.00),
        ("Clean API Design Patterns", 41.00),
        ("World Atlas Hardcover Edition", 35.00),
        ("Creative Sketchbook Dotted A4", 18.50),
        ("Vinyl Storage Crate Oak", 62.00),
        ("Acoustic Guitar Capo & Tuner Kit", 24.00),
    ],
    "Beauty & Personal Care": [
        ("Vitamin C Brightening Serum", 32.00),
        ("Sonic Electric Toothbrush", 79.99),
        ("Mineral Daily Sunscreen SPF 50", 24.00),
        ("Ceramic Ionic Hair Dryer", 89.00),
        ("Hyaluronic Hydrating Gel Cream", 28.50),
        ("Precision Beard & Hair Trimmer", 54.99),
        ("Botanical Scalp Massage Brush", 14.99),
        ("Shea Butter Hand Repair Balm", 16.50),
        ("Aromatherapy Essential Oil Diffuser", 36.00),
        ("Activated Charcoal Face Cleanser", 19.50),
    ],
    "Office Supplies": [
        ("Aluminum Laptop Riser Stand", 39.99),
        ("Hardcover Dot-Grid Notebook 2-Pack", 22.00),
        ("Mesh Ergonomic Lumbar Cushion", 34.50),
        ("Fine-Tip Gel Pen Set 12-Pack", 14.99),
        ("Magnetic Glass Whiteboard 24x36", 84.00),
        ("Cable Management Under-Desk Tray", 29.00),
        ("Heavy-Duty Paper Shredder", 112.00),
        ("Dual-Monitor Clamp Arm", 68.00),
        ("Desk Felt Mat Large", 24.99),
        ("Wireless Presentation Clicker", 27.00),
    ],
    "Toys & Games": [
        ("Strategy Wooden Board Game", 45.00),
        ("STEM Robotics Building Kit", 79.99),
        ("1000-Piece World Map Puzzle", 24.99),
        ("Magnetic Architectural Tile Set", 59.99),
        ("Classic Chess Walnut Set", 68.00),
        ("Remote Control Stunt Rover", 49.50),
        ("Watercolor Paint Studio Box", 31.00),
        ("Family Trivia Card Game", 19.99),
        ("3D Wooden Mechanical Clock Kit", 44.50),
        ("Indoor Tabletop Ping-Pong Set", 34.00),
    ],
    "Automotive": [
        ("Portable Tire Inflator Digital", 49.99),
        ("Full-HD Dash Cam Front & Rear", 119.00),
        ("Cordless Car Vacuum Cleaner", 44.00),
        ("Magnetic Vent Phone Mount", 18.99),
        ("Microfiber Detailing Towel 6-Pack", 16.00),
        ("OBD-II Bluetooth Diagnostic Scanner", 38.50),
        ("Heavy-Duty Trunk Organizer", 33.00),
        ("Jump Starter Power Bank 12V", 89.99),
        ("All-Weather Silicone Wiper Blades", 29.50),
        ("Ceramic Spray Car Wax", 22.50),
    ],
    "Health & Wellness": [
        ("Digital Smart Body Scale", 39.99),
        ("Upper-Arm Blood Pressure Monitor", 58.00),
        ("Percussion Deep-Tissue Massager", 114.00),
        ("Blue-Light Blocking Reading Glasses", 26.00),
        ("Sunrise Alarm & Sleep Sound Lamp", 64.00),
        ("Stainless Pill & Supplement Organizer", 17.50),
        ("Heated Neck & Shoulder Wrap", 45.00),
        ("Digital Infrared Thermometer", 29.00),
        ("Posture Corrector Breathable Brace", 24.50),
        ("Electrolyte Hydration Mix 30-Pack", 34.00),
    ],
}

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT NOT NULL,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE categories (
    category_id INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL UNIQUE
);

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    stock_quantity INTEGER NOT NULL CHECK (stock_quantity >= 0),
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('completed', 'pending', 'cancelled')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE TABLE order_items (
    order_item_id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    FOREIGN KEY (product_id) REFERENCES products(product_id)
        ON UPDATE RESTRICT ON DELETE RESTRICT
);

CREATE INDEX idx_customers_city ON customers(city);
CREATE INDEX idx_customers_country ON customers(country);
CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_order_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
"""


def generate_dataset(seed: int = 20260410) -> dict[str, list[tuple]]:
    """Generate deterministic synthetic e-commerce data."""
    rng = random.Random(seed)

    # 1. Customers (100 rows; customers 92..100 have no orders)
    customers: list[tuple] = []
    used_names: set[str] = set()
    base_customer_start = datetime(2024, 6, 1, 9, 0, 0)
    for cid in range(1, 101):
        while True:
            name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
            if name not in used_names:
                used_names.add(name)
                break
        city, country = rng.choice(CITIES_AND_COUNTRIES)
        created_at = (
            base_customer_start
            + timedelta(days=rng.randint(0, 450), seconds=rng.randint(0, 43200))
        ).strftime("%Y-%m-%d %H:%M:%S")
        customers.append((cid, name, city, country, created_at))

    # 2. Categories (10 rows)
    categories: list[tuple] = [
        (idx, cat_name) for idx, cat_name in enumerate(CATEGORIES, start=1)
    ]

    # 3. Products (100 rows; products 95..100 are never ordered; ~12 low stock)
    products: list[tuple] = []
    pid = 1
    low_stock_ids = {4, 13, 22, 31, 39, 47, 56, 64, 73, 82, 88, 96}
    for cat_id, cat_name in categories:
        for prod_name, price in PRODUCT_TEMPLATES[cat_name]:
            if pid in low_stock_ids:
                stock = rng.randint(2, 12)
            else:
                stock = rng.randint(25, 220)
            products.append((pid, prod_name, cat_id, round(price, 2), stock))
            pid += 1

    # 4. Orders (500 rows across customers 1..91)
    # Give customers 1..30 higher weights so multiple customers have > 3 orders.
    active_customer_ids = list(range(1, 92))
    customer_weights = [
        4.0 if cid <= 25 else (2.0 if cid <= 60 else 1.0)
        for cid in active_customer_ids
    ]
    order_start = datetime(2025, 1, 1, 8, 0, 0)
    order_end_days = 545  # ~18 months through mid-2026
    orders: list[tuple] = []
    for oid in range(1, 501):
        cid = rng.choices(active_customer_ids, weights=customer_weights, k=1)[0]
        order_dt = order_start + timedelta(
            days=rng.randint(0, order_end_days),
            hours=rng.randint(0, 14),
            minutes=rng.randint(0, 59),
            seconds=rng.randint(0, 59),
        )
        status_roll = rng.random()
        if status_roll < 0.74:
            status = "completed"
        elif status_roll < 0.90:
            status = "pending"
        else:
            status = "cancelled"
        orders.append((oid, cid, order_dt.strftime("%Y-%m-%d %H:%M:%S"), status))

    # Sort orders chronologically by order_date while keeping sequential IDs
    orders.sort(key=lambda row: row[2])
    orders = [
        (idx, row[1], row[2], row[3]) for idx, row in enumerate(orders, start=1)
    ]

    # 5. Order items (1,500 rows across orderable products 1..94)
    orderable_products = products[:94]
    product_price_map = {row[0]: row[3] for row in orderable_products}
    orderable_ids = [row[0] for row in orderable_products]
    # Skew popularity so top-selling products stand out cleanly
    product_weights = [
        3.5 if p_id % 10 in (1, 2, 5) else 1.0 for p_id in orderable_ids
    ]

    order_item_counts = [1] * 500
    for _ in range(1000):
        idx = rng.randrange(500)
        order_item_counts[idx] += 1

    order_items: list[tuple] = []
    item_id = 1
    for oid in range(1, 501):
        count = order_item_counts[oid - 1]
        chosen_products: list[int] = []
        attempts = 0
        while len(chosen_products) < count and attempts < 50:
            candidate = rng.choices(orderable_ids, weights=product_weights, k=1)[0]
            if candidate not in chosen_products:
                chosen_products.append(candidate)
            attempts += 1
        while len(chosen_products) < count:
            chosen_products.append(rng.choice(orderable_ids))

        for p_id in chosen_products:
            qty = rng.choices([1, 2, 3, 4, 5], weights=[45, 28, 15, 8, 4], k=1)[0]
            unit_price = product_price_map[p_id]
            order_items.append((item_id, oid, p_id, qty, unit_price))
            item_id += 1

    return {
        "customers": customers,
        "categories": categories,
        "products": products,
        "orders": orders,
        "order_items": order_items,
    }


def create_sqlite_database(db_path: Path, dataset: dict[str, list[tuple]]) -> None:
    """Create and populate the SQLite database file."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(SCHEMA_SQL)
        conn.executemany(
            "INSERT INTO customers (customer_id, customer_name, city, country, created_at) VALUES (?, ?, ?, ?, ?)",
            dataset["customers"],
        )
        conn.executemany(
            "INSERT INTO categories (category_id, category_name) VALUES (?, ?)",
            dataset["categories"],
        )
        conn.executemany(
            "INSERT INTO products (product_id, product_name, category_id, price, stock_quantity) VALUES (?, ?, ?, ?, ?)",
            dataset["products"],
        )
        conn.executemany(
            "INSERT INTO orders (order_id, customer_id, order_date, status) VALUES (?, ?, ?, ?)",
            dataset["orders"],
        )
        conn.executemany(
            "INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?, ?)",
            dataset["order_items"],
        )
        fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_violations:
            raise RuntimeError(f"Foreign key violations detected: {fk_violations}")
        conn.commit()
    finally:
        conn.close()


def _sql_escape(value: object) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, (int, float)):
        return str(value)
    escaped = str(value).replace("'", "''")
    return f"'{escaped}'"


def write_mysql_seed_file(
    seed_path: Path, dataset: dict[str, list[tuple]]
) -> None:
    """Write deterministic INSERT statements for MySQL."""
    seed_path.parent.mkdir(parents=True, exist_ok=True)
    table_columns = {
        "customers": "(customer_id, customer_name, city, country, created_at)",
        "categories": "(category_id, category_name)",
        "products": "(product_id, product_name, category_id, price, stock_quantity)",
        "orders": "(order_id, customer_id, order_date, status)",
        "order_items": "(order_item_id, order_id, product_id, quantity, unit_price)",
    }

    lines = [
        "-- QueryPilot AI - Deterministic Synthetic Seed Data for MySQL",
        "-- Generated by backend/scripts/create_database.py",
        "",
        "USE querypilot;",
        "SET FOREIGN_KEY_CHECKS = 0;",
        "TRUNCATE TABLE order_items;",
        "TRUNCATE TABLE orders;",
        "TRUNCATE TABLE products;",
        "TRUNCATE TABLE categories;",
        "TRUNCATE TABLE customers;",
        "SET FOREIGN_KEY_CHECKS = 1;",
        "",
    ]

    for table_name in ["customers", "categories", "products", "orders", "order_items"]:
        rows = dataset[table_name]
        cols = table_columns[table_name]
        lines.append(f"-- {table_name}: {len(rows)} rows")
        batch_size = 100
        for start in range(0, len(rows), batch_size):
            batch = rows[start : start + batch_size]
            values_sql = ",\n  ".join(
                "(" + ", ".join(_sql_escape(col) for col in row) + ")"
                for row in batch
            )
            lines.append(f"INSERT INTO {table_name} {cols} VALUES\n  {values_sql};")
        lines.append("")

    seed_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate QueryPilot AI synthetic SQLite and MySQL databases."
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Output SQLite database path",
    )
    parser.add_argument(
        "--mysql-seed-path",
        type=Path,
        default=DEFAULT_MYSQL_SEED_PATH,
        help="Output MySQL seed SQL path",
    )
    parser.add_argument(
        "--skip-mysql-seed",
        action="store_true",
        help="Skip writing database/mysql_seed.sql",
    )
    args = parser.parse_args()

    dataset = generate_dataset()
    create_sqlite_database(args.db_path, dataset)
    print(f"Created SQLite database at: {args.db_path}")
    for name, rows in dataset.items():
        print(f"  - {name}: {len(rows)} rows")

    if not args.skip_mysql_seed:
        write_mysql_seed_file(args.mysql_seed_path, dataset)
        print(f"Created MySQL seed file at: {args.mysql_seed_path}")


if __name__ == "__main__":
    main()
