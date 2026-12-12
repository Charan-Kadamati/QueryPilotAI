"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
if ENV_FILE.exists():
    load_dotenv(dotenv_path=ENV_FILE, override=False)


def _get_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _get_int(name: str, default: int, minimum: int = 1) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        value = int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an integer.") from exc
    return max(value, minimum)


def _get_float(name: str, default: float, minimum: float = 0.1) -> float:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        value = float(raw.strip())
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be a number.") from exc
    return max(value, minimum)


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_version: str
    app_env: str
    enable_docs: bool

    database_engine: str
    sqlite_db_path: Path

    gemini_api_key: str
    gemini_model: str
    openai_api_key: str
    openai_model: str
    anthropic_api_key: str
    anthropic_model: str
    local_llm_base_url: str
    local_llm_model: str

    internal_api_key: str

    upstash_redis_rest_url: str
    upstash_redis_rest_token: str

    max_query_rows: int
    max_question_length: int
    max_sql_length: int
    max_sql_joins: int
    max_response_bytes: int
    query_timeout_seconds: float
    llm_timeout_seconds: float
    llm_max_output_tokens: int

    ai_rate_limit_requests: int
    ai_rate_limit_window_seconds: int
    daily_ai_request_limit: int

    sql_rate_limit_requests: int
    sql_rate_limit_window_seconds: int

    mysql_host: str
    mysql_port: int
    mysql_database: str
    mysql_user: str
    mysql_password: str

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def sql_dialect(self) -> str:
        return "mysql" if self.database_engine == "mysql" else "sqlite"


def load_settings() -> Settings:
    """Build immutable settings from environment variables."""
    app_env = os.getenv("APP_ENV", "development").strip().lower() or "development"
    default_docs = app_env != "production"

    engine = os.getenv("DATABASE_ENGINE", "sqlite").strip().lower() or "sqlite"
    if engine not in {"sqlite", "mysql"}:
        raise ValueError("DATABASE_ENGINE must be 'sqlite' or 'mysql'.")

    raw_sqlite_path = os.getenv("SQLITE_DB_PATH", "data/querypilot.db").strip()
    sqlite_path = Path(raw_sqlite_path)
    if not sqlite_path.is_absolute():
        sqlite_path = (BASE_DIR / sqlite_path).resolve()

    return Settings(
        app_name="QueryPilot AI",
        app_version="1.0.0",
        app_env=app_env,
        enable_docs=_get_bool("ENABLE_DOCS", default_docs),
        database_engine=engine,
        sqlite_db_path=sqlite_path,
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash",
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini",
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest").strip() or "claude-3-5-haiku-latest",
        local_llm_base_url=os.getenv(
            "LOCAL_LLM_BASE_URL",
            "" if app_env == "production" else "http://127.0.0.1:11434/v1",
        ).strip().rstrip("/"),
        local_llm_model=os.getenv("LOCAL_LLM_MODEL", "qwen2.5-coder:7b").strip() or "qwen2.5-coder:7b",
        internal_api_key=os.getenv("INTERNAL_API_KEY", "").strip(),
        upstash_redis_rest_url=os.getenv("UPSTASH_REDIS_REST_URL", "").strip().rstrip("/"),
        upstash_redis_rest_token=os.getenv("UPSTASH_REDIS_REST_TOKEN", "").strip(),
        max_query_rows=_get_int("MAX_QUERY_ROWS", 200, minimum=1),
        max_question_length=_get_int("MAX_QUESTION_LENGTH", 1000, minimum=10),
        max_sql_length=_get_int("MAX_SQL_LENGTH", 4000, minimum=50),
        max_sql_joins=_get_int("MAX_SQL_JOINS", 6, minimum=1),
        max_response_bytes=_get_int("MAX_RESPONSE_BYTES", 1_048_576, minimum=1024),
        query_timeout_seconds=_get_float("QUERY_TIMEOUT_SECONDS", 3.0, minimum=0.2),
        llm_timeout_seconds=_get_float("LLM_TIMEOUT_SECONDS", 20.0, minimum=1.0),
        llm_max_output_tokens=_get_int("LLM_MAX_OUTPUT_TOKENS", 1024, minimum=128),
        ai_rate_limit_requests=_get_int("AI_RATE_LIMIT_REQUESTS", 3, minimum=1),
        ai_rate_limit_window_seconds=_get_int("AI_RATE_LIMIT_WINDOW_SECONDS", 60, minimum=1),
        daily_ai_request_limit=_get_int("DAILY_AI_REQUEST_LIMIT", 20, minimum=1),
        sql_rate_limit_requests=_get_int("SQL_RATE_LIMIT_REQUESTS", 10, minimum=1),
        sql_rate_limit_window_seconds=_get_int("SQL_RATE_LIMIT_WINDOW_SECONDS", 60, minimum=1),
        mysql_host=os.getenv("MYSQL_HOST", "localhost").strip() or "localhost",
        mysql_port=_get_int("MYSQL_PORT", 3306, minimum=1),
        mysql_database=os.getenv("MYSQL_DATABASE", "querypilot").strip() or "querypilot",
        mysql_user=os.getenv("MYSQL_USER", "").strip(),
        mysql_password=os.getenv("MYSQL_PASSWORD", "").strip(),
    )


settings = load_settings()

