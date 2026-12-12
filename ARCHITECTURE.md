# QueryPilot AI — System Architecture

> **Tagline:** Ask in English. Get answers in SQL.

QueryPilot AI is a serverless-first, defense-in-depth AI SQL Copilot designed to translate natural language questions into validated, read-only SQL queries and visualize real query results at ₹0/month recurring cost within free-tier limits.

---

## 1. System Architecture Diagram

```mermaid
flowchart LR
    U["Browser (React / Next.js Client)"] -->|"Same-origin JSON (No API Keys)"| BFF["Next.js App Router BFF (/api/*)"]
    BFF -->|"HTTPS + X-Internal-API-Key"| API["FastAPI Serverless Backend (app.py)"]
    API -->|"Schema Introspection"| DB[("SQLite Read-Only URI / Local MySQL")]
    API -->|"Atomic Lua EVAL / GET"| REDIS[("Upstash Redis Free Tier")]
    API -->|"HTTPX + Structured JSON Schema"| GEMINI["Google Gemini API (Free Tier)"]
    API -->|"AST Security Gate"| SQLGLOT["SQLGlot Parser & Validator"]
```

---

## 2. Database Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    CATEGORIES ||--o{ PRODUCTS : classifies
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in

    CUSTOMERS {
        int customer_id PK
        text customer_name
        text city
        text country
        text created_at
    }
    CATEGORIES {
        int category_id PK
        text category_name
    }
    PRODUCTS {
        int product_id PK
        text product_name
        int category_id FK
        real price
        int stock_quantity
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        text order_date
        text status
    }
    ORDER_ITEMS {
        int order_item_id PK
        int order_id FK
        int product_id FK
        int quantity
        real unit_price
    }
