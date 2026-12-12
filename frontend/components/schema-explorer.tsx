"use client";

import { useState } from "react";
import {
  ChevronDown,
  ChevronRight,
  Database,
  FileSpreadsheet,
  KeyRound,
  Link2,
  List,
  Network,
  RotateCcw,
  Table2,
  Upload,
} from "lucide-react";
import type { CustomCSVDataset, SchemaResponse } from "@/types/querypilot";
import { MAX_CSV_BYTES, parseCsvText } from "@/lib/csv-parser";
import { InteractiveERDiagram } from "@/components/er-diagram";
import { Badge, Button } from "@/components/ui/primitives";

export function SchemaExplorer({
  schema,
  loading,
  error,
  csvDataset,
  onUploadCsv,
  onClearCsv,
  onSelectTableQuery,
}: {
  schema: SchemaResponse | null;
  loading: boolean;
  error: string | null;
  csvDataset?: CustomCSVDataset | null;
  onUploadCsv?: (dataset: CustomCSVDataset) => void;
  onClearCsv?: () => void;
  onSelectTableQuery?: (tableName: string) => void;
}) {
  const [viewMode, setViewMode] = useState<"list" | "er">("list");
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [expandedTables, setExpandedTables] = useState<Record<string, boolean>>({
    customers: true,
    orders: true,
    order_items: false,
    products: false,
    categories: false,
  });

  const activeSchema: SchemaResponse | null = csvDataset
    ? {
        database_engine: "sqlite-memory",
        sql_dialect: "sqlite",
        tables: [
          {
            name: csvDataset.table_name,
            description: "Uploaded CSV table (kept in browser memory only).",
            row_count: csvDataset.rows.length,
            columns: csvDataset.columns.map((c) => ({
              name: c.name,
              data_type: c.data_type,
              nullable: true,
              is_primary_key: false,
              is_foreign_key: false,
              references: null,
            })),
          },
        ],
        relationships: [],
        business_definitions: {},
      }
    : schema;

  const toggleTable = (name: string) => {
    setExpandedTables((prev) => ({ ...prev, [name]: !prev[name] }));
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file || !onUploadCsv) return;
    setUploadError(null);

    if (file.size > MAX_CSV_BYTES) {
      setUploadError("CSV file must be 512 KB or smaller.");
      return;
    }

    try {
      const text = await file.text();
      const parsed = parseCsvText(text, file.name);
      setExpandedTables({ [parsed.table_name]: true });
      onUploadCsv(parsed);
    } catch (err) {
      setUploadError(
        err instanceof Error ? err.message : "Could not parse CSV file."
      );
    }
  };

  if (loading && !csvDataset) {
    return (
      <div className="space-y-2.5 p-1">
        {[1, 2, 3, 4, 5].map((idx) => (
          <div
            key={idx}
            className="h-10 animate-pulse rounded-lg bg-[var(--surface-muted)]"
          />
        ))}
      </div>
    );
  }

  if ((error || !activeSchema) && !csvDataset) {
    return (
      <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-xs text-red-400">
        {error || "Schema metadata unavailable."}
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Bring Your Own CSV Uploader */}
      {onUploadCsv ? (
        <div className="rounded-lg border border-[var(--border)] bg-[var(--surface-muted)]/50 p-2.5 space-y-2">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-1.5 text-xs font-medium">
              <FileSpreadsheet className="h-3.5 w-3.5 text-emerald-400" />
              <span>{csvDataset ? "Active CSV Dataset" : "Bring Your Own CSV"}</span>
            </div>
            {csvDataset && onClearCsv ? (
              <button
                type="button"
                onClick={onClearCsv}
                className="inline-flex items-center gap-1 text-[11px] text-blue-400 hover:underline cursor-pointer"
              >
                <RotateCcw className="h-3 w-3" />
                Demo DB
              </button>
            ) : null}
          </div>

          <label className="flex cursor-pointer items-center justify-center gap-1.5 rounded-lg border border-dashed border-[var(--border)] bg-[var(--surface)] px-2.5 py-2 text-[11px] font-medium text-[var(--text-muted)] hover:border-blue-500/50 hover:text-[var(--text)] transition-colors">
            <Upload className="h-3.5 w-3.5 text-blue-400" />
            <span>{csvDataset ? "Replace CSV file" : "Upload .csv (≤ 512 KB, 2k rows)"}</span>
            <input
              type="file"
              accept=".csv,text/csv"
              onChange={(e) => void handleFileChange(e)}
              className="sr-only"
            />
          </label>

          {csvDataset ? (
            <p className="text-[10px] text-emerald-400">
              Loaded <span className="font-mono font-semibold">{csvDataset.table_name}</span> ({csvDataset.rows.length} rows, {csvDataset.columns.length} cols) in browser memory.
            </p>
          ) : (
            <p className="text-[10px] text-[var(--text-muted)]">
              Zero server storage: queried ephemerally in memory.
            </p>
          )}

          {uploadError ? (
            <p className="text-[11px] text-red-400">{uploadError}</p>
          ) : null}
        </div>
      ) : null}

      {/* Engine + List / ER Toggle */}
      {activeSchema ? (
        <>
          <div className="flex items-center justify-between gap-2 rounded-lg border border-[var(--border)] bg-[var(--surface-muted)] px-2.5 py-2 text-xs">
            <div className="flex items-center gap-1.5 font-medium truncate">
              <Database className="h-3.5 w-3.5 shrink-0 text-blue-400" />
              <span className="truncate">
                {activeSchema.database_engine.toUpperCase()}
              </span>
            </div>

            <div className="flex items-center gap-1 rounded-md border border-[var(--border)] bg-[var(--surface)] p-0.5">
              <button
                type="button"
                onClick={() => setViewMode("list")}
                title="Table List View"
                className={`inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-medium cursor-pointer ${
                  viewMode === "list"
                    ? "bg-blue-600 text-white"
                    : "text-[var(--text-muted)]"
                }`}
              >
                <List className="h-3 w-3" />
                List
              </button>
              <button
                type="button"
                onClick={() => setViewMode("er")}
                title="Interactive ER Diagram"
                className={`inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[10px] font-medium cursor-pointer ${
                  viewMode === "er"
                    ? "bg-blue-600 text-white"
                    : "text-[var(--text-muted)]"
                }`}
              >
                <Network className="h-3 w-3" />
                ER
              </button>
            </div>
          </div>

          {viewMode === "er" ? (
            <InteractiveERDiagram
              schema={activeSchema}
              onPeekTable={onSelectTableQuery}
            />
          ) : (
            <>
              <div className="space-y-1.5">
                {activeSchema.tables.map((table) => {
                  const isOpen = !!expandedTables[table.name];
                  return (
                    <div
                      key={table.name}
                      className="rounded-lg border border-[var(--border)] bg-[var(--surface)] overflow-hidden"
                    >
                      <div className="flex items-center justify-between px-2.5 py-2 hover:bg-[var(--surface-muted)] transition-colors">
                        <button
                          type="button"
                          onClick={() => toggleTable(table.name)}
                          className="flex flex-1 items-center gap-2 text-left text-xs font-semibold cursor-pointer"
                          aria-expanded={isOpen}
                        >
                          {isOpen ? (
                            <ChevronDown className="h-3.5 w-3.5 text-[var(--text-muted)]" />
                          ) : (
                            <ChevronRight className="h-3.5 w-3.5 text-[var(--text-muted)]" />
                          )}
                          <Table2 className="h-3.5 w-3.5 text-blue-400" />
                          <span className="truncate">{table.name}</span>
                        </button>
                        <div className="flex items-center gap-1.5">
                          {typeof table.row_count === "number" ? (
                            <span className="text-[11px] text-[var(--text-muted)]">
                              {table.row_count} rows
                            </span>
                          ) : null}
                          {onSelectTableQuery ? (
                            <Button
                              type="button"
                              size="sm"
                              variant="ghost"
                              onClick={() => onSelectTableQuery(table.name)}
                              title={`Preview ${table.name}`}
                              className="h-6 px-1.5 text-[10px] text-blue-400"
                            >
                              Peek
                            </Button>
                          ) : null}
                        </div>
                      </div>

                      {isOpen ? (
                        <div className="border-t border-[var(--border)] bg-[var(--bg)]/40 px-2.5 py-2 space-y-1">
                          <p className="text-[11px] text-[var(--text-muted)] pb-1">
                            {table.description}
                          </p>
                          {table.columns.map((col) => (
                            <div
                              key={col.name}
                              className="flex items-center justify-between py-0.5 text-[11px] font-mono"
                            >
                              <div className="flex items-center gap-1.5 min-w-0">
                                {col.is_primary_key ? (
                                  <span title="Primary Key">
                                    <KeyRound className="h-3 w-3 shrink-0 text-amber-400" />
                                  </span>
                                ) : col.is_foreign_key ? (
                                  <span title={`Foreign Key -> ${col.references}`}>
                                    <Link2 className="h-3 w-3 shrink-0 text-purple-400" />
                                  </span>
                                ) : (
                                  <span className="inline-block h-1.5 w-1.5 shrink-0 rounded-full bg-slate-500/50 ml-0.5 mr-1" />
                                )}
                                <span className="truncate text-[var(--text)]">
                                  {col.name}
                                </span>
                              </div>
                              <span className="ml-2 shrink-0 text-[10px] text-[var(--text-muted)]">
                                {col.data_type}
                              </span>
                            </div>
                          ))}
                        </div>
                      ) : null}
                    </div>
                  );
                })}
              </div>

              {activeSchema.relationships.length > 0 ? (
                <div className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-2.5">
                  <div className="mb-1.5 flex items-center justify-between">
                    <span className="text-[11px] font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                      Relationships
                    </span>
                    <Badge variant="purple">
                      {activeSchema.relationships.length} FKs
                    </Badge>
                  </div>
                  <div className="space-y-1">
                    {activeSchema.relationships.map((rel, idx) => (
                      <div
                        key={idx}
                        className="flex items-center gap-1.5 text-[11px] font-mono text-[var(--text-muted)]"
                      >
                        <Link2 className="h-3 w-3 shrink-0 text-purple-400" />
                        <span className="truncate">
                          {rel.from_table}.{rel.from_column} → {rel.to_table}.
                          {rel.to_column}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              ) : null}
            </>
          )}
        </>
      ) : null}
    </div>
  );
}
