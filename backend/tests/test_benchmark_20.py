"""Benchmark evaluation suite of 20 natural language questions against real SQLite execution."""

from __future__ import annotations

import json
import os
import time
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from config import Settings

BENCHMARK_CASES: list[dict[str, Any]] = [
    {
        "id": "q01_available_products",
        "question": "Show all available products.",
        "sql": "SELECT product_id, product_name, price, stock_quantity FROM products WHERE stock_quantity > 0 ORDER BY product_id;",
        "min_rows": 90,
    },
    {
        "id": "q02_five_most_expensive",
        "question": "Find the five most expensive products.",
        "sql": "SELECT product_name, price FROM products ORDER BY price DESC LIMIT 5;",
        "exact_rows": 5,
    },
    {
        "id": "q03_top_five_products_revenue",
        "question": "Show the top five products by revenue.",
        "sql": "SELECT p.product_name, SUM(oi.quantity * oi.unit_price) AS revenue FROM products p INNER JOIN order_items oi ON oi.product_id = p.product_id INNER JOIN orders o ON o.order_id = oi.order_id WHERE o.status = 'completed' GROUP BY p.product_id, p.product_name ORDER BY revenue DESC LIMIT 5;",
        "exact_rows": 5,
    },
    {
        "id": "q04_monthly_revenue",
        "question": "Calculate total monthly revenue.",
        "sql": "SELECT STRFTIME('%Y-%m', o.order_date) AS month, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue FROM orders o INNER JOIN order_items oi ON oi.order_id = o.order_id WHERE o.status = 'completed' GROUP BY month ORDER BY month;",
        "min_rows": 12,
    },
    {
        "id": "q05_customers_more_than_3_orders",
        "question": "Find customers with more than three orders.",
        "sql": "SELECT c.customer_name, COUNT(o.order_id) AS order_count FROM customers c INNER JOIN orders o ON o.customer_id = c.customer_id GROUP BY c.customer_id, c.customer_name HAVING COUNT(o.order_id) > 3 ORDER BY order_count DESC;",
        "min_rows": 10,
    },
    {
        "id": "q06_average_order_value",
        "question": "Calculate the average order value.",
        "sql": "WITH order_totals AS (SELECT o.order_id, SUM(oi.quantity * oi.unit_price) AS total_amount FROM orders o INNER JOIN order_items oi ON oi.order_id = o.order_id WHERE o.status = 'completed' GROUP BY o.order_id) SELECT ROUND(AVG(total_amount), 2) AS avg_order_value FROM order_totals;",
        "exact_rows": 1,
    },
    {
        "id": "q07_sales_by_category",
        "question": "Show total sales by category.",
        "sql": "SELECT cat.category_name, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_sales FROM categories cat INNER JOIN products p ON p.category_id = cat.category_id INNER JOIN order_items oi ON oi.product_id = p.product_id INNER JOIN orders o ON o.order_id = oi.order_id WHERE o.status = 'completed' GROUP BY cat.category_id, cat.category_name ORDER BY total_sales DESC;",
        "exact_rows": 10,
    },
    {
        "id": "q08_products_never_ordered",
        "question": "Find products that have never been ordered.",
        "sql": "SELECT p.product_id, p.product_name FROM products p LEFT JOIN order_items oi ON oi.product_id = p.product_id WHERE oi.order_item_id IS NULL ORDER BY p.product_id;",
        "min_rows": 5,
    },
    {
        "id": "q09_customers_no_orders",
        "question": "Find customers who have not placed any orders.",
        "sql": "SELECT c.customer_id, c.customer_name FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id WHERE o.order_id IS NULL ORDER BY c.customer_id;",
        "min_rows": 5,
    },
    {
        "id": "q10_orders_by_city",
        "question": "Show the number of orders by city.",
        "sql": "SELECT c.city, COUNT(o.order_id) AS order_count FROM customers c INNER JOIN orders o ON o.customer_id = c.customer_id GROUP BY c.city ORDER BY order_count DESC;",
        "min_rows": 5,
    },
    {
        "id": "q11_best_product_per_category",
        "question": "Find the best-selling product in each category.",
        "sql": "WITH cat_prod AS (SELECT cat.category_name, p.product_name, SUM(oi.quantity) AS units_sold, ROW_NUMBER() OVER (PARTITION BY cat.category_id ORDER BY SUM(oi.quantity) DESC, p.product_id ASC) AS rn FROM categories cat INNER JOIN products p ON p.category_id = cat.category_id INNER JOIN order_items oi ON oi.product_id = p.product_id INNER JOIN orders o ON o.order_id = oi.order_id WHERE o.status = 'completed' GROUP BY cat.category_id, cat.category_name, p.product_id, p.product_name) SELECT category_name, product_name, units_sold FROM cat_prod WHERE rn = 1 ORDER BY units_sold DESC;",
        "exact_rows": 10,
    },
    {
        "id": "q12_monthly_order_counts",
        "question": "Show monthly order counts.",
        "sql": "SELECT STRFTIME('%Y-%m', order_date) AS month, COUNT(*) AS order_count FROM orders GROUP BY month ORDER BY month;",
        "min_rows": 12,
    },
    {
        "id": "q13_completed_orders_revenue",
        "question": "Calculate total revenue from completed orders.",
        "sql": "SELECT ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_completed_revenue FROM orders o INNER JOIN order_items oi ON oi.order_id = o.order_id WHERE o.status = 'completed';",
        "exact_rows": 1,
    },
    {
        "id": "q14_low_stock_products",
        "question": "Find products with low stock.",
        "sql": "SELECT product_id, product_name, stock_quantity FROM products WHERE stock_quantity < 15 ORDER BY stock_quantity ASC;",
        "min_rows": 8,
    },
    {
        "id": "q15_top_ten_customers",
        "question": "Show the top ten customers by total spending.",
        "sql": "SELECT c.customer_name, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_spent FROM customers c INNER JOIN orders o ON o.customer_id = c.customer_id INNER JOIN order_items oi ON oi.order_id = o.order_id WHERE o.status = 'completed' GROUP BY c.customer_id, c.customer_name ORDER BY total_spent DESC LIMIT 10;",
        "exact_rows": 10,
    },
    {
        "id": "q16_order_status_breakdown",
        "question": "Count orders by order status.",
        "sql": "SELECT status, COUNT(*) AS order_count FROM orders GROUP BY status ORDER BY order_count DESC;",
        "exact_rows": 3,
    },
    {
        "id": "q17_revenue_by_country",
        "question": "Show completed revenue by customer country.",
        "sql": "SELECT c.country, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue FROM customers c INNER JOIN orders o ON o.customer_id = c.customer_id INNER JOIN order_items oi ON oi.order_id = o.order_id WHERE o.status = 'completed' GROUP BY c.country ORDER BY revenue DESC;",
        "min_rows": 3,
    },
    {
        "id": "q18_min_max_avg_product_price",
        "question": "Show minimum, maximum, and average product prices.",
        "sql": "SELECT MIN(price) AS min_price, MAX(price) AS max_price, ROUND(AVG(price), 2) AS avg_price FROM products;",
        "exact_rows": 1,
    },
    {
        "id": "q19_above_average_products",
        "question": "Find products priced above the average product price.",
        "sql": "SELECT product_name, price FROM products WHERE price > (SELECT AVG(price) FROM products) ORDER BY price DESC LIMIT 50;",
        "min_rows": 10,
    },
    {
        "id": "q20_pending_orders_value",
        "question": "Calculate total pending order value.",
        "sql": "SELECT COUNT(DISTINCT o.order_id) AS pending_orders, ROUND(SUM(oi.quantity * oi.unit_price), 2) AS pending_value FROM orders o INNER JOIN order_items oi ON oi.order_id = o.order_id WHERE o.status = 'pending';",
        "exact_rows": 1,
    },
]


