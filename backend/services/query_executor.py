"""Revalidates and safely executes read-only SQL queries."""

from __future__ import annotations

import json

from config import Settings, settings
from database import execute_csv_memory_query, execute_readonly_query
from schemas import CustomCSVDataset, ExecuteResponse, ValidationResult
from services.sql_validator import validate_sql


class SQLValidationFailedError(Exception):
    """Raised when SQL fails pre-execution AST validation."""

    def __init__(self, validation: ValidationResult):
        self.validation = validation
        super().__init__("; ".join(validation.errors) or "Invalid SQL query.")


class ResponseSizeExceededError(Exception):
    """Raised when serialized query results exceed maximum response payload size."""


def revalidate_and_execute(
    sql_query: str,
    cfg: Settings | None = None,
    csv_dataset: CustomCSVDataset | None = None,
) -> ExecuteResponse:
    """Revalidate SQL via SQLGlot AST and run safely in read-only database mode."""
    active_cfg = cfg or settings
    validation = validate_sql(sql_query, active_cfg, custom_schema=csv_dataset)
    if not validation.is_valid or not validation.normalized_sql:
        raise SQLValidationFailedError(validation)

    executed_sql = validation.normalized_sql
    if csv_dataset is not None:
        columns, rows, truncated, elapsed_ms = execute_csv_memory_query(
            executed_sql, csv_dataset, active_cfg
        )
        dialect = "sqlite"
        engine = "sqlite-memory"
    else:
        columns, rows, truncated, elapsed_ms = execute_readonly_query(
            executed_sql, active_cfg
        )
        dialect = active_cfg.sql_dialect
        engine = active_cfg.database_engine

    payload_estimate = len(
        json.dumps({"columns": columns, "rows": rows}, separators=(",", ":")).encode(
            "utf-8"
        )
    )
    if payload_estimate > active_cfg.max_response_bytes:
        raise ResponseSizeExceededError(
            "Query result exceeds maximum response payload size. Add a more selective filter or smaller LIMIT."
        )

    return ExecuteResponse(
        columns=columns,
        rows=rows,
        row_count=len(rows),
        truncated=truncated,
        execution_time_ms=elapsed_ms,
        dialect=dialect,
        database_engine=engine,
        executed_sql=executed_sql,
    )
