"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertCircle,
  BookOpen,
  Check,
  CheckCircle2,
  Copy,
  Database,
  Eraser,
  FileSpreadsheet,
  History,
  Info,
  Lightbulb,
  MessageSquarePlus,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  Play,
  RotateCcw,
  ShieldCheck,
  Sparkles,
  Sun,
  Terminal,
  Trash2,
  X,
} from "lucide-react";
import type {
  ConversationTurn,
  CustomCSVDataset,
  ExampleQuestion,
  ExecuteResponse,
  GenerateResponse,
  SchemaResponse,
  SummarizeResponse,
  ValidationResult,
} from "@/types/querypilot";
import { QueryPilotLogo } from "@/components/logo";
import { useTheme } from "@/components/theme-provider";
import { SchemaExplorer } from "@/components/schema-explorer";
import { SqlCodeHighlight } from "@/components/sql-highlighter";
import { ResultsTable } from "@/components/results-table";
import { ResultsChart } from "@/components/results-chart";
import {
  type ModelConfig,
  ModelSelector,
  PROVIDER_DEFAULTS,
} from "@/components/model-selector";
import { useLocalHistory } from "@/hooks/use-local-history";
import { Badge, Button, Card } from "@/components/ui/primitives";

const MANUAL_PLAYGROUND_PRESETS = [
  {
    label: "Top 5 products by revenue",
    sql: `SELECT p.product_name,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS total_revenue
FROM products p
INNER JOIN order_items oi ON oi.product_id = p.product_id
INNER JOIN orders o ON o.order_id = oi.order_id
WHERE o.status = 'completed'
GROUP BY p.product_id, p.product_name
ORDER BY total_revenue DESC
LIMIT 5;`,
  },
  {
    label: "Sales by category",
    sql: `SELECT c.category_name,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue
FROM categories c
INNER JOIN products p ON p.category_id = c.category_id
INNER JOIN order_items oi ON oi.product_id = p.product_id
INNER JOIN orders o ON o.order_id = oi.order_id
WHERE o.status = 'completed'
GROUP BY c.category_id, c.category_name
ORDER BY revenue DESC;`,
  },
  {
    label: "Customers with > 3 orders",
    sql: `SELECT c.customer_name,
       c.city,
       COUNT(o.order_id) AS order_count
FROM customers c
INNER JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.customer_name, c.city
HAVING COUNT(o.order_id) > 3
ORDER BY order_count DESC, c.customer_name ASC;`,
  },
  {
    label: "Products never ordered",
    sql: `SELECT p.product_id,
       p.product_name,
       p.price,
       p.stock_quantity
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
WHERE oi.order_item_id IS NULL
ORDER BY p.product_id;`,
  },
  {
    label: "Low stock products (< 15)",
    sql: `SELECT p.product_name,
       c.category_name,
       p.stock_quantity,
       p.price
FROM products p
INNER JOIN categories c ON c.category_id = p.category_id
WHERE p.stock_quantity < 15
ORDER BY p.stock_quantity ASC, p.product_name ASC;`,
  },
];

const MAX_QUESTION_CHARS = 1000;

