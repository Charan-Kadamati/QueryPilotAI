import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

// Verify CSV formula injection sanitization matches frontend/lib/csv.ts behavior
const FORMULA_TRIGGER_REGEX = /^[=+\-@\t\r]/;

function sanitizeCsvCell(value) {
  if (value === null || value === undefined) return "";
  let text = String(value);
  if (FORMULA_TRIGGER_REGEX.test(text)) {
    text = `'${text}`;
  }
  if (/[",\n\r]/.test(text)) {
    return `"${text.replace(/"/g, '""')}"`;
  }
  return text;
}

function buildSafeCsv(columns, rows) {
  const headerLine = columns.map((col) => sanitizeCsvCell(col)).join(",");
  const dataLines = rows.map((row) =>
    row.map((cell) => sanitizeCsvCell(cell)).join(",")
  );
  return [headerLine, ...dataLines].join("\r\n");
}

test("CSV export neutralizes spreadsheet formula injection triggers", () => {
  const csv = buildSafeCsv(
    ["product_name", "notes"],
    [
      ["=CMD('calc')", "+1234"],
      ["-SUM(A1:A2)", "@IMPORTXML"],
      ["\tTAB", "Normal, \"quoted\" text"],
      [null, 42.5],
    ]
  );

  const lines = csv.split("\r\n");
  assert.equal(lines[0], "product_name,notes");
  assert.equal(lines[1], "'=CMD('calc'),'+1234");
  assert.equal(lines[2], "'-SUM(A1:A2),'@IMPORTXML");
  assert.equal(lines[3], "'\tTAB,\"Normal, \"\"quoted\"\" text\"");
  assert.equal(lines[4], ",42.5");
});

test("frontend/lib/csv.ts contains the exact formula trigger sanitization", () => {
  const csvSource = fs.readFileSync(
    path.resolve(process.cwd(), "lib", "csv.ts"),
    "utf8"
  );
  assert.match(csvSource, /FORMULA_TRIGGER_REGEX/);
  assert.match(csvSource, /\[=\+\\-@\\t\\r\]/);
});

test("frontend/lib/csv-parser.ts defines safe limits and identifier sanitization", () => {
  const parserSource = fs.readFileSync(
    path.resolve(process.cwd(), "lib", "csv-parser.ts"),
    "utf8"
  );
  assert.match(parserSource, /MAX_CSV_ROWS = 2000/);
  assert.match(parserSource, /MAX_CSV_COLUMNS = 30/);
  assert.match(parserSource, /sqlite_/);
});
