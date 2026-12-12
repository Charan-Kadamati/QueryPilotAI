"""Pydantic request, response, and AI structured output models."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

LLMProvider = Literal["gemini", "openai", "anthropic", "local"]
_IDENTIFIER_RE = re.compile(r"^[a-z_][a-z0-9_]{0,60}$")


class CustomColumnDef(BaseModel):
    name: str
    data_type: Literal["INTEGER", "REAL", "TEXT"] = "TEXT"

    @field_validator("name")
    @classmethod
    def validate_column_name(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not _IDENTIFIER_RE.match(cleaned):
            raise ValueError(
                f"Invalid CSV column name '{value}'. Use letters, numbers, and underscores only."
            )
        return cleaned


class CustomCSVDataset(BaseModel):
    """Ephemeral user-uploaded CSV dataset executed in-memory per request (never persisted)."""

    table_name: str = Field(..., min_length=1, max_length=48)
    columns: list[CustomColumnDef] = Field(..., min_length=1, max_length=30)
    rows: list[list[str | int | float | bool | None]] = Field(default_factory=list, max_length=2000)

    @field_validator("table_name")
    @classmethod
    def validate_table_name(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if cleaned.startswith("sqlite_") or not re.match(r"^[a-z][a-z0-9_]{0,40}$", cleaned):
            raise ValueError(
                "Table name must start with a letter and contain only lowercase letters, numbers, and underscores."
            )
        return cleaned


class ConversationTurn(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    sql_query: str = Field(..., min_length=1, max_length=10000)


class LLMResultSummaryPayload(BaseModel):
    """Structured JSON output for summarizing actual query result rows."""

    summary: str = Field(..., description="Concise 1-2 sentence overview of the results.")
    highlights: list[str] = Field(
        default_factory=list,
        description="3 to 5 bullet insights about trends, top contributors, or outliers.",
    )


class LLMGeneratedSQL(BaseModel):
    """Structured JSON output returned by the Gemini model."""

    sql_query: str = Field(default="", description="Read-only SQL query using approved schema.")
    explanation: str = Field(default="", description="Plain-English explanation of the query.")
    tables_used: list[str] = Field(default_factory=list, description="Approved tables referenced.")
    assumptions: list[str] = Field(default_factory=list, description="Key business or query assumptions.")
    needs_clarification: bool = Field(
        default=False,
        description="True when the question is too ambiguous to generate reliable SQL.",
    )
    clarification_question: str | None = Field(
        default=None,
        description="Clarifying question for the user when needs_clarification is true.",
    )


class LLMExplanationPayload(BaseModel):
    """Structured JSON output for explaining user-provided SQL."""

    explanation: str = Field(..., description="Plain-English summary of what the SQL query does.")
    tables_used: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)


class ColumnSchema(BaseModel):
    name: str
    data_type: str
    nullable: bool
    is_primary_key: bool = False
    is_foreign_key: bool = False
    references: str | None = None


class RelationshipSchema(BaseModel):
    from_table: str
    from_column: str
    to_table: str
    to_column: str


class TableSchema(BaseModel):
    name: str
    description: str
    row_count: int | None = None
    columns: list[ColumnSchema]


class SchemaResponse(BaseModel):
    database_engine: str
    sql_dialect: str
    tables: list[TableSchema]
    relationships: list[RelationshipSchema]
    business_definitions: dict[str, str]


class ExampleQuestion(BaseModel):
    id: str
    title: str
    question: str
    category: str
    sql_features: list[str]


class ExamplesResponse(BaseModel):
    examples: list[ExampleQuestion]


class GenerateRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    provider: LLMProvider = "gemini"
    model: str | None = Field(default=None, max_length=120)
    api_key: str | None = Field(default=None, max_length=400, repr=False)
    local_base_url: str | None = Field(default=None, max_length=300)
    conversation_history: list[ConversationTurn] = Field(default_factory=list, max_length=6)
    csv_dataset: CustomCSVDataset | None = None

    @field_validator("question")
    @classmethod
    def strip_and_require_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question cannot be empty.")
        return cleaned

    @field_validator("model", "api_key", "local_base_url")
    @classmethod
    def normalize_optional_str(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class ValidateRequest(BaseModel):
    sql_query: str = Field(..., min_length=1, max_length=10000)
    csv_dataset: CustomCSVDataset | None = None

    @field_validator("sql_query")
    @classmethod
    def strip_sql(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("SQL query cannot be empty.")
        return cleaned


class ValidationResult(BaseModel):
    is_valid: bool
    normalized_sql: str | None = None
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    statement_type: str | None = None
    tables_referenced: list[str] = Field(default_factory=list)
    dialect: str


class UsageStatus(BaseModel):
    daily_limit: int
    daily_used: int
    daily_remaining: int
    user_ai_limit: int
    user_ai_window_seconds: int
    user_sql_limit: int
    user_sql_window_seconds: int
    rate_limiter_backend: str
    ai_available: bool


class GenerateResponse(BaseModel):
    sql_query: str
    explanation: str
    tables_used: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    needs_clarification: bool = False
    clarification_question: str | None = None
    validation: ValidationResult
    dialect: str
    provider: LLMProvider = "gemini"
    model: str = ""
    repaired: bool = False
    usage: UsageStatus | None = None


class ExecuteRequest(BaseModel):
    sql_query: str = Field(..., min_length=1, max_length=10000)
    csv_dataset: CustomCSVDataset | None = None

    @field_validator("sql_query")
    @classmethod
    def strip_sql(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("SQL query cannot be empty.")
        return cleaned


class ExecuteResponse(BaseModel):
    columns: list[str]
    rows: list[list[Any]]
    row_count: int
    truncated: bool = False
    execution_time_ms: float
    dialect: str
    database_engine: str
    executed_sql: str


class ExplainRequest(BaseModel):
    sql_query: str = Field(..., min_length=1, max_length=10000)
    provider: LLMProvider = "gemini"
    model: str | None = Field(default=None, max_length=120)
    api_key: str | None = Field(default=None, max_length=400, repr=False)
    local_base_url: str | None = Field(default=None, max_length=300)
    csv_dataset: CustomCSVDataset | None = None

    @field_validator("sql_query")
    @classmethod
    def strip_sql(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("SQL query cannot be empty.")
        return cleaned

    @field_validator("model", "api_key", "local_base_url")
    @classmethod
    def normalize_optional_str(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class SummarizeRequest(BaseModel):
    question: str | None = Field(default=None, max_length=2000)
    sql_query: str = Field(..., min_length=1, max_length=10000)
    columns: list[str] = Field(..., min_length=1, max_length=50)
    rows: list[list[Any]] = Field(default_factory=list, max_length=200)
    row_count: int = Field(default=0, ge=0)
    provider: LLMProvider = "gemini"
    model: str | None = Field(default=None, max_length=120)
    api_key: str | None = Field(default=None, max_length=400, repr=False)
    local_base_url: str | None = Field(default=None, max_length=300)

    @field_validator("model", "api_key", "local_base_url", "question")
    @classmethod
    def normalize_optional_str(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class SummarizeResponse(BaseModel):
    summary: str
    highlights: list[str] = Field(default_factory=list)
    provider: LLMProvider = "gemini"
    model: str = ""


class ExplainResponse(BaseModel):
    explanation: str
    tables_used: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    dialect: str
    provider: LLMProvider = "gemini"
    model: str = ""
    usage: UsageStatus | None = None


class RootResponse(BaseModel):
    name: str
    version: str
    status: str


class HealthResponse(BaseModel):
    status: str
    app_env: str
    database_engine: str


class ReadyResponse(BaseModel):
    status: str
    database_ready: bool
    database_engine: str
    ai_configured: bool
    rate_limiter_configured: bool
    details: dict[str, str]


class LocalModelsResponse(BaseModel):
    available: bool
    endpoint: str | None = None
    models: list[str] = Field(default_factory=list)
    message: str
