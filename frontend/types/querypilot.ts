export type LLMProvider = "gemini" | "openai" | "anthropic" | "local";

export interface ColumnSchema {
  name: string;
  data_type: string;
  nullable: boolean;
  is_primary_key: boolean;
  is_foreign_key: boolean;
  references: string | null;
}

export interface RelationshipSchema {
  from_table: string;
  from_column: string;
  to_table: string;
  to_column: string;
}

export interface TableSchema {
  name: string;
  description: string;
  row_count: number | null;
  columns: ColumnSchema[];
}

export interface SchemaResponse {
  database_engine: string;
  sql_dialect: string;
  tables: TableSchema[];
  relationships: RelationshipSchema[];
  business_definitions: Record<string, string>;
}

export interface ExampleQuestion {
  id: string;
  title: string;
  question: string;
  category: string;
  sql_features: string[];
}

export interface ExamplesResponse {
  examples: ExampleQuestion[];
}

export interface ValidationResult {
  is_valid: boolean;
  normalized_sql: string | null;
  errors: string[];
  warnings: string[];
  statement_type: string | null;
  tables_referenced: string[];
  dialect: string;
}

export interface UsageStatus {
  daily_limit: number;
  daily_used: number;
  daily_remaining: number;
  user_ai_limit: number;
  user_ai_window_seconds: number;
  user_sql_limit: number;
  user_sql_window_seconds: number;
  rate_limiter_backend: string;
  ai_available: boolean;
}

export interface GenerateResponse {
  sql_query: string;
  explanation: string;
  tables_used: string[];
  assumptions: string[];
  needs_clarification: boolean;
  clarification_question: string | null;
  validation: ValidationResult;
  dialect: string;
  provider?: LLMProvider;
  model?: string;
  repaired: boolean;
  usage: UsageStatus | null;
}

export type CellValue = string | number | boolean | null;

export interface ExecuteResponse {
  columns: string[];
  rows: CellValue[][];
  row_count: number;
  truncated: boolean;
  execution_time_ms: number;
  dialect: string;
  database_engine: string;
  executed_sql: string;
}

export interface ExplainResponse {
  explanation: string;
  tables_used: string[];
  assumptions: string[];
  dialect: string;
  provider?: LLMProvider;
  model?: string;
  usage: UsageStatus | null;
}

export interface ReadyResponse {
  status: string;
  database_ready: boolean;
  database_engine: string;
  ai_configured: boolean;
  rate_limiter_configured: boolean;
  details: Record<string, string>;
}

export interface CustomColumnDef {
  name: string;
  data_type: "INTEGER" | "REAL" | "TEXT";
}

export interface CustomCSVDataset {
  table_name: string;
  columns: CustomColumnDef[];
  rows: CellValue[][];
}

export interface ConversationTurn {
  question: string;
  sql_query: string;
}

export interface SummarizeResponse {
  summary: string;
  highlights: string[];
  provider: LLMProvider;
  model: string;
}

export interface QueryHistoryItem {
  id: string;
  question: string;
  sql_query: string;
  explanation: string;
  timestamp: string;
  row_count: number | null;
  execution_time_ms: number | null;
  mode: "ai" | "manual";
}
