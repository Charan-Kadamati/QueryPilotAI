"""Database adapter supporting read-only SQLite (production) and MySQL (local dev)."""

from __future__ import annotations

import sqlite3
import time
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from typing import Any, Iterator

import pymysql

from config import Settings, settings
from schemas import (
    ColumnSchema,
    CustomCSVDataset,
    RelationshipSchema,
    SchemaResponse,
    TableSchema,
)

APPROVED_TABLES: tuple[str, ...] = (
    "customers",
    "categories",
    "products",
    "orders",
    "order_items",
)

TABLE_DESCRIPTIONS: dict[str, str] = {
    "customers": "Fictional e-commerce customers with city, country, and signup timestamp.",
    "categories": "Product categories used to organize the store catalog.",
    "products": "Catalog items with unit price, stock quantity, and category reference.",
    "orders": "Customer orders with order timestamp and status (completed, pending, cancelled).",
    "order_items": "Line items linking orders to products, quantities, and unit prices.",
}

BUSINESS_DEFINITIONS: dict[str, str] = {
    "revenue": "SUM(order_items.quantity * order_items.unit_price) from orders where orders.status = 'completed' unless the question asks for all order statuses.",
    "completed_orders": "Orders where orders.status = 'completed'.",
    "order_value": "Total line-item value of an order: SUM(order_items.quantity * order_items.unit_price).",
    "low_stock": "Products with low inventory, typically stock_quantity < 15.",
}

SQLITE_ALLOWED_FUNCTIONS: frozenset[str] = frozenset(
    {
        "abs",
        "avg",
        "coalesce",
        "count",
        "date",
        "datetime",
        "dense_rank",
        "glob",
        "ifnull",
        "iif",
        "instr",
        "julianday",
        "length",
        "like",
        "lower",
        "ltrim",
        "max",
        "min",
        "nullif",
        "printf",
        "rank",
        "replace",
        "round",
        "row_number",
        "rtrim",
        "strftime",
        "substr",
        "substring",
        "sum",
        "time",
        "total",
        "trim",
        "typeof",
        "upper",
    }
)


class DatabaseError(Exception):
    """Base error raised for safe database failures."""


class DatabaseUnavailableError(DatabaseError):
    """Raised when the configured database cannot be reached or opened."""


class QueryTimeoutError(DatabaseError):
    """Raised when a SQL query exceeds the execution deadline."""


class QueryAuthorizationError(DatabaseError):
    """Raised when SQLite authorizer or database permissions reject an operation."""


def _make_sqlite_authorizer(allowed_tables: tuple[str, ...]):
    allowed_set = {t.lower() for t in allowed_tables}

    def _authorizer(
        action: int,
        arg1: str | None,
        arg2: str | None,
        db_name: str | None,
        trigger_name: str | None,
    ) -> int:
        if action == sqlite3.SQLITE_SELECT:
            return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ:
            if arg1 and arg1.lower() in allowed_set:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        if action == sqlite3.SQLITE_FUNCTION:
            if arg2 and arg2.lower() in SQLITE_ALLOWED_FUNCTIONS:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_DENY

    return _authorizer


_sqlite_authorizer = _make_sqlite_authorizer(APPROVED_TABLES)


