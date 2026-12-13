# 🚀 QueryPilot AI — Intelligent Text-to-SQL Copilot

<div align="center">

**Ask in English. Generate SQL. Discover Insights.**

A full-stack Generative AI platform for secure natural language database analytics.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Try_QueryPilot_AI-22C55E?style=for-the-badge&logo=vercel&logoColor=white)](https://querypilotai.vercel.app/)

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15-000000?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel)](https://vercel.com/)

**[🌐 Live Demo](https://querypilotai.vercel.app/)** •
[Features](#-key-features) •
[Screenshots](#-application-gallery) •
[Architecture](#-system-architecture) •
[Security](#-security--reliability) •
[Quickstart](#-quickstart)

</div>

---

## 📌 Project Overview

**QueryPilot AI** is an intelligent Text-to-SQL copilot that enables users to interact with relational databases using plain English, without requiring SQL expertise.

It combines Large Language Models (LLMs), schema-aware prompt engineering, SQLGlot AST validation, and read-only database execution to transform natural language questions into executable SQL queries, interactive visualizations, and AI-generated business insights.

---

## 📊 Project at a Glance

| Database Records | Relational Tables | LLM Provider Options | Benchmark Questions |
| :---: | :---: | :---: | :---: |
| **2,210** | **5** | **4** | **20** |

| Database Engines | SQLite Query Deadline | Result Row Limit | CSV Row Limit |
| :---: | :---: | :---: | :---: |
| **2** | **3 Seconds** | **200** | **2,000** |

---

## ✨ Key Features

| Feature | Description |
| :--- | :--- |
| 🤖 **Natural Language to SQL** | Schema-aware SQL generation using Gemini, OpenAI, Claude, and compatible local LLMs. |
| 🛡️ **Secure SQL Execution** | AST-based validation, read-only database access, and bounded query repair. |
| 💬 **Conversational Analytics** | Context-aware follow-up questions and SQL refinement. |
| 📈 **Interactive Analytics** | Automatic chart selection, AI-generated summaries, and downloadable CSV reports. |
| 📂 **Bring Your Own CSV** | Analyze custom datasets using ephemeral SQLite databases. |
| 🗄️ **Database Explorer** | Interactive schema visualization, ER diagrams, and a manual SQL playground. |

---

## 📸 Application Gallery

| 01. Landing Page | 02. Live SQL Generation |
| :---: | :---: |
| [![Landing Page](docs/screenshots/landing-desktop.png)](docs/screenshots/landing-desktop.png) | [![Live SQL Preview](docs/screenshots/landing-live-preview.png)](docs/screenshots/landing-live-preview.png) |
| *Application overview* | *Natural language to SQL conversion* |

| 03. AI Copilot Workspace | 04. Interactive Visualization |
| :---: | :---: |
| [![Copilot Workspace](docs/screenshots/dashboard-results-table.png)](docs/screenshots/dashboard-results-table.png) | [![Data Visualization](docs/screenshots/dashboard-chart.png)](docs/screenshots/dashboard-chart.png) |
| *SQL generation and query results* | *Automated business analytics* |

| 05. AI Result Summary | 06. Database Schema Explorer |
| :---: | :---: |
| [![AI Summary](docs/screenshots/Ai%20Summary.png)](docs/screenshots/Ai%20Summary.png) | [![ER Diagram](docs/screenshots/dashboard-er-diagram.png)](docs/screenshots/dashboard-er-diagram.png) |
| *Plain-English business insights* | *Interactive relational database design* |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    USER["👤 User / Natural Language Question"]

    subgraph Frontend["Frontend — Next.js + React"]
        UI["AI Copilot Workspace"]
        BFF["Backend-for-Frontend"]
        OUTPUT["Tables / Charts / AI Summary"]
        UI --> BFF
    end

    subgraph Backend["Backend — FastAPI"]
        API["REST API Controller"]
        SCHEMA["Database Schema Metadata"]
        LLM["LLM Orchestration"]
        VALIDATOR["SQLGlot AST Validator"]
        CHECK{"Valid Read-Only SQL?"}
        EXEC["Read-Only Query Executor"]

        API --> SCHEMA
        SCHEMA --> LLM
        API -->|Manual SQL| VALIDATOR
        VALIDATOR --> CHECK
        CHECK -->|Approved| EXEC
    end

    subgraph Services["AI & Infrastructure"]
        AI["Gemini / OpenAI / Claude / Local LLM"]
        REDIS[("Upstash Redis")]
    end

    USER --> UI
    BFF -->|"Authenticated REST API"| API
    API <-->|Rate Limiting| REDIS
    LLM <-->|Schema-Aware Prompt| AI
    LLM -->|Generated SQL| VALIDATOR
    CHECK -->|Rejected| API
    EXEC --> DB[("SQLite / Local MySQL")]
    DB -->|Query Results| API
    API --> BFF
    BFF --> OUTPUT

    classDef frontend fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef backend fill:#0891b2,color:#fff,stroke:#0e7490
    classDef ai fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef security fill:#d97706,color:#fff,stroke:#b45309
    classDef database fill:#059669,color:#fff,stroke:#047857

    class UI,BFF,OUTPUT frontend
    class API,SCHEMA backend
    class AI,LLM ai
    class VALIDATOR,CHECK,EXEC security
    class DB,REDIS database
```

### How It Works

1. The user submits a question in plain English.
2. Database schema and conversational context are supplied to the LLM.
3. The generated SQL is inspected using SQLGlot AST validation.
4. The user executes the approved query, which is revalidated before read-only database execution.
5. Results are displayed as tables, charts, and optional AI-generated summaries.

For detailed documentation, see [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## 💡 Natural Language to SQL Example

**User Question**

> Show the total number of orders placed by each customer.

**Illustrative Generated SQL**

```sql
SELECT
    customer_id,
    COUNT(*) AS total_orders
FROM orders
GROUP BY customer_id
ORDER BY total_orders DESC;
```

**Application Output:** Validated SQL, interactive results, visualizations, AI-generated insights, and CSV exports.

### Example Business Questions

- What are the top five best-selling products?
- Which product category generates the most revenue?
- Show monthly sales trends.

**[▶ Try QueryPilot AI Live](https://querypilotai.vercel.app/)**

---

## ⚙️ Engineering Decisions

| Design Decision | Engineering Rationale |
| :--- | :--- |
| **Schema-Aware Prompting** | Grounds SQL generation in actual database metadata, reducing unsupported table and column references. |
| **SQLGlot AST Validation** | Inspects SQL structurally instead of relying solely on keyword filtering. |
| **Read-Only Database Access** | Provides database-level protection independently of the LLM. |
| **Bounded Query Repair** | Limits repeated model calls and uncontrolled retry loops. |
| **Next.js Backend-for-Frontend** | Keeps internal credentials server-side and separates UI from backend services. |
| **SQLite & Redis** | Enables lightweight cloud deployment and AI quota management. |

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15, React 19, TypeScript, Tailwind CSS v4 |
| **Backend** | Python 3.12, FastAPI, Pydantic, HTTPX |
| **Generative AI** | Google Gemini, OpenAI, Anthropic Claude, Ollama, LM Studio |
| **SQL Security** | SQLGlot AST Parser |
| **Database** | SQLite, MySQL |
| **Visualization** | Recharts, Lucide React |
| **Rate Limiting** | Upstash Redis |
| **Testing** | Pytest, ESLint, TypeScript |
| **Deployment** | Vercel, GitHub |

---

## 🗄️ Database Design

The application uses a synthetic e-commerce dataset containing **2,210 records across five interconnected relational tables**.

| Table | Records | Description |
| :--- | ---: | :--- |
| `customers` | 100 | Customer information |
| `categories` | 10 | Product categories |
| `products` | 100 | Product catalog |
| `orders` | 500 | Customer transactions |
| `order_items` | 1,500 | Individual order details |
| **Total** | **2,210** | **Relational database records** |

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in
    CATEGORIES ||--o{ PRODUCTS : categorizes
```

SQLite is used for cloud deployment, while MySQL is supported for local development.

---

## 🛡️ Security & Reliability

QueryPilot AI implements defense-in-depth security controls rather than trusting LLM-generated SQL directly.

| Security Control | Implementation |
| :--- | :--- |
| **SQL Validation** | SQLGlot AST inspection and schema allowlists |
| **Statement Restrictions** | Single SELECT or approved non-recursive CTE |
| **Database Protection** | SQLite read-only mode and MySQL SELECT-only account |
| **API Authentication** | Shared internal API key |
| **Rate Limiting** | Redis-backed AI usage quotas |
| **Execution Limits** | Three-second SQLite deadline and 200-row result limit |
| **CSV Security** | Spreadsheet formula-injection protection |
| **Secret Management** | Server-side environment variables |

### Expected SQL Validation Behavior

| SQL Statement | Expected Result |
| :--- | :---: |
| `SELECT * FROM products` | ✅ Allowed |
| `SELECT COUNT(*) FROM orders` | ✅ Allowed |
| `DROP TABLE customers` | ❌ Rejected |
| `DELETE FROM orders` | ❌ Rejected |
| `UPDATE products SET price = 0` | ❌ Rejected |

---

## 🧪 Testing & Evaluation

The repository includes a **20-question SQL benchmark suite**, backend unit tests, security validation tests, and frontend quality checks.

| Evaluation Area | Coverage |
| :--- | :--- |
| SQL Generation | Natural language to SQL benchmark |
| Security | Unsafe statement rejection and AST validation |
| Database | Read-only query execution |
| API Integration | Request and response validation |
| LLM Integration | Optional live Gemini integration test |
| Frontend | Type checking, linting, and production build |
| CSV & Charts | Data parsing, export, and visualization |

<details>
<summary><b>Run backend and frontend tests</b></summary>

### Backend

```bash
cd backend
pip install -r requirements-dev.txt
pytest -v
```

### Frontend

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
node --test tests/csv-and-chart.test.mjs
```

</details>

---

## 🚀 Quickstart

**Prerequisites:** Python 3.12, Node.js compatible with Next.js 15, Git, and a Gemini API key.

<details>
<summary><b>1. Backend setup</b></summary>

```powershell
git clone https://github.com/Charan-Kadamati/QueryPilotAI.git
cd QueryPilotAI/backend

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
Copy-Item .env.example .env

python scripts/create_database.py
```

Generate an internal authentication key:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Configure `backend/.env`:

```env
APP_ENV=development
DATABASE_ENGINE=sqlite
SQLITE_DB_PATH=data/querypilot.db
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
INTERNAL_API_KEY=your_generated_internal_key
```

Start the backend:

```powershell
python -m uvicorn app:app --reload
```

</details>

<details>
<summary><b>2. Frontend setup</b></summary>

Open a new terminal from the repository root:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
```

Configure `frontend/.env.local`:

```env
BACKEND_URL=http://localhost:8000
INTERNAL_API_KEY=your_generated_internal_key
```

Use the same internal API key in both environment files.

```powershell
npm run dev
```

</details>

| Service | Local URL |
| :--- | :--- |
| Frontend | http://localhost:3000 |
| Dashboard | http://localhost:3000/dashboard |
| Backend | http://localhost:8000 |
| Swagger API Docs | http://localhost:8000/docs |

> Never commit actual API keys or environment secrets to GitHub.

---

## 🌐 Technical Documentation

<details>
<summary><b>REST API Reference</b></summary>

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| GET | `/health` | Backend health check |
| GET | `/ready` | Database readiness |
| GET | `/api/schema` | Database schema |
| GET | `/api/examples` | Example questions |
| GET | `/api/usage` | AI usage and quota |
| POST | `/api/generate` | Generate SQL |
| POST | `/api/validate` | Validate SQL |
| POST | `/api/execute` | Execute read-only SQL |
| POST | `/api/explain` | Explain SQL |
| POST | `/api/summarize` | Generate AI summary |

Protected backend endpoints require internal API authentication.

</details>

<details>
<summary><b>Repository Structure</b></summary>

```text
QueryPilotAI/
├── frontend/                 # Next.js frontend
│   ├── app/                  # Pages and API routes
│   ├── lib/                  # Backend integration
│   └── tests/                # Frontend tests
├── backend/                  # FastAPI backend
│   ├── app.py                # API entry point
│   ├── data/                 # SQLite database
│   ├── scripts/              # Database initialization
│   └── requirements.txt
├── database/                 # MySQL schema and seed scripts
├── docs/screenshots/         # Application screenshots
├── ARCHITECTURE.md
├── VERCEL_DEPLOYMENT.md
├── vercel.json
└── README.md
```

</details>

**Additional Documentation:** [System Architecture](./ARCHITECTURE.md) · [Vercel Deployment Guide](./VERCEL_DEPLOYMENT.md)

---

## ☁️ Deployment

[![Live Application](https://img.shields.io/badge/Vercel-Live_Application-000000?style=for-the-badge&logo=vercel)](https://querypilotai.vercel.app/)

**Live URL:** https://querypilotai.vercel.app/

The application uses a Vercel deployment architecture with Next.js, FastAPI, bundled SQLite, and external AI services.

### Current Limitations

- The default database contains synthetic e-commerce data and supports read-only operations.
- Query results and CSV uploads are bounded by application limits.
- AI generation depends on model availability, provider quotas, and hosting limits.

---

## 👤 Author

<div align="center">

### Charan Kadamati

**B.Tech — Computer Science and Engineering (AI & ML)**

SRM University, Chennai

[![GitHub](https://img.shields.io/badge/GitHub-Charan--Kadamati-181717?style=for-the-badge&logo=github)](https://github.com/Charan-Kadamati)

</div>
