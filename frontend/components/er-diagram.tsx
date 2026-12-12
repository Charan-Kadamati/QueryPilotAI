"use client";

import { useState } from "react";
import { KeyRound, Link2, Maximize2, X } from "lucide-react";
import type { SchemaResponse, TableSchema } from "@/types/querypilot";
import { Badge, Button } from "@/components/ui/primitives";

interface NodePos {
  x: number;
  y: number;
}

const DEFAULT_POSITIONS: Record<string, NodePos> = {
  categories: { x: 20, y: 20 },
  customers: { x: 245, y: 20 },
  products: { x: 20, y: 155 },
  orders: { x: 245, y: 155 },
  order_items: { x: 132, y: 295 },
};

const NODE_W = 195;
const NODE_H = 104;

function getTablePositions(tables: TableSchema[]): Record<string, NodePos> {
  const positions: Record<string, NodePos> = {};
  const allKnown = tables.every((t) => Boolean(DEFAULT_POSITIONS[t.name]));
  if (allKnown) {
    for (const t of tables) {
      positions[t.name] = DEFAULT_POSITIONS[t.name];
    }
    return positions;
  }

  tables.forEach((t, idx) => {
    const col = idx % 2;
    const row = Math.floor(idx / 2);
    positions[t.name] = {
      x: tables.length === 1 ? 132 : 20 + col * 225,
      y: 24 + row * 140,
    };
  });
  return positions;
}

