# QueryPilot AI

**Ask in English. Get answers in SQL.**

QueryPilot AI is an end-to-end, read-only AI SQL Copilot built as a portfolio project for the Tech Mahindra Digital Catalyst AI Engineer role. It converts natural language analytics questions into executable SQL using the Google Gemini API, validates every query through SQLGlot Abstract Syntax Tree (AST) inspection, executes safe read-only queries against a realistic synthetic e-commerce database, and displays real results with plain-English explanations, CSV exports, and Recharts visualizations.

> **Deployment Architecture Note:** The public Vercel deployment uses a bundled read-only **SQLite** database (`backend/data/querypilot.db`) to keep recurring hosting costs at **₹0/month**. Local **MySQL** (with MySQL Workbench) is also supported via `DATABASE_ENGINE=mysql`.

---

## Features

- **Natural Language to SQL:** Schema-aware prompting grounded in live database metadata with support for **Google Gemini** (free-tier default), **Anthropic Claude**, **OpenAI ChatGPT** (via user-entered API key in browser memory), and **Local Models** (Ollama / LM Studio at `http://127.0.0.1:11434/v1`).
- **Clarification & Bounded Repair:** Requests clarification for ambiguous questions and performs at most one bounded AST-error repair attempt (counted toward quota).
- **SQLGlot AST Security Gate:** Parses every query into an AST to permit only single read-only `SELECT` statements and non-recursive `WITH` CTEs against approved tables, columns, and functions.
- **Defense-in-Depth Database Execution:**
  - **SQLite (Production Default):** Read-only URI mode (`?mode=ro`), `PRAGMA query_only = ON`, disabled extension loading, strict `set_authorizer` callback, and `set_progress_handler` execution deadline.
  - **MySQL (Optional Local Dev):** Dedicated `SELECT`-only `querypilot_ro` account and `SET SESSION TRANSACTION READ ONLY`.
- **Conversational Follow-Ups & Result Summary:** Multi-turn SQL refinement (`conversation_history`) plus a one-click **Summarize Results** button (`POST /api/summarize`) highlighting trends, top contributors, and outliers from real query output.
- **Bring Your Own CSV (Zero Server Storage):** Upload `.csv` files (`<= 512 KB`, `<= 2,000` rows) parsed in browser memory and queried ephemerally via in-memory read-only SQLite.
- **Interactive Schema & ER Diagram:** Explore tables, primary/foreign keys, and clickable entity-relationship diagrams right inside the workspace.
- **Manual SQL Playground:** Edit, copy, syntax-highlight, validate, and execute custom read-only SQL queries directly against the database.
- **Results, Charts & Safe CSV Export:** Paginated results table (`<= 200` rows), execution latency in milliseconds, `NULL`/decimal/date formatting, auto-detected Recharts (`Bar`, `Line`, `Pie`) visualizations, and spreadsheet-formula-injection-safe CSV downloads.
- **Local Privacy:** No user registration, no server-side question persistence, optional browser `localStorage` history, and Next.js BFF routes keeping `INTERNAL_API_KEY` and API keys off the browser.

---

## Screenshots

### Landing Page & Live Preview
![QueryPilot AI Landing Page](docs/screenshots/landing-desktop.png)
![Live SQL Preview & Visualization](docs/screenshots/landing-live-preview.png)

### Copilot Workspace, Charts, Results & AI Summary
![QueryPilot AI Dashboard Results](docs/screenshots/dashboard-results-table.png)
![AI Summary of Query Results](docs/screenshots/Ai%20Summary.png)
![Recharts Query Visualization](docs/screenshots/dashboard-chart.png)

### Interactive ER Diagram, Multi-Provider Models & Bring Your Own CSV
![Interactive ER Diagram](docs/screenshots/dashboard-er-diagram.png)
![Multi-Provider Model & API Key Selector](docs/screenshots/dashboard-model-settings.png)
![Bring Your Own CSV Workspace](docs/screenshots/dashboard-byo-csv.png)

### Responsive Mobile Workspace
![QueryPilot AI Mobile View](docs/screenshots/dashboard-mobile.png)

---

## Technology Stack

- **Frontend:** Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS v4, Lucide React, Recharts
- **Backend:** Python 3.12 (Vercel runtime), FastAPI, Pydantic v2, SQLGlot, HTTPX, built-in `sqlite3`, PyMySQL, `python-dotenv`
- **AI:** Google Gemini REST API (`gemini-2.5-flash` free-tier default), optional Anthropic Claude, OpenAI ChatGPT, or Local OpenAI-compatible LLMs (Ollama / LM Studio) over HTTPX
- **Deployment & Guardrails:** Vercel Hobby (two independent projects), GitHub Free, Upstash Redis Free Tier

---

## Architecture Diagram

```mermaid
flowchart LR
    Browser["Browser (/ and /dashboard)"] --> BFF["Next.js App Router BFF (/api/*)"]
    BFF -->|"X-Internal-API-Key"| FastAPI["FastAPI Backend (backend/app.py)"]
    FastAPI --> SQLGlot["SQLGlot AST Validator"]
    FastAPI --> Gemini["Google Gemini API"]
    FastAPI --> Redis["Upstash Redis (Lua Quotas)"]
    FastAPI --> DB[("SQLite (?mode=ro) / Local MySQL")]
```

See [ARCHITECTURE.md](./ARCHITECTURE.md) for ER diagrams, sequence diagrams, and security details.

---

## Local Installation (Windows PowerShell)

### 1. Backend Setup (SQLite Default — No MySQL Required)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/create_database.py
python -m uvicorn app:app --reload
```

### 2. Frontend Setup (New PowerShell Terminal)

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run dev
```

### 3. Configure Local Secrets

