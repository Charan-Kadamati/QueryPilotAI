"""AST-based SQL security validator using SQLGlot."""

from __future__ import annotations

from typing import Iterable

import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

from config import Settings, settings
from database import APPROVED_TABLES
from schemas import CustomCSVDataset, ValidationResult

APPROVED_COLUMNS: dict[str, frozenset[str]] = {
    "customers": frozenset(
        {"customer_id", "customer_name", "city", "country", "created_at"}
    ),
    "categories": frozenset({"category_id", "category_name"}),
    "products": frozenset(
        {"product_id", "product_name", "category_id", "price", "stock_quantity"}
    ),
    "orders": frozenset({"order_id", "customer_id", "order_date", "status"}),
    "order_items": frozenset(
        {"order_item_id", "order_id", "product_id", "quantity", "unit_price"}
    ),
}

ALL_APPROVED_COLUMNS: frozenset[str] = frozenset().union(*APPROVED_COLUMNS.values())

DISALLOWED_NODE_TYPES: tuple[type[exp.Expression], ...] = tuple(
    node_cls
    for name in (
        "Insert",
        "Update",
        "Delete",
        "Drop",
        "Alter",
        "Create",
        "Command",
        "Pragma",
        "Attach",
        "Detach",
        "Transaction",
        "Commit",
        "Rollback",
        "Set",
        "Use",
        "Grant",
        "Revoke",
        "Lock",
        "Into",
        "LoadData",
        "Analyze",
        "Describe",
        "Show",
        "Call",
        "Execute",
        "Merge",
        "TruncateTable",
        "Copy",
        "Refresh",
        "Cache",
        "Uncache",
    )
    if (node_cls := getattr(exp, name, None)) is not None
)

COMMON_ALLOWED_FUNCTIONS: frozenset[str] = frozenset(
    {
        "abs",
        "avg",
        "case",
        "cast",
        "ceil",
        "ceiling",
        "coalesce",
        "concat",
        "count",
        "current_date",
        "current_timestamp",
        "date",
        "date_add",
        "date_diff",
        "date_sub",
        "datetime",
        "datetime_add",
        "datetime_sub",
        "dense_rank",
        "extract",
        "floor",
        "greatest",
        "if",
        "ifnull",
        "instr",
        "least",
        "length",
        "like",
        "lower",
        "ltrim",
        "max",
        "min",
        "mod",
        "nullif",
        "power",
        "rank",
        "replace",
        "round",
        "row_number",
        "rtrim",
        "str_to_date",
        "str_to_time",
        "substr",
        "substring",
        "sum",
        "time_to_str",
        "trim",
        "try_cast",
        "ts_or_ds_to_date",
        "ts_or_ds_to_timestamp",
        "upper",
    }
)

SQLITE_ALLOWED_FUNCTIONS: frozenset[str] = COMMON_ALLOWED_FUNCTIONS | frozenset(
    {
        "date",
        "datetime",
        "glob",
        "iif",
        "julianday",
        "printf",
        "strftime",
        "time",
        "total",
        "typeof",
    }
)

MYSQL_ALLOWED_FUNCTIONS: frozenset[str] = COMMON_ALLOWED_FUNCTIONS | frozenset(
    {
        "char_length",
        "curdate",
        "date_format",
        "datediff",
        "day",
        "dayofmonth",
        "month",
        "now",
        "quarter",
        "timestampdiff",
        "year",
    }
)

BLOCKED_FUNCTION_NAMES: frozenset[str] = frozenset(
    {
        "benchmark",
        "char",
        "eval",
        "exec",
        "fts3_tokenizer",
        "into_dumpfile",
        "into_outfile",
        "load_extension",
        "load_file",
        "pg_sleep",
        "randomblob",
        "sleep",
        "sqlite_compileoption_get",
        "sqlite_source_id",
        "sqlite_version",
        "sys_eval",
        "sys_exec",
        "zeroblob",
    }
)

MAX_AST_DEPTH = 16
MAX_AST_NODES = 300
MAX_SUBQUERIES_AND_CTES = 8


def _ast_depth(node: exp.Expression) -> int:
    children = [
        child
        for child in node.iter_expressions()
        if isinstance(child, exp.Expression)
    ]
    if not children:
        return 1
    return 1 + max(_ast_depth(child) for child in children)


def _collect_ctes(
    root: exp.Expression, approved_tables: Iterable[str]
) -> tuple[dict[str, set[str] | None], list[str]]:
    """Collect CTE names, projected column names (None if wildcard), and any errors."""
    approved_set = set(approved_tables)
    cte_columns: dict[str, set[str] | None] = {}
    errors: list[str] = []

    for with_node in root.find_all(exp.With):
        if with_node.args.get("recursive"):
            errors.append("Recursive CTEs are not permitted.")
        for cte in with_node.expressions:
            alias = cte.alias_or_name.strip().lower()
            if not alias:
                errors.append("CTE must have a valid alias.")
                continue
            if alias in approved_set:
                errors.append(f"CTE name '{alias}' cannot shadow an approved table.")
                continue

            projected: set[str] | None = set()
            # Explicit column list on CTE: WITH my_cte(a, b) AS (...)
            alias_node = cte.args.get("alias")
            if isinstance(alias_node, exp.TableAlias) and alias_node.columns:
                projected = {col.name.lower() for col in alias_node.columns if col.name}
            elif isinstance(cte.this, exp.Select):
                for proj in cte.this.expressions:
                    if isinstance(proj, exp.Star) or proj.find(exp.Star):
                        projected = None
                        break
                    out_name = proj.alias_or_name
                    if out_name:
                        projected.add(out_name.lower())
            cte_columns[alias] = projected

    return cte_columns, errors