def serialize_value(value: Any) -> Any:
    """Convert database driver values into JSON-safe Python primitives."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, str)):
        return value
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, Decimal):
        return float(round(value, 6))
    if isinstance(value, bytes):
        try:
            return value.decode("utf-8")
        except UnicodeDecodeError:
            return value.hex()
    if hasattr(value, "isoformat"):
        return value.isoformat(sep=" ") if " " not in value.isoformat() else value.isoformat()
    return str(value)


def _open_sqlite_readonly(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists() or not db_path.is_file():
        raise DatabaseUnavailableError(
            "SQLite demonstration database file was not found."
        )
    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    try:
        conn = sqlite3.connect(uri, uri=True, timeout=1.0, check_same_thread=False)
        if hasattr(conn, "enable_load_extension"):
            conn.enable_load_extension(False)
        conn.execute("PRAGMA query_only = ON;")
        return conn
    except sqlite3.Error as exc:
        raise DatabaseUnavailableError(
            "Unable to open the SQLite database in read-only mode."
        ) from exc


@contextmanager
def _sqlite_connection(
    cfg: Settings, *, attach_authorizer: bool = True, timeout_seconds: float | None = None
) -> Iterator[sqlite3.Connection]:
    conn = _open_sqlite_readonly(cfg.sqlite_db_path)
    try:
        if timeout_seconds is not None:
            deadline = time.monotonic() + timeout_seconds

            def _progress_handler() -> int:
                return 1 if time.monotonic() > deadline else 0

            conn.set_progress_handler(_progress_handler, 1000)

        if attach_authorizer:
            conn.set_authorizer(_sqlite_authorizer)

        yield conn
    finally:
        try:
            conn.set_progress_handler(None, 0)
        except sqlite3.Error:
            pass
        try:
            conn.set_authorizer(None)
        except sqlite3.Error:
            pass
        conn.close()


@contextmanager
def _mysql_connection(cfg: Settings, timeout_seconds: float) -> Iterator[Any]:
    if not cfg.mysql_user or not cfg.mysql_database:
        raise DatabaseUnavailableError(
            "MySQL database configuration is incomplete."
        )
    try:
        conn = pymysql.connect(
            host=cfg.mysql_host,
            port=cfg.mysql_port,
            user=cfg.mysql_user,
            password=cfg.mysql_password,
            database=cfg.mysql_database,
            charset="utf8mb4",
            connect_timeout=5,
            read_timeout=max(1, int(timeout_seconds)),
            write_timeout=5,
            autocommit=False,
        )
    except pymysql.MySQLError as exc:
        raise DatabaseUnavailableError(
            "Unable to connect to the configured MySQL database."
        ) from exc

    try:
        with conn.cursor() as cursor:
            cursor.execute("SET SESSION TRANSACTION READ ONLY;")
        yield conn
    except pymysql.MySQLError as exc:
        raise DatabaseUnavailableError(
            "Failed to configure read-only MySQL session."
        ) from exc
    finally:
        conn.close()


def check_database_ready(cfg: Settings | None = None) -> tuple[bool, str]:
    """Verify database connectivity without exposing credentials."""
    active_cfg = cfg or settings
    try:
        if active_cfg.database_engine == "sqlite":
            with _sqlite_connection(active_cfg, attach_authorizer=True, timeout_seconds=1.5) as conn:
                cursor = conn.execute("SELECT 1 FROM customers LIMIT 1;")
                try:
                    cursor.fetchone()
                finally:
                    cursor.close()
            return True, "SQLite read-only database ready."

        with _mysql_connection(active_cfg, timeout_seconds=2.0) as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 FROM customers LIMIT 1;")
                cursor.fetchone()
        return True, "MySQL read-only database ready."
    except DatabaseError as exc:
        return False, str(exc)
    except Exception:
        return False, "Database readiness check failed."


def get_schema_manifest(cfg: Settings | None = None) -> SchemaResponse:
    """Introspect the approved tables and foreign keys from the active database."""
    active_cfg = cfg or settings
    tables: list[TableSchema] = []
    relationships: list[RelationshipSchema] = []

    if active_cfg.database_engine == "sqlite":
        # Schema metadata reads PRAGMA table_info/foreign_key_list before authorizer attachment.
        with _sqlite_connection(active_cfg, attach_authorizer=False, timeout_seconds=2.0) as conn:
            for table_name in APPROVED_TABLES:
                fk_rows = conn.execute(f"PRAGMA foreign_key_list({table_name});").fetchall()
                fk_map: dict[str, tuple[str, str]] = {}
                for fk in fk_rows:
                    from_col = str(fk[3])
                    to_table = str(fk[2])
                    to_col = str(fk[4])
                    fk_map[from_col] = (to_table, to_col)
                    relationships.append(
                        RelationshipSchema(
                            from_table=table_name,
                            from_column=from_col,
                            to_table=to_table,
                            to_column=to_col,
                        )
                    )

                col_rows = conn.execute(f"PRAGMA table_info({table_name});").fetchall()
                columns: list[ColumnSchema] = []
                for col in col_rows:
                    col_name = str(col[1])
                    col_type = str(col[2] or "TEXT")
                    not_null = bool(col[3])
                    is_pk = bool(col[5])
                    is_fk = col_name in fk_map
                    ref = f"{fk_map[col_name][0]}.{fk_map[col_name][1]}" if is_fk else None
                    columns.append(
                        ColumnSchema(
                            name=col_name,
                            data_type=col_type,
                            nullable=not not_null and not is_pk,
                            is_primary_key=is_pk,
                            is_foreign_key=is_fk,
                            references=ref,
                        )
                    )

                count_row = conn.execute(f"SELECT COUNT(*) FROM {table_name};").fetchone()
                row_count = int(count_row[0]) if count_row else 0
                tables.append(
                    TableSchema(
                        name=table_name,
                        description=TABLE_DESCRIPTIONS[table_name],
                        row_count=row_count,
                        columns=columns,
                    )
                )
    else:
        with _mysql_connection(active_cfg, timeout_seconds=3.0) as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME
                    FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
                    WHERE TABLE_SCHEMA = %s
                      AND REFERENCED_TABLE_NAME IS NOT NULL
                    ORDER BY TABLE_NAME, ORDINAL_POSITION;
                    """,
                    (active_cfg.mysql_database,),
                )
                fk_rows = cursor.fetchall()
                fk_lookup: dict[tuple[str, str], tuple[str, str]] = {}
                for tbl, col, ref_tbl, ref_col in fk_rows:
                    if tbl in APPROVED_TABLES and ref_tbl in APPROVED_TABLES:
                        fk_lookup[(tbl, col)] = (ref_tbl, ref_col)
                        relationships.append(
                            RelationshipSchema(
                                from_table=tbl,
                                from_column=col,
                                to_table=ref_tbl,
                                to_column=ref_col,
                            )
                        )

                for table_name in APPROVED_TABLES:
                    cursor.execute(
                        """
                        SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY
                        FROM INFORMATION_SCHEMA.COLUMNS
                        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                        ORDER BY ORDINAL_POSITION;
                        """,
                        (active_cfg.mysql_database, table_name),
                    )
                    col_rows = cursor.fetchall()
                    columns = []
                    for col_name, col_type, is_nullable, col_key in col_rows:
                        is_fk = (table_name, col_name) in fk_lookup
                        ref = (
                            f"{fk_lookup[(table_name, col_name)][0]}.{fk_lookup[(table_name, col_name)][1]}"
                            if is_fk
                            else None
                        )
                        columns.append(
                            ColumnSchema(
                                name=str(col_name),
                                data_type=str(col_type).upper(),
                                nullable=str(is_nullable).upper() == "YES",
                                is_primary_key=str(col_key).upper() == "PRI",
                                is_foreign_key=is_fk,
                                references=ref,
                            )
                        )
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
                    count_row = cursor.fetchone()
                    row_count = int(count_row[0]) if count_row else 0
                    tables.append(
                        TableSchema(
                            name=table_name,
                            description=TABLE_DESCRIPTIONS[table_name],
                            row_count=row_count,
                            columns=columns,
                        )
                    )

    return SchemaResponse(
        database_engine=active_cfg.database_engine,
        sql_dialect=active_cfg.sql_dialect,
        tables=tables,
        relationships=relationships,
        business_definitions=BUSINESS_DEFINITIONS,
    )


