import type { CellValue } from "@/types/querypilot";

export type ChartKind = "bar" | "line" | "pie";

export interface ChartRecommendation {
  defaultKind: ChartKind;
  supportedKinds: ChartKind[];
  labelColumn: string;
  metricColumns: string[];
  data: Array<Record<string, string | number>>;
}

const TIME_COL_PATTERN = /(month|date|day|year|week|quarter|period|time)/i;
const TIME_VALUE_PATTERN = /^\d{4}(-\d{2})?(-\d{2})?/;
const ID_COLUMN_PATTERN = /(^id$|_id$)/i;

function isNumeric(val: CellValue): val is number {
  return typeof val === "number" && Number.isFinite(val);
}

/**
 * Inspect returned database results and derive an honest chart configuration
 * only when the data supports meaningful visualization.
 */
export function detectChartConfig(
  columns: string[],
  rows: CellValue[][]
): ChartRecommendation | null {
  if (columns.length < 2 || rows.length < 2 || rows.length > 50) {
    return null;
  }

  const labelCandidates: number[] = [];
  const numericCandidates: number[] = [];

  for (let colIdx = 0; colIdx < columns.length; colIdx += 1) {
    const colName = columns[colIdx];
    const nonNullValues = rows
      .map((row) => row[colIdx])
      .filter((v) => v !== null && v !== undefined);
    if (nonNullValues.length === 0) continue;

    const allNumeric = nonNullValues.every((v) => isNumeric(v));
    if (allNumeric) {
      if (!ID_COLUMN_PATTERN.test(colName)) {
        numericCandidates.push(colIdx);
      }
    } else {
      labelCandidates.push(colIdx);
    }
  }

  if (labelCandidates.length === 0 || numericCandidates.length === 0) {
    return null;
  }

  const labelIdx = labelCandidates[0];
  const metricIdxs = numericCandidates.slice(0, 2);
  const labelColumn = columns[labelIdx];
  const metricColumns = metricIdxs.map((idx) => columns[idx]);

  const data = rows.map((row) => {
    const item: Record<string, string | number> = {
      [labelColumn]: row[labelIdx] === null ? "NULL" : String(row[labelIdx]),
    };
    for (const mIdx of metricIdxs) {
      const mVal = row[mIdx];
      item[columns[mIdx]] = isNumeric(mVal) ? mVal : 0;
    }
    return item;
  });

  const sampleLabels = rows
    .slice(0, 5)
    .map((r) => String(r[labelIdx] ?? ""));
  const looksLikeTimeSeries =
    TIME_COL_PATTERN.test(labelColumn) ||
    sampleLabels.every((val) => TIME_VALUE_PATTERN.test(val));

  const singlePositiveMetric =
    metricColumns.length === 1 &&
    data.length <= 8 &&
    data.every((item) => Number(item[metricColumns[0]]) >= 0);

  if (looksLikeTimeSeries) {
    return {
      defaultKind: "line",
      supportedKinds: ["line", "bar"],
      labelColumn,
      metricColumns,
      data,
    };
  }

  if (singlePositiveMetric && data.length <= 6) {
    return {
      defaultKind: "pie",
      supportedKinds: ["bar", "pie"],
      labelColumn,
      metricColumns,
      data,
    };
  }

  return {
    defaultKind: "bar",
    supportedKinds: singlePositiveMetric ? ["bar", "pie"] : ["bar"],
    labelColumn,
    metricColumns,
    data,
  };
}
