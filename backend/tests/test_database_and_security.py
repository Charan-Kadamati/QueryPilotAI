"""Tests for synthetic database creation, read-only enforcement, and execution safety."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from decimal import Decimal
import sqlite3

import pytest

from config import Settings
from database import (
    DatabaseUnavailableError,
    QueryAuthorizationError,
    QueryTimeoutError,
    execute_readonly_query,
    get_schema_manifest,
    serialize_value,
)


def test_generated_database_counts_and_integrity(test_settings: Settings) -> None:
    schema = get_schema_manifest(test_settings)
    counts = {t.name: t.row_count for t in schema.tables}
    assert counts == {
        "customers": 100,
        "categories": 10,
        "products": 100,
        "orders": 500,
        "order_items": 1500,
    }
    assert len(schema.relationships) == 4

    # Verify dataset has completed, pending, cancelled statuses, unordered products, and inactive customers
    _, status_rows, _, _ = execute_readonly_query(
        "SELECT status, COUNT(*) FROM orders GROUP BY status ORDER BY status",
        test_settings,
    )
    statuses = {row[0]: row[1] for row in status_rows}
    assert set(statuses.keys()) == {"completed", "pending", "cancelled"}

    _, unordered_rows, _, _ = execute_readonly_query(
        "SELECT COUNT(*) FROM products p LEFT JOIN order_items oi ON oi.product_id = p.product_id WHERE oi.order_item_id IS NULL",
        test_settings,
    )
    assert unordered_rows[0][0] >= 5

    _, inactive_cust, _, _ = execute_readonly_query(
        "SELECT COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id WHERE o.order_id IS NULL",
        test_settings,
    )
    assert inactive_cust[0][0] >= 5


def test_sqlite_authorizer_blocks_writes_and_system_tables(test_settings: Settings) -> None:
    with pytest.raises(QueryAuthorizationError):
        execute_readonly_query("DELETE FROM customers WHERE customer_id = 1", test_settings)

    with pytest.raises(QueryAuthorizationError):
        execute_readonly_query("SELECT name FROM sqlite_master", test_settings)

    with pytest.raises(QueryAuthorizationError):
        execute_readonly_query("PRAGMA table_info(customers)", test_settings)


def test_missing_database_file_raises_unavailable(test_settings: Settings, tmp_path) -> None:
    bad_cfg = replace(test_settings, sqlite_db_path=tmp_path / "does_not_exist.db")
    with pytest.raises(DatabaseUnavailableError):
        get_schema_manifest(bad_cfg)


def test_query_execution_deadline_interrupts_slow_query(test_settings: Settings) -> None:
    tiny_timeout_cfg = replace(test_settings, query_timeout_seconds=0.001)
    heavy_sql = (
        "SELECT COUNT(*) FROM order_items a, order_items b, order_items c"
    )
    with pytest.raises(QueryTimeoutError):
        execute_readonly_query(heavy_sql, tiny_timeout_cfg)


def test_serialize_value_types() -> None:
    assert serialize_value(None) is None
    assert serialize_value(Decimal("12.3456789")) == 12.345679
    assert serialize_value(datetime(2026, 1, 15, 10, 30, 0)) == "2026-01-15 10:30:00"
    assert serialize_value(b"hello") == "hello"
    assert serialize_value(42) == 42


def test_sqlite_file_cannot_be_modified_directly(test_settings: Settings) -> None:
    uri = f"file:{test_settings.sqlite_db_path.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("CREATE TABLE hacked (id INT)")
    finally:
        conn.close()
