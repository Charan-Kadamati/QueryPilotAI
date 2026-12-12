import type { CellValue, CustomColumnDef, CustomCSVDataset } from "@/types/querypilot";

export const MAX_CSV_BYTES = 512 * 1024; // 512 KB
export const MAX_CSV_ROWS = 2000;
export const MAX_CSV_COLUMNS = 30;

export function sanitizeIdentifier(raw: string, fallback: string): string {
  let cleaned = raw
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9_]+/g, "_")
    .replace(/^_+|_+$/g, "");
  if (!cleaned || /^\d/.test(cleaned) || cleaned.startsWith("sqlite_")) {
    cleaned = `${fallback}_${cleaned || "data"}`;
  }
  return cleaned.slice(0, 40);
}

/**
 * Parse RFC-4180 CSV text in the browser into a typed CustomCSVDataset.
 * Never persists data on the server.
 */
export function parseCsvText(
  csvText: string,
  fileName: string = "uploaded_csv"
): CustomCSVDataset {
  const normalized = csvText.replace(/^\uFEFF/, "").trim();
  if (!normalized) {
    throw new Error("The uploaded CSV file is empty.");
  }

  const parsedRows: string[][] = [];
  let currentRow: string[] = [];
  let currentCell = "";
  let inQuotes = false;

  for (let i = 0; i < normalized.length; i += 1) {
    const ch = normalized[i];
    const next = normalized[i + 1];

    if (inQuotes) {
      if (ch === '"' && next === '"') {
        currentCell += '"';
        i += 1;
      } else if (ch === '"') {
        inQuotes = false;
      } else {
        currentCell += ch;
      }
    } else if (ch === '"') {
      inQuotes = true;
    } else if (ch === ",") {
      currentRow.push(currentCell);
      currentCell = "";
    } else if (ch === "\r" && next === "\n") {
      currentRow.push(currentCell);
      parsedRows.push(currentRow);
      currentRow = [];
      currentCell = "";
      i += 1;
    } else if (ch === "\n" || ch === "\r") {
      currentRow.push(currentCell);
      parsedRows.push(currentRow);
      currentRow = [];
      currentCell = "";
    } else {
      currentCell += ch;
    }
  }
  currentRow.push(currentCell);
  if (currentRow.some((cell) => cell.trim() !== "")) {
    parsedRows.push(currentRow);
  }

  if (parsedRows.length < 2) {
    throw new Error("CSV must include a header row and at least one data row.");
  }

  const rawHeaders = parsedRows[0];
  if (rawHeaders.length > MAX_CSV_COLUMNS) {
    throw new Error(`CSV exceeds maximum of ${MAX_CSV_COLUMNS} columns.`);
  }

  const dataRows = parsedRows.slice(1).filter((r) => r.some((c) => c.trim() !== ""));
  if (dataRows.length === 0) {
    throw new Error("CSV contains no non-empty data rows.");
  }
  if (dataRows.length > MAX_CSV_ROWS) {
    throw new Error(`CSV exceeds maximum of ${MAX_CSV_ROWS} rows (found ${dataRows.length}).`);
  }

  const usedNames = new Set<string>();
  const colNames = rawHeaders.map((header, idx) => {
    const base = sanitizeIdentifier(header, `col_${idx + 1}`);
    let candidate = base;
    let suffix = 2;
    while (usedNames.has(candidate)) {
      candidate = `${base.slice(0, 34)}_${suffix}`;
      suffix += 1;
    }
    usedNames.add(candidate);
    return candidate;
  });

  const colCount = colNames.length;
  const inferredTypes: CustomColumnDef["data_type"][] = [];

  for (let c = 0; c < colCount; c += 1) {
    const samples = dataRows
      .map((r) => (r[c] ?? "").trim())
      .filter((v) => v !== "" && v.toUpperCase() !== "NULL");

    if (samples.length === 0) {
      inferredTypes.push("TEXT");
    } else if (samples.every((v) => /^-?\d+$/.test(v))) {
      inferredTypes.push("INTEGER");
    } else if (samples.every((v) => /^-?\d+(?:\.\d+)?$/.test(v))) {
      inferredTypes.push("REAL");
    } else {
      inferredTypes.push("TEXT");
    }
  }

  const typedRows: CellValue[][] = dataRows.map((row) =>
    colNames.map((_, c) => {
      const rawVal = (row[c] ?? "").trim();
      if (rawVal === "" || rawVal.toUpperCase() === "NULL") {
        return null;
      }
      if (inferredTypes[c] === "INTEGER") {
        return Number.parseInt(rawVal, 10);
      }
      if (inferredTypes[c] === "REAL") {
        return Number.parseFloat(rawVal);
      }
      return rawVal;
    })
  );

  const baseFileName = fileName.replace(/\.[^.]+$/, "");
  const tableName = sanitizeIdentifier(baseFileName, "csv");

  return {
    table_name: tableName,
    columns: colNames.map((name, idx) => ({
      name,
      data_type: inferredTypes[idx],
    })),
    rows: typedRows,
  };
}
