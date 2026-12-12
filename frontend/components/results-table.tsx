"use client";

import { useEffect, useState } from "react";
import {
  ChevronLeft,
  ChevronRight,
  Clock,
  Download,
  Rows3,
  TableProperties,
} from "lucide-react";
import type { CellValue, ExecuteResponse } from "@/types/querypilot";
import { downloadCsv } from "@/lib/csv";
import { Badge, Button } from "@/components/ui/primitives";

const PAGE_SIZE = 15;

function formatCell(value: CellValue): React.ReactNode {
  if (value === null || value === undefined) {
    return (
      <span className="rounded bg-slate-500/15 px-1.5 py-0.5 font-mono text-[11px] text-slate-400">
        NULL
      </span>
    );
  }
  if (typeof value === "number") {
    const formatted = Number.isInteger(value)
      ? value.toLocaleString()
      : value.toLocaleString(undefined, {
          minimumFractionDigits: 2,
          maximumFractionDigits: 2,
        });
    return <span className="font-mono tabular-nums">{formatted}</span>;
  }
  if (typeof value === "boolean") {
    return (
      <span className="font-mono text-xs text-purple-400">
        {String(value)}
      </span>
    );
  }
  return <span className="break-words">{value}</span>;
}

export function ResultsTable({
  result,
  loading,
}: {
  result: ExecuteResponse | null;
  loading: boolean;
}) {
  const [page, setPage] = useState(1);

  useEffect(() => {
    setPage(1);
  }, [result]);

  if (loading) {
    return (
      <div className="space-y-2 p-4">
        <div className="h-7 w-48 animate-pulse rounded bg-[var(--surface-muted)]" />
        <div className="h-44 animate-pulse rounded-lg bg-[var(--surface-muted)]" />
      </div>
    );
  }

  if (!result) {
    return (
      <div className="flex flex-col items-center justify-center py-12 px-4 text-center">
        <TableProperties className="h-8 w-8 text-[var(--text-muted)]/60 mb-2.5" />
        <p className="text-sm font-medium text-[var(--text)]">
          No query executed yet
        </p>
        <p className="mt-1 max-w-md text-xs text-[var(--text-muted)]">
          Ask a question in English or edit a SELECT query above, then click{" "}
          <span className="font-semibold text-[var(--text)]">Execute SQL</span>{" "}
          to run it against the read-only database.
        </p>
      </div>
    );
  }

  const totalPages = Math.max(1, Math.ceil(result.rows.length / PAGE_SIZE));
  const safePage = Math.min(page, totalPages);
  const startIdx = (safePage - 1) * PAGE_SIZE;
  const pageRows = result.rows.slice(startIdx, startIdx + PAGE_SIZE);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 px-1">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="green">
            <Rows3 className="h-3 w-3" />
            {result.row_count} {result.row_count === 1 ? "row" : "rows"}
          </Badge>
          <Badge variant="blue">
            <Clock className="h-3 w-3" />
            {result.execution_time_ms.toFixed(2)} ms
          </Badge>
          {result.truncated ? (
            <Badge variant="amber">Capped at {result.row_count} rows</Badge>
          ) : null}
        </div>

        <Button
          type="button"
          variant="outline"
          size="sm"
          disabled={result.rows.length === 0}
          onClick={() =>
            downloadCsv("querypilot-results.csv", result.columns, result.rows)
          }
        >
          <Download className="h-3.5 w-3.5" />
          Download CSV
        </Button>
      </div>

      {result.rows.length === 0 ? (
        <div className="rounded-lg border border-[var(--border)] bg-[var(--surface-muted)]/50 py-10 text-center text-xs text-[var(--text-muted)]">
          Query executed successfully and returned 0 matching rows.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-[var(--border)]">
          <table className="w-full border-collapse text-left text-xs">
            <thead className="bg-[var(--surface-muted)] text-[11px] uppercase tracking-wider text-[var(--text-muted)]">
              <tr>
                <th className="w-10 border-b border-[var(--border)] px-3 py-2.5 font-mono">
                  #
                </th>
                {result.columns.map((col) => (
                  <th
                    key={col}
                    className="border-b border-[var(--border)] px-3 py-2.5 font-mono font-semibold text-[var(--text)] whitespace-nowrap"
                  >
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-[var(--border)] bg-[var(--surface)]">
              {pageRows.map((row, rowOffset) => (
                <tr
                  key={startIdx + rowOffset}
                  className="hover:bg-[var(--surface-muted)]/60 transition-colors"
                >
                  <td className="px-3 py-2 font-mono text-[11px] text-[var(--text-muted)]">
                    {startIdx + rowOffset + 1}
                  </td>
                  {row.map((cell, cellIdx) => (
                    <td
                      key={cellIdx}
                      className="max-w-[260px] truncate px-3 py-2 text-[var(--text)]"
                      title={cell === null ? "NULL" : String(cell)}
                    >
                      {formatCell(cell)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {totalPages > 1 ? (
        <div className="flex items-center justify-between text-xs text-[var(--text-muted)]">
          <span>
            Showing {startIdx + 1}–
            {Math.min(startIdx + PAGE_SIZE, result.rows.length)} of{" "}
            {result.rows.length} rows
          </span>
          <div className="flex items-center gap-1.5">
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={safePage <= 1}
              onClick={() => setPage((p) => Math.max(1, p - 1))}
            >
              <ChevronLeft className="h-3.5 w-3.5" />
              Prev
            </Button>
            <span className="px-2 font-mono">
              {safePage} / {totalPages}
            </span>
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={safePage >= totalPages}
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            >
              Next
              <ChevronRight className="h-3.5 w-3.5" />
            </Button>
          </div>
        </div>
      ) : null}
    </div>
  );
}