function DiagramCanvas({
  schema,
  selectedTable,
  onSelectTable,
  onPeekTable,
}: {
  schema: SchemaResponse;
  selectedTable: string | null;
  onSelectTable: (name: string) => void;
  onPeekTable?: (tableName: string) => void;
}) {
  const positions = getTablePositions(schema.tables);
  const maxY = Math.max(
    220,
    ...Object.values(positions).map((p) => p.y + NODE_H + 28)
  );
  const canvasWidth = 460;

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto rounded-lg border border-[var(--border)] bg-[var(--bg)]/60 p-2">
        <div
          className="relative mx-auto"
          style={{ width: `${canvasWidth}px`, height: `${maxY}px` }}
        >
          {/* Relationship Connectors */}
          <svg
            width={canvasWidth}
            height={maxY}
            className="pointer-events-none absolute inset-0"
            aria-hidden="true"
          >
            {schema.relationships.map((rel, idx) => {
              const from = positions[rel.from_table];
              const to = positions[rel.to_table];
              if (!from || !to) return null;

              const x1 = from.x + NODE_W / 2;
              const y1 = from.y + NODE_H / 2;
              const x2 = to.x + NODE_W / 2;
              const y2 = to.y + NODE_H / 2;
              const midY = (y1 + y2) / 2;
              const isHighlighted =
                selectedTable === rel.from_table ||
                selectedTable === rel.to_table;

              return (
                <g key={idx}>
                  <path
                    d={`M ${x1} ${y1} C ${x1} ${midY}, ${x2} ${midY}, ${x2} ${y2}`}
                    fill="none"
                    stroke={isHighlighted ? "#60a5fa" : "rgba(148,163,184,0.35)"}
                    strokeWidth={isHighlighted ? 2.2 : 1.4}
                    strokeDasharray={isHighlighted ? undefined : "4 3"}
                  />
                  <circle
                    cx={(x1 + x2) / 2}
                    cy={midY}
                    r={3.5}
                    fill={isHighlighted ? "#a78bfa" : "#64748b"}
                  />
                </g>
              );
            })}
          </svg>

          {/* Interactive Table Cards */}
          {schema.tables.map((table) => {
            const pos = positions[table.name] ?? { x: 20, y: 20 };
            const isSelected = selectedTable === table.name;
            const isRelated =
              selectedTable !== null &&
              schema.relationships.some(
                (r) =>
                  (r.from_table === selectedTable && r.to_table === table.name) ||
                  (r.to_table === selectedTable && r.from_table === table.name)
              );

            return (
              <button
                key={table.name}
                type="button"
                onClick={() => onSelectTable(table.name)}
                style={{
                  left: `${pos.x}px`,
                  top: `${pos.y}px`,
                  width: `${NODE_W}px`,
                }}
                className={`absolute rounded-lg border p-2 text-left transition-all cursor-pointer shadow-sm ${
                  isSelected
                    ? "border-blue-500 bg-[var(--surface)] ring-2 ring-blue-500/30 z-10"
                    : isRelated
                    ? "border-purple-400/60 bg-[var(--surface)] z-10"
                    : "border-[var(--border)] bg-[var(--surface)] hover:border-blue-400/50"
                }`}
              >
                <div className="flex items-center justify-between gap-1 border-b border-[var(--border)] pb-1 mb-1">
                  <span className="truncate text-[11px] font-bold text-blue-400">
                    {table.name}
                  </span>
                  {typeof table.row_count === "number" ? (
                    <span className="text-[10px] text-[var(--text-muted)]">
                      {table.row_count}
                    </span>
                  ) : null}
                </div>
                <div className="space-y-0.5">
                  {table.columns.slice(0, 4).map((col) => (
                    <div
                      key={col.name}
                      className="flex items-center justify-between gap-1 font-mono text-[10px]"
                    >
                      <span className="flex items-center gap-1 truncate text-[var(--text)]">
                        {col.is_primary_key ? (
                          <KeyRound className="h-2.5 w-2.5 shrink-0 text-amber-400" />
                        ) : col.is_foreign_key ? (
                          <Link2 className="h-2.5 w-2.5 shrink-0 text-purple-400" />
                        ) : (
                          <span className="h-1 w-1 rounded-full bg-slate-500 ml-0.5 mr-0.5" />
                        )}
                        <span className="truncate">{col.name}</span>
                      </span>
                      <span className="shrink-0 text-[9px] text-[var(--text-muted)]">
                        {col.data_type}
                      </span>
                    </div>
                  ))}
                  {table.columns.length > 4 ? (
                    <div className="text-[9px] text-[var(--text-muted)]">
                      +{table.columns.length - 4} more
                    </div>
                  ) : null}
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* Selected Table Inspector */}
      {selectedTable ? (
        (() => {
          const tbl = schema.tables.find((t) => t.name === selectedTable);
          if (!tbl) return null;
          const rels = schema.relationships.filter(
            (r) => r.from_table === tbl.name || r.to_table === tbl.name
          );
          return (
            <div className="rounded-lg border border-[var(--border)] bg-[var(--surface)] p-2.5 text-xs space-y-2">
              <div className="flex items-center justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <span className="font-semibold text-blue-400">{tbl.name}</span>
                  <Badge variant="neutral">{tbl.columns.length} cols</Badge>
                </div>
                {onPeekTable ? (
                  <Button
                    type="button"
                    size="sm"
                    variant="outline"
                    onClick={() => onPeekTable(tbl.name)}
                  >
                    Peek Rows
                  </Button>
                ) : null}
              </div>
              <p className="text-[11px] text-[var(--text-muted)]">
                {tbl.description}
              </p>
              {rels.length > 0 ? (
                <div className="space-y-0.5 border-t border-[var(--border)] pt-1.5">
                  {rels.map((r, i) => (
                    <div
                      key={i}
                      className="flex items-center gap-1 font-mono text-[10px] text-purple-300"
                    >
                      <Link2 className="h-2.5 w-2.5 shrink-0" />
                      {r.from_table}.{r.from_column} → {r.to_table}.{r.to_column}
                    </div>
                  ))}
                </div>
              ) : null}
            </div>
          );
        })()
      ) : (
        <p className="text-[11px] text-[var(--text-muted)] px-1">
          Click any table node to highlight its foreign-key relationships.
        </p>
      )}
    </div>
  );
}

export function InteractiveERDiagram({
  schema,
  onPeekTable,
}: {
  schema: SchemaResponse;
  onPeekTable?: (tableName: string) => void;
}) {
  const [selectedTable, setSelectedTable] = useState<string | null>(
    schema.tables[0]?.name ?? null
  );
  const [modalOpen, setModalOpen] = useState(false);

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between px-1">
        <span className="text-[11px] text-[var(--text-muted)]">
          Interactive ER Diagram
        </span>
        <button
          type="button"
          onClick={() => setModalOpen(true)}
          className="inline-flex items-center gap-1 text-[11px] text-blue-400 hover:underline cursor-pointer"
        >
          <Maximize2 className="h-3 w-3" />
          Expand
        </button>
      </div>

      <DiagramCanvas
        schema={schema}
        selectedTable={selectedTable}
        onSelectTable={setSelectedTable}
        onPeekTable={onPeekTable}
      />

      {modalOpen ? (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Entity Relationship Diagram"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm"
        >
          <div className="w-full max-w-2xl rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4 shadow-xl space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-semibold">
                  Entity-Relationship (ER) Diagram
                </h3>
                <p className="text-xs text-[var(--text-muted)]">
                  Engine: {schema.database_engine.toUpperCase()} ({schema.sql_dialect})
                </p>
              </div>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={() => setModalOpen(false)}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>

            <DiagramCanvas
              schema={schema}
              selectedTable={selectedTable}
              onSelectTable={setSelectedTable}
              onPeekTable={(name) => {
                setModalOpen(false);
                onPeekTable?.(name);
              }}
            />
          </div>
        </div>
      ) : null}
    </div>
  );
}