export default function DashboardPage() {
  const { theme, toggleTheme } = useTheme();
  const { history, addHistoryItem, clearHistory } = useLocalHistory();

  // Simplified 2-column layout state
  const [sidebarTab, setSidebarTab] = useState<"examples" | "schema" | "history">("examples");
  const [mobileView, setMobileView] = useState<"workspace" | "explore">("workspace");
  const [showSidebar, setShowSidebar] = useState(true);
  const [editorMode, setEditorMode] = useState<"highlight" | "edit">("edit");
  const [outputTab, setOutputTab] = useState<"table" | "chart" | "insights">("table");

  // Model / API Key state (API key kept in memory only, never persisted)
  const [modelConfig, setModelConfig] = useState<ModelConfig>({
    provider: "gemini",
    model: PROVIDER_DEFAULTS.gemini.defaultModel,
    apiKey: "",
    localBaseUrl: "http://127.0.0.1:11434/v1",
  });

  // Backend metadata
  const [schema, setSchema] = useState<SchemaResponse | null>(null);
  const [schemaLoading, setSchemaLoading] = useState(true);
  const [schemaError, setSchemaError] = useState<string | null>(null);
  const [examples, setExamples] = useState<ExampleQuestion[]>([]);

  // Copilot workspace state
  const [csvDataset, setCsvDataset] = useState<CustomCSVDataset | null>(null);
  const [conversationHistory, setConversationHistory] = useState<ConversationTurn[]>([]);
  const [question, setQuestion] = useState("");
  const [sqlQuery, setSqlQuery] = useState(MANUAL_PLAYGROUND_PRESETS[0].sql);
  const [explanation, setExplanation] = useState("");
  const [tablesUsed, setTablesUsed] = useState<string[]>([]);
  const [assumptions, setAssumptions] = useState<string[]>([]);
  const [activeModelLabel, setActiveModelLabel] = useState<string>("");
  const [clarificationQuestion, setClarificationQuestion] = useState<string | null>(null);
  const [validation, setValidation] = useState<ValidationResult | null>(null);
  const [executeResult, setExecuteResult] = useState<ExecuteResponse | null>(null);
  const [resultSummary, setResultSummary] = useState<SummarizeResponse | null>(null);

  // Action states & feedback
  const [generating, setGenerating] = useState(false);
  const [validating, setValidating] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [explaining, setExplaining] = useState(false);
  const [summarizing, setSummarizing] = useState(false);
  const [copied, setCopied] = useState(false);
  const [bannerError, setBannerError] = useState<string | null>(null);
  const [bannerInfo, setBannerInfo] = useState<string | null>(null);

  const loadMetadata = useCallback(async () => {
    setSchemaLoading(true);
    setSchemaError(null);
    try {
      const [schemaRes, examplesRes] = await Promise.all([
        fetch("/api/schema"),
        fetch("/api/examples"),
      ]);

      if (schemaRes.ok) {
        setSchema((await schemaRes.json()) as SchemaResponse);
      } else {
        const err = await schemaRes.json().catch(() => ({}));
        setSchemaError(err.detail || "Unable to load database schema.");
      }

      if (examplesRes.ok) {
        const exData = await examplesRes.json();
        setExamples(exData.examples || []);
      }
    } catch {
      setSchemaError("Unable to reach QueryPilot AI backend.");
    } finally {
      setSchemaLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadMetadata();
  }, [loadMetadata]);

  const buildModelPayload = () => ({
    provider: modelConfig.provider,
    model: modelConfig.model.trim() || undefined,
    api_key: modelConfig.apiKey.trim() || undefined,
    local_base_url:
      modelConfig.provider === "local"
        ? modelConfig.localBaseUrl.trim() || undefined
        : undefined,
  });

  const handleGenerate = async (
    overrideQuestion?: string,
    options?: { resetHistory?: boolean }
  ) => {
    const promptText = (overrideQuestion ?? question).trim();
    if (!promptText) {
      setBannerError("Please enter a question in English first.");
      return;
    }
    if (promptText.length > MAX_QUESTION_CHARS) {
      setBannerError(
        `Question exceeds ${MAX_QUESTION_CHARS} characters (${promptText.length}).`
      );
      return;
    }

    const activeHistory = options?.resetHistory ? [] : conversationHistory;
    if (options?.resetHistory) {
      setConversationHistory([]);
    }

    setGenerating(true);
    setBannerError(null);
    setBannerInfo(null);
    setClarificationQuestion(null);
    setExecuteResult(null);
    setResultSummary(null);

    try {
      const response = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: promptText,
          ...buildModelPayload(),
          conversation_history: activeHistory.slice(-5),
          csv_dataset: csvDataset ?? undefined,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setBannerError(data.detail || "AI SQL generation failed.");
        return;
      }

      const gen = data as GenerateResponse;

      setExplanation(gen.explanation);
      setTablesUsed(gen.tables_used || []);
      setAssumptions(gen.assumptions || []);
      setValidation(gen.validation);
      setActiveModelLabel(
        gen.provider && gen.model ? `${gen.provider} (${gen.model})` : ""
      );

      if (gen.needs_clarification) {
        setClarificationQuestion(
          gen.clarification_question ||
            "Please provide more details so I can write an accurate SQL query."
        );
        setSqlQuery("");
        return;
      }

      setSqlQuery(gen.sql_query);
      setEditorMode("highlight");
      setConversationHistory((prev) => {
        const base = options?.resetHistory ? [] : prev;
        return [...base, { question: promptText, sql_query: gen.sql_query }].slice(-5);
      });
      if (gen.repaired) {
        setBannerInfo("Generated SQL was automatically repaired to pass read-only AST validation.");
      }

      addHistoryItem({
        question: promptText,
        sql_query: gen.sql_query,
        explanation: gen.explanation,
        row_count: null,
        execution_time_ms: null,
        mode: "ai",
      });
    } catch {
      setBannerError("Network error while communicating with the backend.");
    } finally {
      setGenerating(false);
    }
  };

  const handleValidate = async () => {
    const trimmed = sqlQuery.trim();
    if (!trimmed) {
      setBannerError("Enter a SQL query to validate.");
      return;
    }
    setValidating(true);
    setBannerError(null);
    setBannerInfo(null);
    try {
      const response = await fetch("/api/validate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sql_query: trimmed,
          csv_dataset: csvDataset ?? undefined,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setBannerError(data.detail || "SQL validation request failed.");
        return;
      }
      const val = data as ValidationResult;
      setValidation(val);
      if (val.is_valid) {
        setBannerInfo("SQL passed AST security validation and is safe to execute.");
      } else {
        setBannerError(val.errors[0] || "SQL validation failed.");
        setOutputTab("insights");
      }
    } catch {
      setBannerError("Network error while validating SQL.");
    } finally {
      setValidating(false);
    }
  };

  const handleExecute = async () => {
    const trimmed = sqlQuery.trim();
    if (!trimmed) {
      setBannerError("Enter or generate a SQL query before executing.");
      return;
    }
    setExecuting(true);
    setBannerError(null);
    setBannerInfo(null);
    setResultSummary(null);

    try {
      const response = await fetch("/api/execute", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sql_query: trimmed,
          csv_dataset: csvDataset ?? undefined,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setBannerError(data.detail || "Query execution failed.");
        return;
      }
      const execData = data as ExecuteResponse;
      setExecuteResult(execData);
      setOutputTab("table");
      setValidation({
        is_valid: true,
        normalized_sql: execData.executed_sql,
        errors: [],
        warnings: execData.truncated
          ? [`Results capped at ${execData.row_count} rows.`]
          : [],
        statement_type: "SELECT",
        tables_referenced: tablesUsed,
        dialect: execData.dialect,
      });

      addHistoryItem({
        question: question.trim() || "Manual SQL Playground",
        sql_query: execData.executed_sql,
        explanation: explanation || "Executed via validated read-only SQL.",
        row_count: execData.row_count,
        execution_time_ms: execData.execution_time_ms,
        mode: question.trim() ? "ai" : "manual",
      });
    } catch {
      setBannerError("Network error while executing SQL query.");
    } finally {
      setExecuting(false);
    }
  };

  const handleExplain = async () => {
    const trimmed = sqlQuery.trim();
    if (!trimmed) {
      setBannerError("Enter a SQL query to explain.");
      return;
    }
    setExplaining(true);
    setBannerError(null);
    setBannerInfo(null);
    try {
      const response = await fetch("/api/explain", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          sql_query: trimmed,
          ...buildModelPayload(),
          csv_dataset: csvDataset ?? undefined,
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setBannerError(data.detail || "Unable to explain SQL query.");
        return;
      }
      setExplanation(data.explanation || "");
      setTablesUsed(data.tables_used || []);
      setAssumptions(data.assumptions || []);
      setActiveModelLabel(
        data.provider && data.model ? `${data.provider} (${data.model})` : ""
      );
      setOutputTab("insights");
    } catch {
      setBannerError("Network error while requesting SQL explanation.");
    } finally {
      setExplaining(false);
    }
  };

  const handleCopySql = async () => {
    if (!sqlQuery.trim()) return;
    try {
      await navigator.clipboard.writeText(sqlQuery);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setBannerError("Unable to copy SQL to clipboard.");
    }
  };

  const handleSummarizeResults = async () => {
    if (!executeResult || executeResult.rows.length === 0) return;
    setSummarizing(true);
    setBannerError(null);
    try {
      const response = await fetch("/api/summarize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: question.trim() || undefined,
          sql_query: executeResult.executed_sql,
          columns: executeResult.columns,
          rows: executeResult.rows.slice(0, 50),
          row_count: executeResult.row_count,
          ...buildModelPayload(),
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        setBannerError(data.detail || "Unable to summarize query results.");
        return;
      }
      setResultSummary(data as SummarizeResponse);
    } catch {
      setBannerError("Network error while summarizing query results.");
    } finally {
      setSummarizing(false);
    }
  };

  const handleUploadCsv = (dataset: CustomCSVDataset) => {
    setCsvDataset(dataset);
    setConversationHistory([]);
    setExecuteResult(null);
    setResultSummary(null);
    setValidation(null);
    setQuestion("");
    setExplanation(
      `Loaded CSV '${dataset.table_name}' (${dataset.rows.length} rows) in browser memory.`
    );
    setSqlQuery(`SELECT *\nFROM ${dataset.table_name}\nLIMIT 25;`);
    setEditorMode("highlight");
    setSidebarTab("schema");
    setBannerError(null);
    setBannerInfo(
      `CSV '${dataset.table_name}' loaded (${dataset.rows.length} rows). Ask English questions about your spreadsheet or click Execute SQL!`
    );
  };

  const handleClearCsv = () => {
    setCsvDataset(null);
    setConversationHistory([]);
    setExecuteResult(null);
    setResultSummary(null);
    setValidation(null);
    setQuestion("");
    setSqlQuery(MANUAL_PLAYGROUND_PRESETS[0].sql);
    setExplanation("");
    setBannerError(null);
    setBannerInfo("Switched back to the e-commerce demonstration database.");
  };

  const handleClearWorkspace = () => {
    setQuestion("");
    setSqlQuery("");
    setExplanation("");
    setTablesUsed([]);
    setAssumptions([]);
    setActiveModelLabel("");
    setConversationHistory([]);
    setClarificationQuestion(null);
    setValidation(null);
    setExecuteResult(null);
    setResultSummary(null);
    setBannerError(null);
    setBannerInfo(null);
    setEditorMode("edit");
  };

  const handlePeekTable = (tableName: string) => {
    const peekSql = `SELECT *\nFROM ${tableName}\nLIMIT 25;`;
    setSqlQuery(peekSql);
    setQuestion("");
    setExplanation(`Previewing up to 25 rows from ${tableName} via Manual SQL Playground.`);
    setValidation(null);
    setBannerError(null);
    setBannerInfo(`Loaded preview query for '${tableName}'. Click Execute SQL to run without using AI quota.`);
    setEditorMode("highlight");
    setMobileView("workspace");
  };

  return (
    <div className="min-h-screen flex flex-col bg-[var(--bg)] text-[var(--text)]">
      {/* Clean Top Bar */}
      <header className="sticky top-0 z-30 border-b border-[var(--border)] bg-[var(--surface)]/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-2 px-4 py-2.5">
          <div className="flex items-center gap-3">
            <Link href="/" className="focus:outline-none">
              <QueryPilotLogo />
            </Link>
            <div className="hidden sm:flex items-center gap-1.5">
              {csvDataset ? (
                <Badge variant="green">
                  <FileSpreadsheet className="h-3 w-3" />
                  CSV: {csvDataset.table_name} ({csvDataset.rows.length} rows)
                  <button
                    type="button"
                    onClick={handleClearCsv}
                    title="Switch back to Demo DB"
                    className="ml-1 hover:text-white cursor-pointer"
                  >
                    <RotateCcw className="h-3 w-3" />
                  </button>
                </Badge>
              ) : schema ? (
                <Badge variant="blue">
                  <Database className="h-3 w-3" />
                  {schema.database_engine.toUpperCase()}
                </Badge>
              ) : null}
            </div>
          </div>

          <div className="flex items-center gap-1.5">
            <Button
              type="button"
              variant="ghost"
              size="sm"
              className="hidden lg:inline-flex"
              onClick={() => setShowSidebar((v) => !v)}
              title="Toggle Sidebar"
            >
              {showSidebar ? (
                <PanelLeftClose className="h-4 w-4" />
              ) : (
                <PanelLeftOpen className="h-4 w-4" />
              )}
              <span className="text-xs">{showSidebar ? "Hide Sidebar" : "Show Sidebar"}</span>
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleClearWorkspace}
            >
              <Eraser className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Clear</span>
            </Button>
            <Button
              type="button"
              variant="ghost"
              size="sm"
              onClick={toggleTheme}
              aria-label="Toggle color theme"
            >
              {theme === "dark" ? (
                <Sun className="h-4 w-4" />
              ) : (
                <Moon className="h-4 w-4" />
              )}
            </Button>
          </div>
        </div>

        {/* Simple Mobile Switcher */}
        <div className="flex lg:hidden border-t border-[var(--border)] bg-[var(--surface-muted)]/60">
          <button
            type="button"
            onClick={() => setMobileView("workspace")}
            className={`flex-1 py-2 text-xs font-medium border-b-2 cursor-pointer ${
              mobileView === "workspace"
                ? "border-blue-500 text-blue-400 bg-[var(--surface)]"
                : "border-transparent text-[var(--text-muted)]"
            }`}
          >
            SQL Copilot
          </button>
          <button
            type="button"
            onClick={() => setMobileView("explore")}
            className={`flex-1 py-2 text-xs font-medium border-b-2 cursor-pointer ${
              mobileView === "explore"
                ? "border-blue-500 text-blue-400 bg-[var(--surface)]"
                : "border-transparent text-[var(--text-muted)]"
            }`}
          >
            Examples &amp; Schema
          </button>
        </div>
      </header>

      {/* Main 2-Column Layout */}
      <div className="mx-auto grid w-full max-w-[1440px] flex-1 grid-cols-1 gap-4 p-4 lg:grid-cols-12">
        {/* LEFT SIDEBAR: Examples, Schema, History */}
        {showSidebar ? (
          <aside
            className={`min-w-0 ${
              mobileView === "explore" ? "block" : "hidden"
            } lg:block lg:col-span-4 xl:col-span-3`}
          >
            <Card className="flex flex-col p-3 lg:sticky lg:top-20 lg:max-h-[calc(100vh-100px)]">
              <div className="mb-3 grid grid-cols-3 gap-1 rounded-lg border border-[var(--border)] bg-[var(--surface-muted)] p-1">
                <button
                  type="button"
                  onClick={() => setSidebarTab("examples")}
                  className={`flex items-center justify-center gap-1 rounded-md py-1.5 text-xs font-medium cursor-pointer ${
                    sidebarTab === "examples"
                      ? "bg-[var(--surface)] text-[var(--text)] shadow-sm"
                      : "text-[var(--text-muted)]"
                  }`}
                >
                  <Lightbulb className="h-3.5 w-3.5" />
                  Examples
                </button>
                <button
                  type="button"
                  onClick={() => setSidebarTab("schema")}
                  className={`flex items-center justify-center gap-1 rounded-md py-1.5 text-xs font-medium cursor-pointer ${
                    sidebarTab === "schema"
                      ? "bg-[var(--surface)] text-[var(--text)] shadow-sm"
                      : "text-[var(--text-muted)]"
                  }`}
                >
                  <Database className="h-3.5 w-3.5" />
                  Schema
                </button>
                <button
                  type="button"
                  onClick={() => setSidebarTab("history")}
                  className={`flex items-center justify-center gap-1 rounded-md py-1.5 text-xs font-medium cursor-pointer ${
                    sidebarTab === "history"
                      ? "bg-[var(--surface)] text-[var(--text)] shadow-sm"
                      : "text-[var(--text-muted)]"
                  }`}
                >
                  <History className="h-3.5 w-3.5" />
                  History
                </button>
              </div>

              <div className="flex-1 overflow-y-auto pr-1">
                {sidebarTab === "schema" ? (
                  <SchemaExplorer
                    schema={schema}
                    loading={schemaLoading}
                    error={schemaError}
                    csvDataset={csvDataset}
                    onUploadCsv={handleUploadCsv}
                    onClearCsv={handleClearCsv}
                    onSelectTableQuery={handlePeekTable}
                  />
                ) : sidebarTab === "examples" ? (
                  <div className="space-y-2">
                    {csvDataset ? (
                      <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-2.5 text-[11px] text-emerald-300">
                        CSV mode is active (<span className="font-mono">{csvDataset.table_name}</span>). Demo examples below apply to the e-commerce database.
                      </div>
                    ) : null}
                    {examples.length === 0 && schemaLoading ? (
                      <div className="space-y-2">
                        {[1, 2, 3, 4].map((i) => (
                          <div
                            key={i}
                            className="h-12 animate-pulse rounded-lg bg-[var(--surface-muted)]"
                          />
                        ))}
                      </div>
                    ) : (
                      examples.map((ex) => (
                        <button
                          key={ex.id}
                          type="button"
                          onClick={() => {
                            if (csvDataset) setCsvDataset(null);
                            setQuestion(ex.question);
                            setMobileView("workspace");
                            void handleGenerate(ex.question, { resetHistory: true });
                          }}
                          className="w-full rounded-lg border border-[var(--border)] bg-[var(--surface)] p-2.5 text-left hover:border-blue-500/40 hover:bg-[var(--surface-muted)]/60 transition-colors cursor-pointer"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-xs font-semibold">
                              {ex.title}
                            </span>
                            <Badge variant="neutral">{ex.category}</Badge>
                          </div>
                          <p className="mt-1 text-xs text-[var(--text-muted)]">
                            {ex.question}
                          </p>
                        </button>
                      ))
                    )}
                  </div>
                ) : (
                  <div className="space-y-2">
                    <div className="flex items-center justify-between px-1">
                      <span className="text-[11px] text-[var(--text-muted)]">
                        Saved locally in browser
                      </span>
                      {history.length > 0 ? (
                        <button
                          type="button"
                          onClick={clearHistory}
                          className="inline-flex items-center gap-1 text-[11px] text-red-400 hover:underline cursor-pointer"
                        >
                          <Trash2 className="h-3 w-3" />
                          Clear
                        </button>
                      ) : null}
                    </div>
                    {history.length === 0 ? (
                      <div className="rounded-lg border border-dashed border-[var(--border)] p-6 text-center text-xs text-[var(--text-muted)]">
                        No local query history yet.
                      </div>
                    ) : (
                      history.map((item) => (
                        <button
                          key={item.id}
                          type="button"
                          onClick={() => {
                            setQuestion(item.mode === "ai" ? item.question : "");
                            setSqlQuery(item.sql_query);
                            setExplanation(item.explanation);
                            setEditorMode("highlight");
                            setMobileView("workspace");
                          }}
                          className="w-full rounded-lg border border-[var(--border)] bg-[var(--surface)] p-2.5 text-left hover:border-blue-500/40 transition-colors cursor-pointer space-y-1"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <Badge variant={item.mode === "ai" ? "purple" : "blue"}>
                              {item.mode === "ai" ? "AI" : "Manual"}
                            </Badge>
                            {item.row_count !== null ? (
                              <span className="font-mono text-[10px] text-[var(--text-muted)]">
                                {item.row_count} rows · {item.execution_time_ms}ms
                              </span>
                            ) : null}
                          </div>
                          <p className="line-clamp-2 text-xs font-medium">
                            {item.question}
                          </p>
                        </button>
                      ))
                    )}
                  </div>
                )}
              </div>
            </Card>
          </aside>
        ) : null}

        {/* MAIN WORKSPACE */}
        <main
          className={`min-w-0 ${
            mobileView === "workspace" ? "block" : "hidden"
          } lg:block ${
            showSidebar ? "lg:col-span-8 xl:col-span-9" : "lg:col-span-12"
          } space-y-4`}
        >
          {/* Alerts */}
          {bannerError ? (
            <div
              role="alert"
              className="flex items-start gap-2.5 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-xs text-red-300"
            >
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5 text-red-400" />
              <div className="flex-1">{bannerError}</div>
            </div>
          ) : null}

          {bannerInfo ? (
            <div className="flex items-start gap-2.5 rounded-xl border border-blue-500/30 bg-blue-500/10 px-4 py-3 text-xs text-blue-300">
              <Info className="h-4 w-4 shrink-0 mt-0.5 text-blue-400" />
              <div className="flex-1">{bannerInfo}</div>
            </div>
          ) : null}

          {/* 1. Ask in English + Model Selector */}
          <Card className="p-4 space-y-3">
            <ModelSelector config={modelConfig} onChange={setModelConfig} />

            <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
              <div className="flex flex-wrap items-center gap-2">
                <label
                  htmlFor="nl-question-input"
                  className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)]"
                >
                  {conversationHistory.length > 0
                    ? "Ask a Follow-Up"
                    : "Ask in English"}
                </label>
                {conversationHistory.length > 0 ? (
                  <Badge variant="purple">
                    <MessageSquarePlus className="h-3 w-3" />
                    {conversationHistory.length} turn context
                    <button
                      type="button"
                      onClick={() => setConversationHistory([])}
                      title="Start fresh topic"
                      className="ml-1 hover:text-white cursor-pointer"
                    >
                      <X className="h-3 w-3" />
                    </button>
                  </Badge>
                ) : null}
                <button
                  type="button"
                  onClick={() => {
                    setShowSidebar(true);
                    setSidebarTab("schema");
                    setMobileView("explore");
                  }}
                  className="inline-flex items-center gap-1 rounded-md border border-[var(--border)] bg-[var(--surface)] px-2 py-0.5 text-[11px] text-[var(--text-muted)] hover:text-[var(--text)] cursor-pointer"
                >
                  <FileSpreadsheet className="h-3 w-3 text-emerald-400" />
                  {csvDataset ? `CSV: ${csvDataset.table_name}` : "Upload CSV"}
                </button>
              </div>
              <span
                className={`font-mono text-[11px] ${
                  question.length > MAX_QUESTION_CHARS
                    ? "text-red-400"
                    : "text-[var(--text-muted)]"
                }`}
              >
                {question.length} / {MAX_QUESTION_CHARS}
              </span>
            </div>

            <textarea
              id="nl-question-input"
              rows={2}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
                  e.preventDefault();
                  void handleGenerate();
                }
              }}
              placeholder={
                conversationHistory.length > 0
                  ? "e.g., Filter that to Electronics only, or sort by units sold..."
                  : csvDataset
                  ? `Ask anything about your CSV table '${csvDataset.table_name}'...`
                  : "e.g., Show the top five products by revenue from completed orders..."
              }
              className="w-full resize-y rounded-xl border border-[var(--border)] bg-[var(--bg)] px-3.5 py-2.5 text-sm text-[var(--text)] placeholder:text-[var(--text-muted)]/60 focus:border-blue-500 focus:outline-none"
            />

            {conversationHistory.length > 0 ? (
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="text-[11px] text-[var(--text-muted)]">
                  Quick refine:
                </span>
                {(csvDataset
                  ? ["Limit to top 10", "Sort descending", "Count rows by group"]
                  : [
                      "Filter that to Electronics only",
                      "Group by month instead",
                      "Limit to top 10",
                    ]
                ).map((chip) => (
                  <button
                    key={chip}
                    type="button"
                    onClick={() => {
                      setQuestion(chip);
                      void handleGenerate(chip);
                    }}
                    className="rounded-md border border-[var(--border)] bg-[var(--surface-muted)] px-2 py-0.5 text-[11px] text-[var(--text-muted)] hover:text-[var(--text)] cursor-pointer"
                  >
                    {chip}
                  </button>
                ))}
              </div>
            ) : null}

            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="text-[11px] text-[var(--text-muted)]">
                Questions are sent only to your chosen provider. Press Ctrl/Cmd+Enter to generate.
              </p>
              <Button
                type="button"
                onClick={() => void handleGenerate()}
                disabled={generating || !question.trim()}
              >
                <Sparkles className="h-3.5 w-3.5" />
                {generating ? "Generating SQL..." : "Generate SQL"}
              </Button>
            </div>

            {clarificationQuestion ? (
              <div className="rounded-xl border border-purple-500/30 bg-purple-500/10 p-3 text-xs text-purple-200">
                <p className="font-semibold">Clarification needed</p>
                <p className="mt-1">{clarificationQuestion}</p>
              </div>
            ) : null}
          </Card>

          {/* 2. SQL Query Editor */}
          <Card className="overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border)] bg-[var(--surface-muted)]/60 px-4 py-2.5">
              <div className="flex flex-wrap items-center gap-2">
                <Terminal className="h-4 w-4 text-blue-400" />
                <span className="text-xs font-semibold">SQL Query</span>
                <Badge variant="blue">Manual SQL Playground</Badge>
                {validation ? (
                  validation.is_valid ? (
                    <Badge variant="green">
                      <CheckCircle2 className="h-3 w-3" />
                      Valid SELECT
                    </Badge>
                  ) : (
                    <Badge variant="red">Invalid SQL</Badge>
                  )
                ) : null}
              </div>

              <div className="flex flex-wrap items-center gap-1.5">
                <select
                  aria-label="Load manual SQL preset"
                  defaultValue=""
                  onChange={(e) => {
                    const preset = MANUAL_PLAYGROUND_PRESETS.find(
                      (p) => p.label === e.target.value
                    );
                    if (preset) {
                      setSqlQuery(preset.sql);
                      setValidation(null);
                      setBannerError(null);
                      setBannerInfo(
                        `Loaded "${preset.label}". Run without consuming AI quota.`
                      );
                      setEditorMode("highlight");
                    }
                  }}
                  className="h-8 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-2 text-xs text-[var(--text)] focus:outline-none"
                >
                  <option value="" disabled>
                    Sample SQL...
                  </option>
                  {MANUAL_PLAYGROUND_PRESETS.map((preset) => (
                    <option key={preset.label} value={preset.label}>
                      {preset.label}
                    </option>
                  ))}
                </select>

                <div className="flex rounded-lg border border-[var(--border)] bg-[var(--surface)] p-0.5">
                  <button
                    type="button"
                    onClick={() => setEditorMode("highlight")}
                    className={`rounded px-2 py-1 text-[11px] font-medium cursor-pointer ${
                      editorMode === "highlight"
                        ? "bg-blue-600 text-white"
                        : "text-[var(--text-muted)]"
                    }`}
                  >
                    Highlighted
                  </button>
                  <button
                    type="button"
                    onClick={() => setEditorMode("edit")}
                    className={`rounded px-2 py-1 text-[11px] font-medium cursor-pointer ${
                      editorMode === "edit"
                        ? "bg-blue-600 text-white"
                        : "text-[var(--text-muted)]"
                    }`}
                  >
                    Edit
                  </button>
                </div>
              </div>
            </div>

            {editorMode === "highlight" ? (
              <div
                onClick={() => setEditorMode("edit")}
                title="Click to edit SQL"
                className="min-h-[130px] bg-[var(--bg)]/40 cursor-text"
              >
                <SqlCodeHighlight sql={sqlQuery} />
              </div>
            ) : (
              <textarea
                aria-label="SQL Query Editor"
                rows={6}
                value={sqlQuery}
                onChange={(e) => setSqlQuery(e.target.value)}
                placeholder="Write a read-only SELECT or WITH CTE query..."
                className="w-full resize-y bg-[var(--bg)]/40 p-3.5 font-mono text-[13px] leading-relaxed text-[var(--text)] focus:outline-none"
              />
            )}

            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-[var(--border)] bg-[var(--surface-muted)]/40 px-4 py-2.5">
              <div className="flex flex-wrap items-center gap-2">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={handleCopySql}
                  disabled={!sqlQuery.trim()}
                >
                  {copied ? (
                    <Check className="h-3.5 w-3.5 text-emerald-400" />
                  ) : (
                    <Copy className="h-3.5 w-3.5" />
                  )}
                  {copied ? "Copied" : "Copy"}
                </Button>
                <Button
                  type="button"
                  variant="secondary"
                  size="sm"
                  onClick={() => void handleValidate()}
                  disabled={validating || !sqlQuery.trim()}
                >
                  <ShieldCheck className="h-3.5 w-3.5" />
                  {validating ? "Validating..." : "Validate"}
                </Button>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => void handleExplain()}
                  disabled={explaining || !sqlQuery.trim()}
                >
                  <BookOpen className="h-3.5 w-3.5" />
                  {explaining ? "Explaining..." : "Explain"}
                </Button>
              </div>

              <Button
                type="button"
                size="sm"
                onClick={() => void handleExecute()}
                disabled={executing || !sqlQuery.trim()}
              >
                <Play className="h-3.5 w-3.5" />
                {executing ? "Running..." : "Execute SQL"}
              </Button>
            </div>
          </Card>

          {/* 3. Unified Results, Chart & Explanation */}
          <Card className="p-4 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border)] pb-3">
              <div className="flex rounded-lg border border-[var(--border)] bg-[var(--surface-muted)] p-0.5">
                <button
                  type="button"
                  onClick={() => setOutputTab("table")}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium cursor-pointer ${
                    outputTab === "table"
                      ? "bg-[var(--surface)] text-[var(--text)] shadow-sm"
                      : "text-[var(--text-muted)]"
                  }`}
                >
                  Results Table
                </button>
                <button
                  type="button"
                  onClick={() => setOutputTab("chart")}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium cursor-pointer ${
                    outputTab === "chart"
                      ? "bg-[var(--surface)] text-[var(--text)] shadow-sm"
                      : "text-[var(--text-muted)]"
                  }`}
                >
                  Chart
                </button>
                <button
                  type="button"
                  onClick={() => setOutputTab("insights")}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium cursor-pointer ${
                    outputTab === "insights"
                      ? "bg-[var(--surface)] text-[var(--text)] shadow-sm"
                      : "text-[var(--text-muted)]"
                  }`}
                >
                  Explanation &amp; Details
                </button>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {executeResult && executeResult.rows.length > 0 ? (
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => void handleSummarizeResults()}
                    disabled={summarizing}
                  >
                    <Sparkles className="h-3.5 w-3.5 text-purple-400" />
                    {summarizing ? "Summarizing..." : "Summarize Results"}
                  </Button>
                ) : null}
                {activeModelLabel ? (
                  <span className="font-mono text-[11px] text-[var(--text-muted)]">
                    Generated by {activeModelLabel}
                  </span>
                ) : null}
              </div>
            </div>

            {resultSummary ? (
              <div className="rounded-xl border border-purple-500/30 bg-purple-500/10 p-3.5 text-xs space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-1.5 font-semibold text-purple-300">
                    <Sparkles className="h-3.5 w-3.5" />
                    AI Summary of Query Results
                    <span className="font-mono text-[10px] font-normal text-purple-300/80">
                      ({resultSummary.provider} · {resultSummary.model})
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => setResultSummary(null)}
                    aria-label="Close summary"
                    className="text-purple-300/80 hover:text-purple-200 cursor-pointer"
                  >
                    <X className="h-3.5 w-3.5" />
                  </button>
                </div>
                <p className="text-[var(--text)] leading-relaxed">
                  {resultSummary.summary}
                </p>
                {resultSummary.highlights.length > 0 ? (
                  <ul className="list-disc pl-4 space-y-1 text-[var(--text-muted)]">
                    {resultSummary.highlights.map((item, idx) => (
                      <li key={idx}>{item}</li>
                    ))}
                  </ul>
                ) : null}
              </div>
            ) : null}

            {outputTab === "table" ? (
              <ResultsTable result={executeResult} loading={executing} />
            ) : outputTab === "chart" ? (
              <ResultsChart result={executeResult} />
            ) : (
              <div className="space-y-4 text-xs">
                <div>
                  <h3 className="mb-1.5 font-semibold uppercase tracking-wider text-[var(--text-muted)]">
                    Plain-English Explanation
                  </h3>
                  {explanation ? (
                    <p className="leading-relaxed text-[var(--text)]">{explanation}</p>
                  ) : (
                    <p className="text-[var(--text-muted)]">
                      Generate SQL or click &ldquo;Explain&rdquo; to see a plain-English summary.
                    </p>
                  )}
                </div>

                {tablesUsed.length > 0 ? (
                  <div>
                    <h4 className="mb-1.5 font-semibold text-[var(--text-muted)]">
                      Tables Used
                    </h4>
                    <div className="flex flex-wrap gap-1.5">
                      {tablesUsed.map((tbl) => (
                        <Badge key={tbl} variant="blue">
                          {tbl}
                        </Badge>
                      ))}
                    </div>
                  </div>
                ) : null}

                {assumptions.length > 0 ? (
                  <div>
                    <h4 className="mb-1.5 font-semibold text-[var(--text-muted)]">
                      Assumptions
                    </h4>
                    <ul className="list-disc pl-4 space-y-1 text-[var(--text-muted)]">
                      {assumptions.map((item, idx) => (
                        <li key={idx}>{item}</li>
                      ))}
                    </ul>
                  </div>
                ) : null}

                {validation && validation.errors.length > 0 ? (
                  <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-red-300 space-y-1">
                    <p className="font-semibold">Validation Errors</p>
                    {validation.errors.map((err, idx) => (
                      <p key={idx}>• {err}</p>
                    ))}
                  </div>
                ) : null}

                <div className="grid gap-3 rounded-lg border border-[var(--border)] bg-[var(--surface-muted)]/40 p-3 sm:grid-cols-3">
                  <div>
                    <div className="text-[10px] uppercase text-[var(--text-muted)]">Database</div>
                    <div className="font-mono font-semibold uppercase">
                      {schema?.database_engine || "sqlite"} ({schema?.sql_dialect || "sqlite"})
                    </div>
                  </div>
                  <div>
                    <div className="text-[10px] uppercase text-[var(--text-muted)]">Execution Time</div>
                    <div className="font-mono font-semibold">
                      {executeResult ? `${executeResult.execution_time_ms.toFixed(2)} ms` : "—"}
                    </div>
                  </div>
                  <div>
                    <div className="text-[10px] uppercase text-[var(--text-muted)]">Rows Returned</div>
                    <div className="font-mono font-semibold">
                      {executeResult ? executeResult.row_count : "—"}
                    </div>
                  </div>
                </div>
              </div>
            )}
          </Card>
        </main>
      </div>
    </div>
  );
}
