"use client";

import React, { useMemo } from "react";

const SQL_KEYWORDS = new Set([
  "SELECT", "FROM", "WHERE", "INNER", "LEFT", "RIGHT", "FULL", "OUTER", "CROSS",
  "JOIN", "ON", "AS", "AND", "OR", "NOT", "IN", "IS", "NULL", "GROUP", "BY",
  "HAVING", "ORDER", "ASC", "DESC", "LIMIT", "OFFSET", "WITH", "UNION", "ALL",
  "DISTINCT", "CASE", "WHEN", "THEN", "ELSE", "END", "BETWEEN", "LIKE", "OVER",
  "PARTITION", "CAST", "EXISTS",
]);

const SQL_FUNCTIONS = new Set([
  "COUNT", "SUM", "AVG", "MIN", "MAX", "STRFTIME", "DATE_FORMAT", "DATE",
  "COALESCE", "IFNULL", "NULLIF", "ROUND", "ABS", "LOWER", "UPPER", "LENGTH",
  "SUBSTR", "SUBSTRING", "TRIM", "ROW_NUMBER", "RANK", "DENSE_RANK", "YEAR",
  "MONTH", "DAY", "JULIANDAY",
]);

interface Token {
  text: string;
  kind: "keyword" | "function" | "string" | "number" | "comment" | "plain";
}

function tokenizeSql(sql: string): Token[] {
  const tokens: Token[] = [];
  const pattern =
    /(--[^\n]*|\/\*[\s\S]*?\*\/|'(?:''|[^'])*'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b|[\s\S])/g;

  let match: RegExpExecArray | null;
  while ((match = pattern.exec(sql)) !== null) {
    const text = match[0];
    if (text.startsWith("--") || text.startsWith("/*")) {
      tokens.push({ text, kind: "comment" });
    } else if (text.startsWith("'")) {
      tokens.push({ text, kind: "string" });
    } else if (/^\d/.test(text)) {
      tokens.push({ text, kind: "number" });
    } else if (/^[A-Za-z_]/.test(text)) {
      const upper = text.toUpperCase();
      if (SQL_KEYWORDS.has(upper)) {
        tokens.push({ text, kind: "keyword" });
      } else if (SQL_FUNCTIONS.has(upper)) {
        tokens.push({ text, kind: "function" });
      } else {
        tokens.push({ text, kind: "plain" });
      }
    } else {
      tokens.push({ text, kind: "plain" });
    }
  }
  return tokens;
}

const TOKEN_CLASSES: Record<Token["kind"], string> = {
  keyword: "text-blue-400 font-semibold",
  function: "text-purple-400 font-medium",
  string: "text-emerald-400",
  number: "text-amber-400",
  comment: "text-slate-500 italic",
  plain: "text-[var(--text)]",
};

export function SqlCodeHighlight({
  sql,
  className = "",
}: {
  sql: string;
  className?: string;
}) {
  const lines = useMemo(() => {
    const rawLines = (sql || "").split("\n");
    return rawLines.map((line) => tokenizeSql(line));
  }, [sql]);

  if (!sql.trim()) {
    return (
      <div className="px-4 py-6 text-xs font-mono text-[var(--text-muted)]">
        -- Generated or manual SQL will appear here
      </div>
    );
  }

  return (
    <pre
      className={`overflow-x-auto p-3.5 text-[13px] leading-relaxed font-mono ${className}`}
    >
      <code>
        {lines.map((lineTokens, lineIdx) => (
          <div key={lineIdx} className="flex">
            <span
              aria-hidden="true"
              className="mr-4 w-6 shrink-0 select-none text-right text-xs text-slate-500/70"
            >
              {lineIdx + 1}
            </span>
            <span className="whitespace-pre-wrap break-words">
              {lineTokens.length === 0
                ? " "
                : lineTokens.map((tok, tokIdx) => (
                    <span key={tokIdx} className={TOKEN_CLASSES[tok.kind]}>
                      {tok.text}
                    </span>
                  ))}
            </span>
          </div>
        ))}
      </code>
    </pre>
  );
}