def _collect_select_aliases(root: exp.Expression) -> set[str]:
    aliases: set[str] = set()
    for alias_node in root.find_all(exp.Alias):
        if alias_node.alias:
            aliases.add(alias_node.alias.lower())
    return aliases


def _collect_table_aliases(
    root: exp.Expression,
    approved_tables: Iterable[str],
    cte_names: Iterable[str],
) -> dict[str, str]:
    """Map alias (or bare table name) -> canonical table/CTE name."""
    approved_set = set(approved_tables)
    cte_set = set(cte_names)
    mapping: dict[str, str] = {}
    for table in root.find_all(exp.Table):
        name = table.name.strip().lower()
        if not name:
            continue
        if name in approved_set or name in cte_set:
            mapping[name] = name
            alias = table.alias.strip().lower() if table.alias else ""
            if alias:
                mapping[alias] = name
    return mapping


def _get_function_name(node: exp.Func) -> str:
    if isinstance(node, exp.Anonymous):
        return (node.name or "").strip().lower()
    sql_name = node.sql_name()
    if sql_name:
        return sql_name.strip().lower()
    return node.key.lower()


def validate_sql(
    sql_query: str,
    cfg: Settings | None = None,
    custom_schema: CustomCSVDataset | None = None,
) -> ValidationResult:
    """Validate SQL strictly via SQLGlot AST inspection for read-only safety."""
    active_cfg = cfg or settings
    dialect = "sqlite" if custom_schema is not None else active_cfg.sql_dialect
    approved_tables: tuple[str, ...] = (
        (custom_schema.table_name,) if custom_schema is not None else APPROVED_TABLES
    )
    approved_columns: dict[str, frozenset[str]] = (
        {
            custom_schema.table_name: frozenset(
                col.name for col in custom_schema.columns
            )
        }
        if custom_schema is not None
        else APPROVED_COLUMNS
    )
    all_approved_columns: frozenset[str] = frozenset().union(
        *approved_columns.values()
    )
    errors: list[str] = []
    warnings: list[str] = []

    raw_sql = (sql_query or "").strip()
    if not raw_sql:
        return ValidationResult(
            is_valid=False,
            errors=["SQL query cannot be empty."],
            dialect=dialect,
        )

    if len(raw_sql) > active_cfg.max_sql_length:
        return ValidationResult(
            is_valid=False,
            errors=[
                f"SQL query exceeds the maximum allowed length of {active_cfg.max_sql_length} characters."
            ],
            dialect=dialect,
        )

    # Strip at most one trailing semicolon, while keeping multi-statement detection intact.
    try:
        expressions = sqlglot.parse(raw_sql, read=dialect)
    except ParseError as exc:
        return ValidationResult(
            is_valid=False,
            errors=[f"SQL syntax error for {dialect} dialect: {exc}"],
            dialect=dialect,
        )

    non_empty = [expr for expr in expressions if expr is not None]
    if len(non_empty) == 0:
        return ValidationResult(
            is_valid=False,
            errors=["No executable SQL statement found."],
            dialect=dialect,
        )
    if len(non_empty) > 1:
        return ValidationResult(
            is_valid=False,
            errors=["Multiple SQL statements are not permitted."],
            dialect=dialect,
        )

    root = non_empty[0]

    if not isinstance(root, (exp.Select, exp.Union)):
        return ValidationResult(
            is_valid=False,
            errors=[
                f"Only read-only SELECT queries are allowed (detected {type(root).__name__})."
            ],
            statement_type=type(root).__name__.upper(),
            dialect=dialect,
        )

    if isinstance(root, exp.Union):
        for branch in (root.left, root.right):
            if not isinstance(branch, (exp.Select, exp.Union)):
                errors.append("UNION branches must be read-only SELECT queries.")

    # Walk AST for complexity, disallowed nodes, and locks
    all_nodes = list(root.walk())
    if len(all_nodes) > MAX_AST_NODES:
        errors.append(
            f"Query exceeds maximum AST complexity ({len(all_nodes)} > {MAX_AST_NODES} nodes)."
        )

    depth = _ast_depth(root)
    if depth > MAX_AST_DEPTH:
        errors.append(
            f"Query exceeds maximum nesting depth ({depth} > {MAX_AST_DEPTH})."
        )

    join_count = 0
    subquery_count = 0
    for node in all_nodes:
        if DISALLOWED_NODE_TYPES and isinstance(node, DISALLOWED_NODE_TYPES):
            errors.append(
                f"Operation '{type(node).__name__.upper()}' is not permitted."
            )
        if isinstance(node, exp.Select) and node.args.get("locks"):
            errors.append("Row locking clauses (FOR UPDATE / LOCK) are not permitted.")
        if isinstance(node, exp.Select) and node.args.get("into"):
            errors.append("SELECT ... INTO statements are not permitted.")
        if isinstance(node, exp.Join):
            join_count += 1
        if isinstance(node, (exp.Subquery, exp.CTE)):
            subquery_count += 1

    if join_count > active_cfg.max_sql_joins:
        errors.append(
            f"Query uses {join_count} joins, exceeding the maximum of {active_cfg.max_sql_joins}."
        )
    if subquery_count > MAX_SUBQUERIES_AND_CTES:
        errors.append(
            f"Query uses too many subqueries/CTEs ({subquery_count} > {MAX_SUBQUERIES_AND_CTES})."
        )

    cte_columns, cte_errors = _collect_ctes(root, approved_tables)
    errors.extend(cte_errors)
    cte_names = set(cte_columns.keys())

    # Validate tables
    tables_referenced: list[str] = []
    seen_tables: set[str] = set()
    for table_node in root.find_all(exp.Table):
        if table_node.db or table_node.catalog:
            errors.append(
                "Schema-qualified or system schema table references are not permitted."
            )
            continue
        table_name = table_node.name.strip().lower()
        if not table_name:
            errors.append("Invalid table reference in SQL query.")
            continue
        if table_name.startswith("sqlite_") or table_name in {
            "information_schema",
            "dual",
        }:
            errors.append(f"Access to system table '{table_name}' is not permitted.")
            continue
        if table_name in approved_tables:
            if table_name not in seen_tables:
                seen_tables.add(table_name)
                tables_referenced.append(table_name)
        elif table_name not in cte_names:
            errors.append(f"Table '{table_name}' is not in the approved schema.")

    # Validate functions
    allowed_functions = (
        MYSQL_ALLOWED_FUNCTIONS if dialect == "mysql" else SQLITE_ALLOWED_FUNCTIONS
    )
    for node in all_nodes:
        if isinstance(node, exp.Func):
            func_name = _get_function_name(node)
            if func_name in BLOCKED_FUNCTION_NAMES:
                errors.append(f"Function '{func_name}' is blocked for security.")
            elif func_name not in allowed_functions:
                errors.append(
                    f"Function '{func_name}' is not in the approved function allowlist for {dialect}."
                )

    # Validate columns
    select_aliases = _collect_select_aliases(root)
    alias_to_source = _collect_table_aliases(root, approved_tables, cte_names)
    all_cte_cols: set[str] = set()
    has_wildcard_cte = False
    for cols in cte_columns.values():
        if cols is None:
            has_wildcard_cte = True
        else:
            all_cte_cols.update(cols)

    for col_node in root.find_all(exp.Column):
        if col_node.db:
            errors.append("Schema-qualified column references are not permitted.")
            continue
        if isinstance(col_node.this, exp.Star):
            continue
        col_name = col_node.name.strip().lower()
        if not col_name:
            continue

        qualifier = col_node.table.strip().lower() if col_node.table else ""
        if qualifier:
            source = alias_to_source.get(qualifier)
            if not source:
                errors.append(
                    f"Unknown table or alias '{qualifier}' for column '{col_name}'."
                )
                continue
            if source in approved_columns:
                if col_name not in approved_columns[source]:
                    errors.append(
                        f"Column '{col_name}' does not exist on table '{source}'."
                    )
            elif source in cte_columns:
                cte_cols = cte_columns[source]
                if cte_cols is not None and col_name not in cte_cols:
                    errors.append(
                        f"Column '{col_name}' is not projected by CTE '{source}'."
                    )
        else:
            if (
                col_name not in all_approved_columns
                and col_name not in select_aliases
                and col_name not in all_cte_cols
                and not has_wildcard_cte
            ):
                errors.append(
                    f"Column '{col_name}' is not in the approved schema."
                )

    # Deduplicate errors preserving order
    unique_errors = list(dict.fromkeys(errors))
    if unique_errors:
        return ValidationResult(
            is_valid=False,
            errors=unique_errors,
            warnings=warnings,
            statement_type=type(root).__name__.upper(),
            tables_referenced=tables_referenced,
            dialect=dialect,
        )

    normalized_sql = root.sql(dialect=dialect, pretty=True)
    if root.args.get("limit") is None:
        warnings.append(
            f"No LIMIT clause specified; execution results are capped at {active_cfg.max_query_rows} rows."
        )

    return ValidationResult(
        is_valid=True,
        normalized_sql=normalized_sql,
        errors=[],
        warnings=warnings,
        statement_type="SELECT",
        tables_referenced=tables_referenced,
        dialect=dialect,
    )