```

---

## 3. Request Sequence Diagram (AI Generation & Execution)

```mermaid
sequenceDiagram
    actor User
    participant NextUI as Next.js Client (/dashboard)
    participant NextBFF as Next.js BFF (/api/*)
    participant FastAPI as FastAPI Backend
    participant Redis as Upstash Redis
    participant Gemini as Google Gemini API
    participant SQLGlot as SQLGlot Validator
    participant SQLite as SQLite (mode=ro)

    User->>NextUI: Enter question & click "Generate SQL"
    NextUI->>NextBFF: POST /api/generate
    NextBFF->>FastAPI: POST /api/generate (X-Internal-API-Key)
    FastAPI->>Redis: Atomic Lua EVAL (per-user & daily AI quota)
    Redis-->>FastAPI: Allowed + remaining quota
    FastAPI->>Gemini: Schema-aware prompt + responseSchema
    Gemini-->>FastAPI: Structured JSON (sql_query, explanation, tables_used, assumptions)
    FastAPI->>SQLGlot: Parse & inspect AST
    alt AST Validation Fails
        FastAPI->>Redis: Consume 1 repair quota unit
        FastAPI->>Gemini: Bounded repair prompt (1 attempt max)
        Gemini-->>FastAPI: Repaired structured JSON
        FastAPI->>SQLGlot: Re-validate repaired SQL
    end
    FastAPI-->>NextBFF: GenerateResponse JSON
    NextBFF-->>NextUI: Display SQL, explanation, validation status

    User->>NextUI: Click "Execute SQL"
    NextUI->>NextBFF: POST /api/execute
    NextBFF->>FastAPI: POST /api/execute (X-Internal-API-Key)
    FastAPI->>Redis: Atomic SQL rate-limit check
    FastAPI->>SQLGlot: Revalidate SQL immediately before execution
    FastAPI->>SQLite: Open ?mode=ro, PRAGMA query_only, authorizer, progress_handler
    SQLite-->>FastAPI: Result rows (<= 200)
    FastAPI-->>NextBFF: ExecuteResponse JSON (columns, rows, execution_time_ms)
    NextBFF-->>NextUI: Render paginated table, CSV download, & Recharts chart
```

---

## 4. AI SQL Generation Workflow

1. **Untrusted Input Isolation:** User questions (max 1,000 chars) are wrapped inside `<untrusted_user_question>...</untrusted_user_question>` tags inside the user turn, while security rules and the schema manifest live in `systemInstruction`.
2. **Dynamic Schema Manifest:** `get_schema_manifest()` introspects `PRAGMA table_info` / `PRAGMA foreign_key_list` (SQLite) or `INFORMATION_SCHEMA` (MySQL) for the 5 approved tables only.
3. **Provider-Supported Structured Output:** `llm_service.py` calls Gemini `generateContent` with `responseMimeType: "application/json"` and an explicit OpenAPI-style `responseSchema`, then validates the JSON with Pydantic (`LLMGeneratedSQL`).
4. **Clarification Path:** Ambiguous or out-of-domain questions set `needs_clarification=true` with a `clarification_question` and empty `sql_query`.
5. **Single Bounded Repair:** If generated SQL fails AST validation, at most **one** repair attempt is performed and counted toward both user and global daily AI quotas.
6. **Zero Fake Fallback:** If Gemini is unconfigured, returns 429, times out, or produces invalid JSON, the backend returns a clear HTTP error while leaving the Manual SQL Playground operational.

---

## 5. SQL Validation Workflow (Defense in Depth)

`services/sql_validator.py` treats regex/keyword filtering as insufficient and performs full **SQLGlot AST inspection**:

1. **Length & Parse Check:** Rejects empty queries, queries exceeding `MAX_SQL_LENGTH` (4,000 chars), or syntax errors in the active dialect (`sqlite` or `mysql`).
2. **Single Statement Check:** Rejects multiple statements (`SELECT 1; DROP TABLE ...`).
3. **Statement Root Allowlist:** Accepts only `Select` (and `Union` of `Select`s). Rejects `Insert`, `Update`, `Delete`, `Drop`, `Alter`, `Create`, `Pragma`, `Attach`, `Detach`, `Grant`, `Revoke`, `Command`, etc.
4. **AST Walk Constraints:**
   - Rejects `WITH RECURSIVE` CTEs.
   - Rejects `FOR UPDATE` / locking clauses and `SELECT ... INTO`.
   - Enforces max joins (`<= 6`), max subqueries/CTEs (`<= 8`), max AST depth (`<= 16`), and max AST nodes (`<= 300`).
5. **Table & Column Allowlists:** Rejects schema-qualified names (`sqlite_master`, `information_schema.*`, `mysql.*`), unapproved tables, and unapproved columns.
6. **Function Allowlist:** Permits only dialect-approved scalar, date, aggregate, and ranking window functions while blocking dangerous functions (`load_extension`, `randomblob`, `sleep`, `load_file`, etc.).
7. **Execution-Time Revalidation:** `POST /api/execute` re-runs `validate_sql()` immediately before touching the database, covering manual edits too.

---

## 6. SQLite and MySQL Adapter Architecture

`backend/database.py` abstracts database access behind `DATABASE_ENGINE`:

| Capability | SQLite (`DATABASE_ENGINE=sqlite`, Production Default) | MySQL (`DATABASE_ENGINE=mysql`, Optional Local Dev) |
| :--- | :--- | :--- |
| Driver | Python built-in `sqlite3` | `PyMySQL` |
| Read-Only Enforcement | URI `?mode=ro` + `PRAGMA query_only = ON` + `enable_load_extension(False)` + `set_authorizer` | Dedicated `querypilot_ro` account (`GRANT SELECT`) + `SET SESSION TRANSACTION READ ONLY` |
| Query Deadline | `conn.set_progress_handler` checking `time.monotonic() > deadline` | `read_timeout` socket bound + safe error mapping |
| SQL Dialect | `sqlite` (`STRFTIME`) | `mysql` (`DATE_FORMAT`) |
| Hosting Cost | ₹0/month (bundled `data/querypilot.db`) | Local MySQL Workbench / Server |

---

## 7. Vercel Serverless Deployment Architecture

- **Two Independent Vercel Hobby Projects** connected to the same GitHub repository:
  1. **Backend (`querypilot-backend`)**: Root directory = `backend`, Framework preset = `FastAPI`, Python `3.12` via `backend/.python-version`, entrypoint `backend/app.py` exporting `app`, `backend/vercel.json` bundling `data/querypilot.db` via `functions.app.py.includeFiles`.
  2. **Frontend (`querypilot-ai`)**: Root directory = `frontend`, Framework preset = `Next.js`, Node.js runtime BFF routes (`/api/*`) calling `BACKEND_URL` with `X-Internal-API-Key` verified using `hmac.compare_digest`.
- **Stateless Execution:** No Uvicorn daemon in production, no background workers, no writable disk state, and all rate limiting/quotas stored atomically in Upstash Redis via REST Lua `EVAL`.