def test_benchmark_20_questions_pipeline_mocked_ai_real_sqlite(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Measure SQL validity, execution correctness, and latency across 20 benchmark questions."""
    case_by_question = {c["question"]: c for c in BENCHMARK_CASES}

    class _MockResp:
        status_code = 200

        def __init__(self, payload):
            self._payload = payload

        def json(self):
            return self._payload

    async def fake_post_json(self, url: str, headers=None, json=None, **kwargs):
        import json as std_json

        user_text = json["contents"][0]["parts"][0]["text"]
        matched = next(
            (c for q, c in case_by_question.items() if q in user_text),
            BENCHMARK_CASES[0],
        )
        structured = {
            "sql_query": matched["sql"],
            "explanation": f"Benchmark query for {matched['id']}",
            "tables_used": [],
            "assumptions": [],
            "needs_clarification": False,
            "clarification_question": None,
        }
        return _MockResp(
            {
                "candidates": [
                    {"content": {"parts": [{"text": std_json.dumps(structured)}]}}
                ]
            }
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post_json)

    for case in BENCHMARK_CASES:
        t0 = time.perf_counter()
        gen_res = client.post(
            "/api/generate",
            headers=auth_headers,
            json={"question": case["question"]},
        )
        gen_ms = (time.perf_counter() - t0) * 1000.0
        assert gen_res.status_code == 200, case["id"]
        gen_data = gen_res.json()
        assert gen_data["validation"]["is_valid"] is True, (
            case["id"],
            gen_data["validation"]["errors"],
        )

        exec_res = client.post(
            "/api/execute",
            headers=auth_headers,
            json={"sql_query": gen_data["sql_query"]},
        )
        assert exec_res.status_code == 200, (case["id"], exec_res.text)
        exec_data = exec_res.json()
        if "exact_rows" in case:
            assert exec_data["row_count"] == case["exact_rows"], case["id"]
        if "min_rows" in case:
            assert exec_data["row_count"] >= case["min_rows"], case["id"]
        assert gen_ms >= 0.0
        assert exec_data["execution_time_ms"] >= 0.0


@pytest.mark.skipif(
    os.getenv("RUN_LIVE_GEMINI_TESTS") != "1" or not os.getenv("GEMINI_API_KEY"),
    reason="Live Gemini integration test runs only when RUN_LIVE_GEMINI_TESTS=1 and GEMINI_API_KEY are set.",
)
def test_live_gemini_end_to_end(auth_headers: dict[str, str], test_settings: Settings) -> None:
    """Optional live Gemini API smoke test (explicitly separated from mocked unit tests)."""
    from app import app
    from routes.dependencies import get_settings

    live_cfg = Settings(**{**test_settings.__dict__, "gemini_api_key": os.environ["GEMINI_API_KEY"]})
    app.dependency_overrides[get_settings] = lambda: live_cfg
    try:
        with TestClient(app) as live_client:
            res = live_client.post(
                "/api/generate",
                headers=auth_headers,
                json={"question": "Show the top five products by revenue."},
            )
            assert res.status_code == 200
            data = res.json()
            assert data["validation"]["is_valid"] is True
            exec_res = live_client.post(
                "/api/execute",
                headers=auth_headers,
                json={"sql_query": data["sql_query"]},
            )
            assert exec_res.status_code == 200
            assert exec_res.json()["row_count"] == 5
    finally:
        app.dependency_overrides.clear()
