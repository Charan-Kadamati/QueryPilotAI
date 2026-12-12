"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { BarChart3, LineChart as LineChartIcon, PieChart as PieChartIcon } from "lucide-react";
import type { ExecuteResponse } from "@/types/querypilot";
import { type ChartKind, detectChartConfig } from "@/lib/chart-detector";
import { Button } from "@/components/ui/primitives";

const CHART_COLORS = [
  "#3b82f6",
  "#8b5cf6",
  "#10b981",
  "#f59e0b",
  "#ec4899",
  "#06b6d4",
  "#6366f1",
  "#84cc16",
];

export function ResultsChart({ result }: { result: ExecuteResponse | null }) {
  const recommendation = useMemo(() => {
    if (!result) return null;
    return detectChartConfig(result.columns, result.rows);
  }, [result]);

  const [chartKind, setChartKind] = useState<ChartKind>("bar");

  useEffect(() => {
    if (recommendation) {
      setChartKind(recommendation.defaultKind);
    }
  }, [recommendation]);

  if (!result) {
    return null;
  }

  if (!recommendation) {
    return (
      <div className="rounded-lg border border-dashed border-[var(--border)] bg-[var(--surface-muted)]/30 p-5 text-center text-xs text-[var(--text-muted)]">
        Chart view is only generated when returned data contains a clear categorical or time-series label paired with numeric metric(s) (2–50 rows).
      </div>
    );
  }

  const activeKind = recommendation.supportedKinds.includes(chartKind)
    ? chartKind
    : recommendation.defaultKind;

  return (
    <div className="space-y-3 rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h4 className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)]">
            Query Visualization
          </h4>
          <p className="text-xs text-[var(--text-muted)]">
            {recommendation.metricColumns.join(", ")} by{" "}
            {recommendation.labelColumn}
          </p>
        </div>

        <div className="flex items-center gap-1 rounded-lg border border-[var(--border)] bg-[var(--surface-muted)] p-0.5">
          {recommendation.supportedKinds.includes("bar") ? (
            <Button
              type="button"
              size="sm"
              variant={activeKind === "bar" ? "primary" : "ghost"}
              onClick={() => setChartKind("bar")}
            >
              <BarChart3 className="h-3.5 w-3.5" />
              Bar
            </Button>
          ) : null}
          {recommendation.supportedKinds.includes("line") ? (
            <Button
              type="button"
              size="sm"
              variant={activeKind === "line" ? "primary" : "ghost"}
              onClick={() => setChartKind("line")}
            >
              <LineChartIcon className="h-3.5 w-3.5" />
              Line
            </Button>
          ) : null}
          {recommendation.supportedKinds.includes("pie") ? (
            <Button
              type="button"
              size="sm"
              variant={activeKind === "pie" ? "primary" : "ghost"}
              onClick={() => setChartKind("pie")}
            >
              <PieChartIcon className="h-3.5 w-3.5" />
              Pie
            </Button>
          ) : null}
        </div>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          {activeKind === "line" ? (
            <LineChart
              data={recommendation.data}
              margin={{ top: 10, right: 20, left: 10, bottom: 25 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.18)" />
              <XAxis
                dataKey={recommendation.labelColumn}
                tick={{ fill: "#94a3b8", fontSize: 11 }}
                angle={-20}
                textAnchor="end"
              />
              <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0f172a",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  fontSize: "12px",
                  color: "#f8fafc",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              {recommendation.metricColumns.map((metric, idx) => (
                <Line
                  key={metric}
                  type="monotone"
                  dataKey={metric}
                  stroke={CHART_COLORS[idx % CHART_COLORS.length]}
                  strokeWidth={2.2}
                  dot={{ r: 3 }}
                  activeDot={{ r: 5 }}
                />
              ))}
            </LineChart>
          ) : activeKind === "pie" ? (
            <PieChart>
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0f172a",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  fontSize: "12px",
                  color: "#f8fafc",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              <Pie
                data={recommendation.data}
                dataKey={recommendation.metricColumns[0]}
                nameKey={recommendation.labelColumn}
                cx="50%"
                cy="50%"
                outerRadius={95}
                innerRadius={45}
                paddingAngle={2}
              >
                {recommendation.data.map((_, idx) => (
                  <Cell
                    key={idx}
                    fill={CHART_COLORS[idx % CHART_COLORS.length]}
                  />
                ))}
              </Pie>
            </PieChart>
          ) : (
            <BarChart
              data={recommendation.data}
              margin={{ top: 10, right: 20, left: 10, bottom: 25 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.18)" />
              <XAxis
                dataKey={recommendation.labelColumn}
                tick={{ fill: "#94a3b8", fontSize: 11 }}
                angle={-20}
                textAnchor="end"
                interval={0}
              />
              <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0f172a",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  fontSize: "12px",
                  color: "#f8fafc",
                }}
              />
              <Legend wrapperStyle={{ fontSize: "12px" }} />
              {recommendation.metricColumns.map((metric, idx) => (
                <Bar
                  key={metric}
                  dataKey={metric}
                  fill={CHART_COLORS[idx % CHART_COLORS.length]}
                  radius={[4, 4, 0, 0]}
                />
              ))}
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
