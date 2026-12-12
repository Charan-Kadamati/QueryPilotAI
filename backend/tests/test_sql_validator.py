"""Comprehensive AST SQL security validation tests."""

from __future__ import annotations

from dataclasses import replace

import pytest

from config import Settings
from services.sql_validator import validate_sql


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT product_id, product_name, price FROM products WHERE stock_quantity > 0 ORDER BY price DESC LIMIT 10",
        "SELECT c.customer_name, COUNT(o.order_id) AS order_count FROM customers c INNER JOIN orders o ON o.customer_id = c.customer_id GROUP BY c.customer_id, c.customer_name HAVING COUNT(o.order_id) > 3",
        "SELECT p.product_name FROM products p LEFT JOIN order_items oi ON oi.product_id = p.product_id WHERE oi.order_item_id IS NULL",
        "SELECT STRFTIME('%Y-%m', order_date) AS month, COUNT(*) AS cnt FROM orders GROUP BY month ORDER BY month",
        "SELECT customer_name FROM customers WHERE customer_id IN (SELECT customer_id FROM orders WHERE status = 'completed')",
        "WITH order_totals AS (SELECT order_id, SUM(quantity * unit_price) AS total_amt FROM order_items GROUP BY order_id) SELECT AVG(total_amt) AS avg_order_value FROM order_totals",
        "WITH ranked AS (SELECT c.category_name, p.product_name, ROW_NUMBER() OVER (PARTITION BY c.category_id ORDER BY p.price DESC) AS rn FROM categories c JOIN products p ON p.category_id = c.category_id) SELECT category_name, product_name FROM ranked WHERE rn = 1",
    ],
)
def test_valid_readonly_queries_pass(sql: str, test_settings: Settings) -> None:
    result = validate_sql(sql, test_settings)
    assert result.is_valid, f"Expected valid SQL, got errors: {result.errors}"
    assert result.normalized_sql


def test_mysql_dialect_date_format_passes(test_settings: Settings) -> None:
    mysql_cfg = replace(test_settings, database_engine="mysql")
    result = validate_sql(
        "SELECT DATE_FORMAT(order_date, '%Y-%m') AS month, COUNT(*) AS cnt FROM orders GROUP BY month",
        mysql_cfg,
    )
    assert result.is_valid, result.errors
    assert result.dialect == "mysql"


@pytest.mark.parametrize(
    "malicious_sql",
    [
        "INSERT INTO customers (customer_id, customer_name, city, country, created_at) VALUES (999, 'X', 'Y', 'Z', '2026-01-01')",
        "UPDATE products SET price = 0",
        "DELETE FROM orders WHERE order_id = 1",
        "DROP TABLE customers",
        "ALTER TABLE products ADD COLUMN evil TEXT",
        "CREATE TABLE evil (id INT)",
        "TRUNCATE TABLE orders",
        "GRANT ALL ON querypilot.* TO 'public'@'%'",
        "REVOKE SELECT ON querypilot.* FROM 'querypilot_ro'@'localhost'",
        "ATTACH DATABASE 'evil.db' AS evil",
        "DETACH DATABASE main",
        "PRAGMA table_info(customers)",
        "VACUUM",
        "SELECT * FROM customers; DROP TABLE orders;",
        "SELECT * FROM sqlite_master",
        "SELECT * FROM information_schema.tables",
        "SELECT * FROM secret_users",
        "SELECT secret_password FROM customers",
        "SELECT c.nonexistent_col FROM customers c",
        "WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM r WHERE n < 5) SELECT n FROM r",
        "SELECT load_extension('evil.so')",
        "SELECT randomblob(10000000)",
        "SELECT * FROM customers FOR UPDATE",
        "SELECT * INTO OUTFILE '/tmp/out.csv' FROM customers",
    ],
)
def test_unsafe_and_invalid_queries_rejected(
    malicious_sql: str, test_settings: Settings
) -> None:
    result = validate_sql(malicious_sql, test_settings)
    assert not result.is_valid, f"Expected rejection for: {malicious_sql}"
    assert len(result.errors) >= 1


def test_excessive_joins_and_length_rejected(test_settings: Settings) -> None:
    many_joins = (
        "SELECT c1.customer_id FROM customers c1 "
        "JOIN orders o1 ON o1.customer_id = c1.customer_id "
        "JOIN orders o2 ON o2.customer_id = c1.customer_id "
        "JOIN orders o3 ON o3.customer_id = c1.customer_id "
        "JOIN orders o4 ON o4.customer_id = c1.customer_id "
        "JOIN orders o5 ON o5.customer_id = c1.customer_id "
        "JOIN orders o6 ON o6.customer_id = c1.customer_id "
        "JOIN orders o7 ON o7.customer_id = c1.customer_id"
    )
    res = validate_sql(many_joins, test_settings)
    assert not res.is_valid
    assert any("joins" in err.lower() for err in res.errors)

    too_long = "SELECT customer_id FROM customers WHERE customer_name = '" + ("a" * 4500) + "'"
    res_len = validate_sql(too_long, test_settings)
    assert not res_len.is_valid
