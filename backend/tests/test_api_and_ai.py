"""Tests for API endpoints, authentication, Gemini prompting/parsing, and Upstash rate limiting."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from app import app
from config import Settings
from database import get_schema_manifest
from routes.dependencies import get_settings
from services.rate_limiter import reset_dev_rate_limits
from services.sql_generator import build_generation_system_prompt


class _FakeResponse:
    def __init__(self, status_code: int, payload: dict[str, Any]):
        self.status_code = status_code
        self._payload = payload

    def json(self) -> dict[str, Any]:
        return self._payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise httpx.HTTPStatusError(
                "Error",
                request=httpx.Request("POST", "https://example.com"),
                response=httpx.Response(self.status_code),
            )


def _gemini_payload(obj: dict[str, Any]) -> dict[str, Any]:
    return {
        "candidates": [
            {
                "content": {
                    "parts": [{"text": json.dumps(obj)}],
                }
            }
        ]
    }


def test_system_endpoints_and_internal_auth(client: TestClient, auth_headers: dict[str, str]) -> None:
    root = client.get("/")
    assert root.status_code == 200
    assert root.json()["name"] == "QueryPilot AI"

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"

    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["database_ready"] is True

    # Missing or wrong internal key must be rejected on /api/*
    assert client.get("/api/schema").status_code == 401
    assert client.get("/api/schema", headers={"X-Internal-API-Key": "wrong"}).status_code == 401

    schema_res = client.get("/api/schema", headers=auth_headers)
    assert schema_res.status_code == 200
    assert len(schema_res.json()["tables"]) == 5

    examples_res = client.get("/api/examples", headers=auth_headers)
    assert examples_res.status_code == 200
    assert len(examples_res.json()["examples"]) == 15


def test_schema_aware_prompt_contains_schema_and_rules(test_settings: Settings) -> None:
    schema = get_schema_manifest(test_settings)
    prompt = build_generation_system_prompt(schema, max_rows=200)
    for table in ["customers", "categories", "products", "orders", "order_items"]:
        assert table in prompt
    assert "orders.status = 'completed'" in prompt
    assert "<untrusted_user_question>" in prompt
    assert "sqlite" in prompt.lower()


def test_generate_sql_and_bounded_repair_with_mocked_gemini(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    call_count = 0

    async def fake_post(self, url: str, headers=None, json=None, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            # First response uses an unknown column -> triggers single bounded repair
            return _FakeResponse(
                200,
                _gemini_payload(
                    {
                        "sql_query": "SELECT nonexistent_col FROM products LIMIT 5",
                        "explanation": "Top 5 products",
                        "tables_used": ["products"],
                        "assumptions": [],
                        "needs_clarification": False,
                        "clarification_question": None,
                    }
                ),
            )
        return _FakeResponse(
            200,
            _gemini_payload(
                {
                    "sql_query": "SELECT product_name, price FROM products ORDER BY price DESC LIMIT 5",
                    "explanation": "Returns the five highest-priced products.",
                    "tables_used": ["products"],
                    "assumptions": ["Sorted descending by catalog price"],
                    "needs_clarification": False,
                    "clarification_question": None,
                }
            ),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)

    res = client.post(
        "/api/generate",
        headers=auth_headers,
        json={"question": "Find the five most expensive products."},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["repaired"] is True
    assert data["validation"]["is_valid"] is True
    assert "product_name" in data["sql_query"]
    assert call_count == 2


def test_generate_clarification_and_error_handling(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_clarify(self, url: str, headers=None, json=None, **kwargs):
        return _FakeResponse(
            200,
            _gemini_payload(
                {
                    "sql_query": "",
                    "explanation": "Need more detail.",
                    "tables_used": [],
                    "assumptions": [],
                    "needs_clarification": True,
                    "clarification_question": "Do you mean top products by revenue or by units sold?",
                }
            ),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_clarify)
    res = client.post("/api/generate", headers=auth_headers, json={"question": "Show top items"})
    assert res.status_code == 200
    assert res.json()["needs_clarification"] is True

    async def fake_malformed(self, url: str, headers=None, json=None, **kwargs):
        return _FakeResponse(200, {"candidates": [{"content": {"parts": [{"text": "not-json{"}]}}]})

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_malformed)
    bad = client.post("/api/generate", headers=auth_headers, json={"question": "Show products"})
    assert bad.status_code == 502

    async def fake_quota(self, url: str, headers=None, json=None, **kwargs):
        return _FakeResponse(429, {"error": {"message": "Quota exceeded"}})

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_quota)
    quota_res = client.post("/api/generate", headers=auth_headers, json={"question": "Show products"})
    assert quota_res.status_code == 429

    async def fake_timeout(self, url: str, headers=None, json=None, **kwargs):
        raise httpx.ReadTimeout("Timed out")

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_timeout)
    timeout_res = client.post("/api/generate", headers=auth_headers, json={"question": "Show products"})
    assert timeout_res.status_code == 504


def test_explain_endpoint_with_mocked_gemini(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_explain(self, url: str, headers=None, json=None, **kwargs):
        return _FakeResponse(
            200,
            _gemini_payload(
                {
                    "explanation": "Lists the top 5 most expensive products.",
                    "tables_used": ["products"],
                    "assumptions": ["Uses catalog price."],
                }
            ),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_explain)
    res = client.post(
        "/api/explain",
        headers=auth_headers,
        json={"sql_query": "SELECT product_name, price FROM products ORDER BY price DESC LIMIT 5"},
    )
    assert res.status_code == 200
    assert "products" in res.json()["tables_used"]


def test_ai_requests_have_no_app_rate_limit(
    test_settings: Settings,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    strict_cfg = replace(
        test_settings,
        app_env="production",
        ai_rate_limit_requests=1,
        daily_ai_request_limit=1,
    )

    async def fake_post(self, url: str, headers=None, json=None, **kwargs):
        return _FakeResponse(
            200,
            _gemini_payload(
                {
                    "sql_query": "SELECT product_name, price FROM products ORDER BY price DESC LIMIT 5",
                    "explanation": "Top 5 products.",
                    "tables_used": ["products"],
                    "assumptions": [],
                    "needs_clarification": False,
                    "clarification_question": None,
                }
            ),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    app.dependency_overrides[get_settings] = lambda: strict_cfg
    try:
        with TestClient(app) as prod_client:
            for _ in range(5):
                res = prod_client.post(
                    "/api/generate",
                    headers=auth_headers,
                    json={"question": "Show all products"},
                )
                assert res.status_code == 200
    finally:
        app.dependency_overrides.clear()


def test_production_execute_and_ready_without_upstash(
    test_settings: Settings,
    auth_headers: dict[str, str],
) -> None:
    prod_cfg = replace(test_settings, app_env="production")
    app.dependency_overrides[get_settings] = lambda: prod_cfg
    try:
        with TestClient(app) as prod_client:
            ready_res = prod_client.get("/ready")
            assert ready_res.status_code == 200
            assert ready_res.json()["status"] == "ready"

            exec_res = prod_client.post(
                "/api/execute",
                headers=auth_headers,
                json={"sql_query": "SELECT product_name, price FROM products LIMIT 3"},
            )
            assert exec_res.status_code == 200
            assert exec_res.json()["row_count"] == 3
    finally:
        app.dependency_overrides.clear()
        reset_dev_rate_limits()


def test_sql_execution_rate_limiter_integration_mocked(
    test_settings: Settings,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    redis_cfg = replace(
        test_settings,
        app_env="production",
        upstash_redis_rest_url="https://fake-upstash.upstash.io",
        upstash_redis_rest_token="fake-token",
    )

    async def fake_post(self, url: str, headers=None, json=None, **kwargs):
        if "upstash" in url:
            return _FakeResponse(200, {"result": [0, "sql_rate_limit_exceeded", 45, 10]})
        raise AssertionError("Unexpected external call")

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)
    app.dependency_overrides[get_settings] = lambda: redis_cfg
    try:
        with TestClient(app) as prod_client:
            res = prod_client.post(
                "/api/execute",
                headers=auth_headers,
                json={"sql_query": "SELECT * FROM products LIMIT 5"},
            )
            assert res.status_code == 429
            assert "SQL execution rate limit" in res.json()["detail"]
    finally:
        app.dependency_overrides.clear()
        reset_dev_rate_limits()


def test_openai_claude_and_local_providers_with_custom_keys(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen_requests: list[tuple[str, dict[str, str], dict[str, Any]]] = []

    async def fake_post(self, url: str, headers=None, json=None, **kwargs):
        seen_requests.append((url, headers or {}, json or {}))
        structured = {
            "sql_query": "SELECT product_name, price FROM products ORDER BY price DESC LIMIT 5",
            "explanation": "Top 5 expensive products.",
            "tables_used": ["products"],
            "assumptions": [],
            "needs_clarification": False,
            "clarification_question": None,
        }
        if "anthropic.com" in url:
            return _FakeResponse(
                200,
                {"content": [{"type": "text", "text": json_dumps(structured)}]},
            )
        return _FakeResponse(
            200,
            {"choices": [{"message": {"content": json_dumps(structured)}}]},
        )

    json_dumps = json.dumps
    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)

    # 1. OpenAI (ChatGPT) with user-supplied key
    res_oai = client.post(
        "/api/generate",
        headers=auth_headers,
        json={
            "question": "Find the five most expensive products.",
            "provider": "openai",
            "model": "gpt-4o-mini",
            "api_key": "sk-user-test",
        },
    )
    assert res_oai.status_code == 200
    assert res_oai.json()["provider"] == "openai"
    assert res_oai.json()["model"] == "gpt-4o-mini"
    # Custom user key does not consume shared server daily Gemini quota
    assert res_oai.json()["usage"]["daily_used"] == 0
    assert "api.openai.com" in seen_requests[-1][0]
    assert seen_requests[-1][1]["Authorization"] == "Bearer sk-user-test"

    # 2. Anthropic (Claude) with user-supplied key
    res_claude = client.post(
        "/api/generate",
        headers=auth_headers,
        json={
            "question": "Find the five most expensive products.",
            "provider": "anthropic",
            "model": "claude-3-5-haiku-latest",
            "api_key": "sk-ant-user-test",
        },
    )
    assert res_claude.status_code == 200
    assert res_claude.json()["provider"] == "anthropic"
    assert res_claude.json()["usage"]["daily_used"] == 0
    assert "api.anthropic.com" in seen_requests[-1][0]
    assert seen_requests[-1][1]["x-api-key"] == "sk-ant-user-test"

    # 3. Local model (Ollama) without API key
    res_local = client.post(
        "/api/generate",
        headers=auth_headers,
        json={
            "question": "Find the five most expensive products.",
            "provider": "local",
            "model": "qwen2.5-coder:7b",
            "local_base_url": "http://127.0.0.1:11434/v1",
        },
    )
    assert res_local.status_code == 200
    assert res_local.json()["provider"] == "local"
    assert res_local.json()["usage"]["daily_used"] == 0
    assert seen_requests[-1][0] == "http://127.0.0.1:11434/v1/chat/completions"

    # 4. SSRF guard: non-loopback local URL must be rejected
    res_ssrf = client.post(
        "/api/generate",
        headers=auth_headers,
        json={
            "question": "Show products",
            "provider": "local",
            "local_base_url": "http://169.254.169.254/latest/meta-data",
        },
    )
    assert res_ssrf.status_code == 503
    assert "localhost" in res_ssrf.json()["detail"].lower()


def test_local_provider_blocked_in_production_by_default(
    test_settings: Settings, auth_headers: dict[str, str]
) -> None:
    prod_cfg = replace(test_settings, app_env="production", local_llm_base_url="")
    app.dependency_overrides[get_settings] = lambda: prod_cfg
    try:
        with TestClient(app) as prod_client:
            res = prod_client.post(
                "/api/generate",
                headers=auth_headers,
                json={"question": "Show products", "provider": "local"},
            )
            assert res.status_code == 503
            assert "locally" in res.json()["detail"].lower()
    finally:
        app.dependency_overrides.clear()


def test_local_models_discovery_endpoint(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def fake_get(self, url: str, **kwargs):
        if "11434" in url:
            return _FakeResponse(
                200,
                {"data": [{"id": "qwen2.5-coder:7b"}, {"id": "llama3.2:latest"}]},
            )
        raise httpx.ConnectError("Connection refused")

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)
    res = client.get("/api/local-models", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["available"] is True
    assert data["models"] == ["qwen2.5-coder:7b", "llama3.2:latest"]

    bad_url = client.get(
        "/api/local-models?base_url=http://169.254.169.254/v1",
        headers=auth_headers,
    )
    assert bad_url.status_code == 200
    assert bad_url.json()["available"] is False
    assert "localhost" in bad_url.json()["message"].lower()


def test_byo_csv_generate_validate_execute_and_security(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    csv_payload = {
        "table_name": "sales_q1",
        "columns": [
            {"name": "region", "data_type": "TEXT"},
            {"name": "units", "data_type": "INTEGER"},
            {"name": "revenue", "data_type": "REAL"},
        ],
        "rows": [
            ["North", 10, 1250.5],
            ["South", 25, 3100.0],
            ["North", 5, 625.0],
        ],
    }

    async def fake_post(self, url: str, headers=None, json=None, **kwargs):
        return _FakeResponse(
            200,
            _gemini_payload(
                {
                    "sql_query": "SELECT region, SUM(revenue) AS total_rev FROM sales_q1 GROUP BY region ORDER BY total_rev DESC",
                    "explanation": "Sums revenue by region from uploaded CSV.",
                    "tables_used": ["sales_q1"],
                    "assumptions": [],
                    "needs_clarification": False,
                    "clarification_question": None,
                }
            ),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)

    gen = client.post(
        "/api/generate",
        headers=auth_headers,
        json={
            "question": "Total revenue by region",
            "csv_dataset": csv_payload,
        },
    )
    assert gen.status_code == 200
    assert gen.json()["validation"]["is_valid"] is True

    exe = client.post(
        "/api/execute",
        headers=auth_headers,
        json={"sql_query": gen.json()["sql_query"], "csv_dataset": csv_payload},
    )
    assert exe.status_code == 200
    exec_data = exe.json()
    assert exec_data["database_engine"] == "sqlite-memory"
    assert exec_data["row_count"] == 2
    assert exec_data["rows"][0] == ["South", 3100.0]

    # Security: uploaded CSV mode must block access to demo DB tables and writes
    blocked_tbl = client.post(
        "/api/execute",
        headers=auth_headers,
        json={"sql_query": "SELECT * FROM customers", "csv_dataset": csv_payload},
    )
    assert blocked_tbl.status_code == 400

    blocked_write = client.post(
        "/api/execute",
        headers=auth_headers,
        json={"sql_query": "DROP TABLE sales_q1", "csv_dataset": csv_payload},
    )
    assert blocked_write.status_code == 400


def test_conversational_followup_and_result_summary(
    client: TestClient,
    auth_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured_prompts: list[str] = []

    async def fake_post(self, url: str, headers=None, json=None, **kwargs):
        user_text = json["contents"][0]["parts"][0]["text"]
        captured_prompts.append(user_text)
        if "<query_results>" in user_text:
            return _FakeResponse(
                200,
                _gemini_payload(
                    {
                        "summary": "Electronics leads with 30,714.05 in revenue across 2 rows.",
                        "highlights": [
                            "Top category: Electronics at 30,714.05",
                            "Second place: Home & Kitchen at 18,400.00",
                        ],
                    }
                ),
            )
        return _FakeResponse(
            200,
            _gemini_payload(
                {
                    "sql_query": "SELECT product_name, price FROM products WHERE category_id = 1 ORDER BY price DESC LIMIT 5",
                    "explanation": "Refined to Electronics category.",
                    "tables_used": ["products"],
                    "assumptions": ["Filtered by Electronics"],
                    "needs_clarification": False,
                    "clarification_question": None,
                }
            ),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", fake_post)

    res = client.post(
        "/api/generate",
        headers=auth_headers,
        json={
            "question": "Filter that to Electronics only",
            "conversation_history": [
                {
                    "question": "Find the five most expensive products",
                    "sql_query": "SELECT product_name, price FROM products ORDER BY price DESC LIMIT 5",
                }
            ],
        },
    )
    assert res.status_code == 200
    assert "<conversation_history>" in captured_prompts[0]
    assert "Find the five most expensive products" in captured_prompts[0]

    sum_res = client.post(
        "/api/summarize",
        headers=auth_headers,
        json={
            "question": "Show sales by category",
            "sql_query": "SELECT category_name, revenue FROM categories",
            "columns": ["category_name", "revenue"],
            "rows": [["Electronics", 30714.05], ["Home & Kitchen", 18400.0]],
            "row_count": 2,
        },
    )
    assert sum_res.status_code == 200
    sum_data = sum_res.json()
    assert "Electronics" in sum_data["summary"]
    assert len(sum_data["highlights"]) == 2