def execute_readonly_query(
    sql_query: str,
    cfg: Settings | None = None,
) -> tuple[list[str], list[list[Any]], bool, float]:
    """Execute a validated read-only SQL query and return (columns, rows, truncated, elapsed_ms)."""
    active_cfg = cfg or settings
    max_rows = active_cfg.max_query_rows
    started = time.perf_counter()

    if active_cfg.database_engine == "sqlite":
        try:
            with _sqlite_connection(
                active_cfg,
                attach_authorizer=True,
                timeout_seconds=active_cfg.query_timeout_seconds,
            ) as conn:
                cursor = conn.execute(sql_query)
                try:
                    columns = [desc[0] for desc in (cursor.description or [])]
                    fetched = cursor.fetchmany(max_rows + 1)
                finally:
                    cursor.close()
        except sqlite3.OperationalError as exc:
            msg = str(exc).lower()
            if "interrupted" in msg:
                raise QueryTimeoutError(
                    "Query execution exceeded the allowed time limit."
                ) from exc
            if "not authorized" in msg or "readonly" in msg:
                raise QueryAuthorizationError(
                    "Query rejected by read-only SQLite security policy."
                ) from exc
            raise DatabaseError(
                "Query could not be executed against the SQLite database."
            ) from exc
        except sqlite3.DatabaseError as exc:
            msg = str(exc).lower()
            if "not authorized" in msg or "prohibited" in msg:
                raise QueryAuthorizationError(
                    "Query rejected by read-only SQLite security policy."
                ) from exc
            raise DatabaseError(
                "Database execution error occurred."
            ) from exc
    else:
        try:
            with _mysql_connection(
                active_cfg, timeout_seconds=active_cfg.query_timeout_seconds
            ) as conn:
                with conn.cursor() as cursor:
                    cursor.execute(sql_query)
                    columns = [desc[0] for desc in (cursor.description or [])]
                    fetched = list(cursor.fetchmany(max_rows + 1))
        except pymysql.err.OperationalError as exc:
            code = exc.args[0] if exc.args else None
            if code in {1317, 2013, 3024}:
                raise QueryTimeoutError(
                    "Query execution exceeded the allowed time limit."
                ) from exc
            if code in {1142, 1290}:
                raise QueryAuthorizationError(
                    "Query rejected by read-only MySQL permissions."
                ) from exc
            raise DatabaseError(
                "Query could not be executed against the MySQL database."
            ) from exc
        except pymysql.MySQLError as exc:
            raise DatabaseError(
                "Database execution error occurred."
            ) from exc

    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
    truncated = len(fetched) > max_rows
    trimmed = fetched[:max_rows]
    serialized_rows = [[serialize_value(cell) for cell in row] for row in trimmed]
    return columns, serialized_rows, truncated, elapsed_ms