Generate a secure `INTERNAL_API_KEY`:
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Enter secrets into `backend/.env` and `frontend/.env.local` (**never** share or commit real keys):
- Set the **exact same** `INTERNAL_API_KEY` in both `backend/.env` and `frontend/.env.local`.
- Add your free-tier `GEMINI_API_KEY` from Google AI Studio to `backend/.env`.
- Leave `DATABASE_ENGINE=sqlite` for default local usage.

Open **http://localhost:3000** in your browser (landing page) or **http://localhost:3000/dashboard** (3-panel workspace). Swagger UI is available in development at **http://127.0.0.1:8000/docs**.

---

## Optional Local MySQL Workbench Setup

If you want to run QueryPilot AI against a local MySQL 8 server:

1. Open MySQL Workbench and execute [database/mysql_schema.sql](./database/mysql_schema.sql).
2. Execute [database/mysql_seed.sql](./database/mysql_seed.sql) (contains the exact same 100 customers, 10 categories, 100 products, 500 orders, and 1,500 order items).
3. Update the password in [database/mysql_readonly_setup.sql](./database/mysql_readonly_setup.sql) and execute it to create the `querypilot_ro` read-only user.
4. Update `backend/.env`:
   ```env
   DATABASE_ENGINE=mysql
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_DATABASE=querypilot
   MYSQL_USER=querypilot_ro
   MYSQL_PASSWORD=<your_readonly_password>
   ```
5. Restart `uvicorn app:app --reload`. The UI header and schema explorer will automatically switch to `MYSQL` dialect (`DATE_FORMAT`).

---

## Environment Variables

See [backend/.env.example](./backend/.env.example) and [frontend/.env.example](./frontend/.env.example).

| Variable | Project | Required in Prod | Description |
| :--- | :--- | :--- | :--- |
| `BACKEND_URL` | Frontend | Yes | Deployed `querypilot-backend` URL |
| `INTERNAL_API_KEY` | Both | Yes | Shared secret checked via `hmac.compare_digest` |
| `APP_ENV` | Backend | Yes | `development`, `test`, or `production` |
| `DATABASE_ENGINE` | Backend | Yes | `sqlite` (production) or `mysql` (local optional) |
| `SQLITE_DB_PATH` | Backend | Yes | Relative to `backend/`, default `data/querypilot.db` |
| `GEMINI_API_KEY` | Backend | Yes (for AI) | Free-tier Google AI Studio API key |
| `GEMINI_MODEL` | Backend | Yes (for AI) | e.g., `gemini-2.5-flash` |
| `UPSTASH_REDIS_REST_URL` | Backend | Yes | Upstash Redis REST endpoint |
| `UPSTASH_REDIS_REST_TOKEN` | Backend | Yes | Upstash Redis REST bearer token |
| `MYSQL_*` | Backend | No | Optional local MySQL connection settings |

---

## REST API Endpoints

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Public | Application name, version, status |
| `GET` | `/health` | Public | Lightweight liveness check |
| `GET` | `/ready` | Public | Safe DB & config readiness (no secrets) |
| `GET` | `/api/schema` | `X-Internal-API-Key` | Approved schema, FKs, row counts, active dialect |
| `GET` | `/api/examples` | `X-Internal-API-Key` | 15 curated NL example questions |
| `GET` | `/api/usage` | `X-Internal-API-Key` | Remaining daily AI quota & rate-limit settings |
| `POST` | `/api/generate` | `X-Internal-API-Key` | NL → Gemini JSON → SQLGlot validation (+1 bounded repair) |
| `POST` | `/api/validate` | `X-Internal-API-Key` | AST validation without execution |
| `POST` | `/api/execute` | `X-Internal-API-Key` | Revalidation + read-only execution (`<= 200` rows) |
| `POST` | `/api/explain` | `X-Internal-API-Key` | Plain-English explanation of validated SQL |

---

## Testing

### Backend Unit, Security, and 20-Question Benchmark Tests
```powershell
cd backend
pip install -r requirements-dev.txt
pytest -v
```
To run the optional live Gemini integration test (consumes 1 Gemini API call):
```powershell
$env:RUN_LIVE_GEMINI_TESTS="1"
$env:GEMINI_API_KEY="<your_key>"
pytest -v -k test_live_gemini_end_to_end
```

### Frontend Checks
```powershell
cd frontend
npm run typecheck
npm run lint
npm run build
node --test tests/csv-and-chart.test.mjs
```

---

## Deployment

Follow [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md) for exact dashboard settings to deploy `querypilot-backend` (Root Directory: `backend`) and `querypilot-ai` (Root Directory: `frontend`) on Vercel Hobby at **₹0/month**.

---

## Security Summary

- No `GEMINI_API_KEY`, `INTERNAL_API_KEY`, or DB credentials ever reach browser JavaScript.
- Every generated or user-edited SQL query passes SQLGlot AST allowlists before execution.
- SQLite runs in read-only URI mode (`?mode=ro`) with `PRAGMA query_only = ON`, `enable_load_extension(False)`, `set_authorizer`, and `set_progress_handler`.
- CSV exports neutralize leading `=`, `+`, `-`, `@`, `\t`, and `\r` formula-injection payloads.
- Server logs emit request IDs, paths, statuses, and timings—never API keys, DB passwords, or full user prompts.

---

## Known Limitations

- Single synthetic read-only e-commerce dataset (`100` customers, `10` categories, `100` products, `500` orders, `1,500` order items).
- Maximum `200` rows returned per query and `3.0s` execution deadline.
- Public AI features are gated by free-tier Gemini limits and daily global quota (`20/day` default); when exhausted, the Manual SQL Playground remains available.
- Vercel Hobby is strictly for personal/non-commercial portfolio hosting.
