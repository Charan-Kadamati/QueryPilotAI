"""Schema, example questions, and AI quota usage endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from config import Settings
from database import DatabaseUnavailableError, get_schema_manifest
from routes.dependencies import get_settings, require_internal_api_key
from schemas import ExampleQuestion, ExamplesResponse, SchemaResponse, UsageStatus
from services.rate_limiter import get_usage_status

router = APIRouter(
    prefix="/api",
    tags=["Metadata"],
    dependencies=[Depends(require_internal_api_key)],
)

EXAMPLE_QUESTIONS: list[ExampleQuestion] = [
    ExampleQuestion(
        id="available-products",
        title="Available products",
        question="Show all available products.",
        category="Catalog",
        sql_features=["SELECT", "WHERE", "ORDER BY"],
    ),
    ExampleQuestion(
        id="most-expensive",
        title="Top 5 expensive products",
        question="Find the five most expensive products.",
        category="Catalog",
        sql_features=["SELECT", "ORDER BY", "LIMIT"],
    ),
    ExampleQuestion(
        id="top-products-revenue",
        title="Top 5 products by revenue",
        question="Show the top five products by revenue.",
        category="Revenue",
        sql_features=["INNER JOIN", "SUM", "GROUP BY", "ORDER BY", "LIMIT"],
    ),
    ExampleQuestion(
        id="monthly-revenue",
        title="Total monthly revenue",
        question="Calculate total monthly revenue.",
        category="Revenue",
        sql_features=["INNER JOIN", "DATE", "SUM", "GROUP BY", "ORDER BY"],
    ),
    ExampleQuestion(
        id="loyal-customers",
        title="Customers with >3 orders",
        question="Find customers with more than three orders.",
        category="Customers",
        sql_features=["INNER JOIN", "COUNT", "GROUP BY", "HAVING"],
    ),
    ExampleQuestion(
        id="average-order-value",
        title="Average order value",
        question="Calculate the average order value.",
        category="Revenue",
        sql_features=["CTE", "SUM", "AVG"],
    ),
    ExampleQuestion(
        id="sales-by-category",
        title="Total sales by category",
        question="Show total sales by category.",
        category="Revenue",
        sql_features=["INNER JOIN", "SUM", "GROUP BY", "ORDER BY"],
    ),
    ExampleQuestion(
        id="unordered-products",
        title="Products never ordered",
        question="Find products that have never been ordered.",
        category="Catalog",
        sql_features=["LEFT JOIN", "WHERE IS NULL"],
    ),
    ExampleQuestion(
        id="inactive-customers",
        title="Customers with zero orders",
        question="Find customers who have not placed any orders.",
        category="Customers",
        sql_features=["LEFT JOIN", "WHERE IS NULL"],
    ),
    ExampleQuestion(
        id="orders-by-city",
        title="Orders by city",
        question="Show the number of orders by city.",
        category="Operations",
        sql_features=["INNER JOIN", "COUNT", "GROUP BY", "ORDER BY"],
    ),
    ExampleQuestion(
        id="best-product-per-category",
        title="Best-selling product per category",
        question="Find the best-selling product in each category.",
        category="Catalog",
        sql_features=["CTE", "WINDOW", "INNER JOIN"],
    ),
    ExampleQuestion(
        id="monthly-order-counts",
        title="Monthly order counts",
        question="Show monthly order counts.",
        category="Operations",
        sql_features=["DATE", "COUNT", "GROUP BY", "ORDER BY"],
    ),
    ExampleQuestion(
        id="completed-revenue",
        title="Completed orders revenue",
        question="Calculate total revenue from completed orders.",
        category="Revenue",
        sql_features=["INNER JOIN", "WHERE", "SUM"],
    ),
    ExampleQuestion(
        id="low-stock-products",
        title="Low stock products",
        question="Find products with low stock.",
        category="Inventory",
        sql_features=["SELECT", "WHERE", "ORDER BY"],
    ),
    ExampleQuestion(
        id="top-ten-customers",
        title="Top 10 customers by spend",
        question="Show the top ten customers by total spending.",
        category="Customers",
        sql_features=["INNER JOIN", "SUM", "GROUP BY", "ORDER BY", "LIMIT"],
    ),
]


@router.get("/schema", response_model=SchemaResponse)
async def get_schema(cfg: Settings = Depends(get_settings)) -> SchemaResponse:
    """Return the approved database schema and active SQL dialect."""
    try:
        return get_schema_manifest(cfg)
    except DatabaseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.get("/examples", response_model=ExamplesResponse)
async def get_examples() -> ExamplesResponse:
    """Return curated natural language example questions."""
    return ExamplesResponse(examples=EXAMPLE_QUESTIONS)


@router.get("/usage", response_model=UsageStatus)
async def get_usage(cfg: Settings = Depends(get_settings)) -> UsageStatus:
    """Return safe daily AI usage and rate limit configuration."""
    return await get_usage_status(cfg)