def build_csv_schema_manifest(dataset: CustomCSVDataset) -> SchemaResponse:
    """Build a SchemaResponse from an ephemeral user-uploaded CSV dataset."""
    columns = [
        ColumnSchema(
            name=col.name,
            data_type=col.data_type,
            nullable=True,
            is_primary_key=False,
            is_foreign_key=False,
            references=None,
        )
        for col in dataset.columns
    ]
    return SchemaResponse(
        database_engine="sqlite-memory",
        sql_dialect="sqlite",
        tables=[
            TableSchema(
                name=dataset.table_name,
                description="Ephemeral user-uploaded CSV table (stored in browser only).",
                row_count=len(dataset.rows),
                columns=columns,
            )
        ],
        relationships=[],
        business_definitions={},
    )


def execute_csv_memory_query(
    sql_query: str,
    dataset: CustomCSVDataset,
    cfg: Settings | None = None,
) -> tuple[list[str], list[list[Any]], bool, float]:
    """Load an uploaded CSV dataset into an ephemeral :memory: SQLite DB and run a validated SELECT."""
    active_cfg = cfg or settings
    max_rows = active_cfg.max_query_rows
    col_count = len(dataset.columns)
    col_defs = ", ".join(f'"{col.name}" {col.data_type}' for col in dataset.columns)
    placeholders = ", ".join(["?"] * col_count)

    normalized_rows: list[tuple[Any, ...]] = []
    for row in dataset.rows:
        padded = list(row[:col_count])
        while len(padded) < col_count:
            padded.append(None)
        normalized_rows.append(tuple(padded))

    conn = sqlite3.connect(":memory:", timeout=1.0, check_same_thread=False)
    started = time.perf_counter()
    try:
        if hasattr(conn, "enable_load_extension"):
            conn.enable_load_extension(False)
        conn.execute(f'CREATE TABLE "{dataset.table_name}" ({col_defs});')
        if normalized_rows:
            conn.executemany(
                f'INSERT INTO "{dataset.table_name}" VALUES ({placeholders});',
                normalized_rows,
            )
        conn.commit()
        conn.execute("PRAGMA query_only = ON;")

        deadline = time.monotonic() + active_cfg.query_timeout_seconds

        def _progress_handler() -> int:
            return 1 if time.monotonic() > deadline else 0

        conn.set_progress_handler(_progress_handler, 1000)
        conn.set_authorizer(_make_sqlite_authorizer((dataset.table_name,)))

        cursor = conn.execute(sql_query)
        try:
            columns = [desc[0] for desc in (cursor.description or [])]
            fetched = cursor.fetchmany(max_rows + 1)
        finally:
            cursor.close()
    except sqlite3.OperationalError as exc:
        msg = str(exc).lower()
        if "interrupted" in msg:
            raise QueryTimeoutError(
                "Query execution exceeded the allowed time limit."
            ) from exc
        if "not authorized" in msg or "readonly" in msg:
            raise QueryAuthorizationError(
                "Query rejected by read-only SQLite security policy."
            ) from exc
        raise DatabaseError(
            "Query could not be executed against the uploaded CSV dataset."
        ) from exc
    except sqlite3.DatabaseError as exc:
        msg = str(exc).lower()
        if "not authorized" in msg or "prohibited" in msg:
            raise QueryAuthorizationError(
                "Query rejected by read-only SQLite security policy."
            ) from exc
        raise DatabaseError("CSV query execution error occurred.") from exc
    finally:
        try:
            conn.set_progress_handler(None, 0)
        except sqlite3.Error:
            pass
        try:
            conn.set_authorizer(None)
        except sqlite3.Error:
            pass
        conn.close()

    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
    truncated = len(fetched) > max_rows
    trimmed = fetched[:max_rows]
    serialized_rows = [[serialize_value(cell) for cell in row] for row in trimmed]
    return columns, serialized_rows, truncated, elapsed_ms
