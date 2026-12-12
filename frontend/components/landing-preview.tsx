"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight, CheckCircle2, Play, ShieldCheck } from "lucide-react";
import type { ExecuteResponse } from "@/types/querypilot";
import { SqlCodeHighlight } from "@/components/sql-highlighter";
import { ResultsTable } from "@/components/results-table";
import { ResultsChart } from "@/components/results-chart";
import { Badge, Button, Card } from "@/components/ui/primitives";

const PREVIEW_QUERIES = [
  {
    id: "category-sales",
    label: "Sales by Category",
    question: "Show total sales by category.",
    sql: `SELECT c.category_name,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue,
       COUNT(DISTINCT o.order_id) AS completed_orders
FROM categories c
INNER JOIN products p ON p.category_id = c.category_id
INNER JOIN order_items oi ON oi.product_id = p.product_id
INNER JOIN orders o ON o.order_id = oi.order_id
WHERE o.status = 'completed'
GROUP BY c.category_id, c.category_name
ORDER BY total_revenue DESC;`,
  },
  {
    id: "monthly-revenue",
    label: "Monthly Revenue Trend",
    question: "Calculate total monthly revenue.",
    sql: `SELECT STRFTIME('%Y-%m', o.order_date) AS month,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monthly_revenue
FROM orders o
INNER JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'completed'
GROUP BY month
ORDER BY month ASC;`,
  },
  {
    id: "top-products",
    label: "Top 5 Products",
    question: "Show the top five products by revenue.",
    sql: `SELECT p.product_name,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM products p
INNER JOIN order_items oi ON oi.product_id = p.product_id
INNER JOIN orders o ON o.order_id = oi.order_id
WHERE o.status = 'completed'
GROUP BY p.product_id, p.product_name
ORDER BY revenue DESC
LIMIT 5;`,
  },
];

export function LandingPreview() {
  const [selectedId, setSelectedId] = useState(PREVIEW_QUERIES[0].id);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ExecuteResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const activeQuery =
    PREVIEW_QUERIES.find((item) => item.id === selectedId) ?? PREVIEW_QUERIES[0];

  const handleRunPreview = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch("/api/execute", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sql_query: activeQuery.sql }),
      });
      const data = await response.json();
      if (!response.ok) {
        setError(data.detail || "Unable to execute preview query.");
        setResult(null);
      } else {
        setResult(data as ExecuteResponse);
      }
    } catch {
      setError(
        "Backend service is offline right now. Start the FastAPI server or launch the workspace to connect."
      );
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="overflow-hidden border-blue-500/20">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border)] bg-[var(--surface-muted)]/70 px-4 py-3">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="blue">Live Read-Only Preview</Badge>
          {PREVIEW_QUERIES.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => {
                setSelectedId(item.id);
                setResult(null);
                setError(null);
              }}
              className={`rounded-lg px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer ${
                item.id === selectedId
                  ? "bg-blue-600 text-white"
                  : "bg-[var(--surface)] text-[var(--text-muted)] hover:text-[var(--text)] border border-[var(--border)]"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <Button
            type="button"
            size="sm"
            onClick={handleRunPreview}
            disabled={loading}
          >
            <Play className="h-3.5 w-3.5" />
            {loading ? "Executing..." : "Run Live Query"}
          </Button>
          <Link href="/dashboard">
            <Button type="button" variant="outline" size="sm">
              Full Workspace
              <ArrowRight className="h-3.5 w-3.5" />
            </Button>
          </Link>
        </div>
      </div>

      <div className="grid gap-0 lg:grid-cols-2">
        <div className="border-b lg:border-b-0 lg:border-r border-[var(--border)] bg-[var(--bg)]/50 p-4 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)]">
              Natural Language Prompt
            </span>
            <Badge variant="green">
              <ShieldCheck className="h-3 w-3" />
              SQLGlot Verified
            </Badge>
          </div>
          <div className="rounded-lg border border-[var(--border)] bg-[var(--surface)] px-3 py-2 text-sm font-medium">
            {activeQuery.question}
          </div>
          <div className="rounded-lg border border-[var(--border)] bg-[var(--surface)]">
            <SqlCodeHighlight sql={activeQuery.sql} />
          </div>
        </div>

        <div className="p-4 space-y-4">
          {error ? (
            <div className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-300">
              {error}
            </div>
          ) : null}

          {!result && !loading && !error ? (
            <div className="flex h-full min-h-[240px] flex-col items-center justify-center text-center p-4">
              <CheckCircle2 className="h-8 w-8 text-blue-400/80 mb-2" />
              <p className="text-sm font-medium">
                Execute against the live SQLite e-commerce dataset
              </p>
              <p className="mt-1 max-w-sm text-xs text-[var(--text-muted)]">
                Click &ldquo;Run Live Query&rdquo; to execute this SQL against
                100 customers, 100 products, 500 orders, and 1,500 order items
                with zero AI quota spent.
              </p>
            </div>
          ) : null}

          {result ? (
            <div className="space-y-4">
              <ResultsChart result={result} />
              <ResultsTable result={result} loading={loading} />
            </div>
          ) : loading ? (
            <ResultsTable result={null} loading={true} />
          ) : null}
        </div>
      </div>
    </Card>
  );
}
