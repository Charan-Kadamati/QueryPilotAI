"""Shared pytest fixtures for QueryPilot AI backend tests."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import app  # noqa: E402
from config import Settings  # noqa: E402
from routes.dependencies import get_settings  # noqa: E402
from scripts.create_database import create_sqlite_database, generate_dataset  # noqa: E402
from services.rate_limiter import reset_dev_rate_limits  # noqa: E402

TEST_INTERNAL_KEY = "test-internal-secret-key"


@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    db_file = tmp_path_factory.mktemp("db") / "test_querypilot.db"
    dataset = generate_dataset()
    create_sqlite_database(db_file, dataset)
    return db_file


@pytest.fixture()
def test_settings(test_db_path: Path) -> Settings:
    return Settings(
        app_name="QueryPilot AI",
        app_version="1.0.0",
        app_env="test",
        enable_docs=True,
        database_engine="sqlite",
        sqlite_db_path=test_db_path,
        gemini_api_key="test-gemini-key",
        gemini_model="gemini-2.5-flash",
        openai_api_key="",
        openai_model="gpt-4o-mini",
        anthropic_api_key="",
        anthropic_model="claude-3-5-haiku-latest",
        local_llm_base_url="http://127.0.0.1:11434/v1",
        local_llm_model="qwen2.5-coder:7b",
        internal_api_key=TEST_INTERNAL_KEY,
        upstash_redis_rest_url="",
        upstash_redis_rest_token="",
        max_query_rows=200,
        max_question_length=1000,
        max_sql_length=4000,
        max_sql_joins=6,
        max_response_bytes=1_048_576,
        query_timeout_seconds=3.0,
        llm_timeout_seconds=10.0,
        llm_max_output_tokens=1024,
        ai_rate_limit_requests=100,
        ai_rate_limit_window_seconds=60,
        daily_ai_request_limit=500,
        sql_rate_limit_requests=100,
        sql_rate_limit_window_seconds=60,
        mysql_host="localhost",
        mysql_port=3306,
        mysql_database="querypilot",
        mysql_user="",
        mysql_password="",
    )


@pytest.fixture()
def client(test_settings: Settings):
    reset_dev_rate_limits()
    app.dependency_overrides[get_settings] = lambda: test_settings
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    reset_dev_rate_limits()


@pytest.fixture()
def auth_headers() -> dict[str, str]:
    return {"X-Internal-API-Key": TEST_INTERNAL_KEY}
