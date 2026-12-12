import type { CellValue } from "@/types/querypilot";

const FORMULA_TRIGGER_REGEX = /^[=+\-@\t\r]/;

/**
 * Neutralize potential spreadsheet formula injection payloads (=, +, -, @, tab, CR)
 * and apply RFC 4180 CSV escaping.
 */
export function sanitizeCsvCell(value: CellValue): string {
  if (value === null || value === undefined) {
    return "";
  }
  let text = String(value);
  if (FORMULA_TRIGGER_REGEX.test(text)) {
    text = `'${text}`;
  }
  if (/[",\n\r]/.test(text)) {
    return `"${text.replace(/"/g, '""')}"`;
  }
  return text;
}

export function buildSafeCsv(columns: string[], rows: CellValue[][]): string {
  const headerLine = columns.map((col) => sanitizeCsvCell(col)).join(",");
  const dataLines = rows.map((row) =>
    row.map((cell) => sanitizeCsvCell(cell)).join(",")
  );
  return [headerLine, ...dataLines].join("\r\n");
}

export function downloadCsv(
  filename: string,
  columns: string[],
  rows: CellValue[][]
): void {
  const csvContent = buildSafeCsv(columns, rows);
  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}
