# 🚀 QueryPilot AI — Intelligent Text-to-SQL Copilot

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google)](https://ai.google.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)](https://www.sqlite.org/)
[![Vercel](https://img.shields.io/badge/Vercel-black?style=for-the-badge&logo=vercel)](https://vercel.com/)

> **Ask in English. Get answers in SQL.**
>
> A full-stack Generative AI application that converts natural language questions into secure, executable SQL queries and transforms database results into actionable business insights.

**GitHub Repository:** [QueryPilot AI](https://github.com/Charan-Kadamati/QueryPilotAI)

---

## 📌 Project Overview

Traditional database analytics requires technical knowledge of SQL, database schemas, joins, and aggregation functions.

**QueryPilot AI** eliminates this barrier by enabling users to interact with relational databases using plain English. It combines Large Language Models (LLMs), schema-aware prompt engineering, AST-based SQL validation, and interactive data visualization into a unified analytics platform.

The system generates SQL queries, validates them against security rules, executes approved read-only queries, and presents results through interactive charts, tables, AI-generated summaries, and CSV exports.

### 🌟 Key Highlights

- **Natural Language to SQL:** Schema-aware SQL generation using Google Gemini and additional LLM providers.
- **Secure Query Execution:** SQLGlot Abstract Syntax Tree (AST) validation with read-only database access.
- **Realistic Database:** 2,210 synthetic e-commerce records across five interconnected relational tables.
- **Conversational AI:** Context-aware follow-up questions and SQL query refinement.
- **Interactive Analytics:** Automatic chart generation, result summaries, and CSV exports.
- **Custom Dataset Support:** Upload and analyze CSV files using ephemeral SQLite databases.
- **Full-Stack Engineering:** Next.js frontend, FastAPI backend, REST APIs, and Redis rate limiting.

---

## 📸 Application Gallery

| 01. Landing Page | 02. Live SQL Generation |
| :---: | :---: |
| [![Landing Page](docs/screenshots/landing-desktop.png)](docs/screenshots/landing-desktop.png) | [![Live SQL Preview](docs/screenshots/landing-live-preview.png)](docs/screenshots/landing-live-preview.png) |
| *Application overview* | *Natural language to SQL conversion* |

| 03. AI Copilot Workspace | 04. Interactive Data Visualization |
| :---: | :---: |
| [![Dashboard](docs/screenshots/dashboard-results-table.png)](docs/screenshots/dashboard-results-table.png) | [![Charts](docs/screenshots/dashboard-chart.png)](docs/screenshots/dashboard-chart.png) |
| *SQL generation and query execution* | *Automated business analytics* |

| 05. AI Result Summary | 06. Interactive Database Schema |
| :---: | :---: |
| [![AI Summary](docs/screenshots/Ai%20Summary.png)](docs/screenshots/Ai%20Summary.png) | [![ER Diagram](docs/screenshots/dashboard-er-diagram.png)](docs/screenshots/dashboard-er-diagram.png) |
| *AI-generated business insights* | *Relational database exploration* |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    U["User / Natural Language Question"] --> F["Next.js + React Frontend"]

    subgraph Frontend["Frontend Layer"]
        F --> BFF["Next.js Backend-for-Frontend"]
    end

    subgraph Backend["FastAPI Backend"]
        BFF -->|"REST API + Internal Authentication"| API["API Controller"]
        API --> META["Database Schema Metadata"]
        API --> REDIS["Upstash Redis Rate Limiting"]
        API --> LLM["LLM Orchestration"]
        META --> LLM
    end

    subgraph AI["Generative AI Layer"]
        LLM --> GEMINI["Google Gemini / Other LLMs"]
        GEMINI --> SQL["Generated SQL Query"]
    end

    subgraph Security["SQL Security Layer"]
        SQL --> AST["SQLGlot AST Validator"]
        AST --> CHECK{"Valid Read-Only SQL?"}
        CHECK -->|No| REJECT["Reject / Bounded Repair"]
        CHECK -->|Yes| EXEC["Read-Only Query Executor"]
    end

    subgraph Database["Database Layer"]
        EXEC --> DB[("SQLite / MySQL")]
    end

    DB --> RESULTS["Structured Query Results"]
    RESULTS --> F
    F --> OUTPUT["Tables / Charts / AI Summary / CSV"]
    REJECT --> F

    classDef frontend fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef backend fill:#0891b2,color:#fff,stroke:#0e7490
    classDef ai fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef security fill:#d97706,color:#fff,stroke:#b45309
    classDef database fill:#059669,color:#fff,stroke:#047857

    class F,BFF frontend
    class API,META,REDIS backend
    class LLM,GEMINI,SQL ai
    class AST,CHECK,REJECT,EXEC security
    class DB,RESULTS,OUTPUT database
```

---

## 🔄 How It Works

```mermaid
sequenceDiagram
    actor User
    participant UI as Next.js Frontend
    participant API as FastAPI Backend
    participant AI as Gemini LLM
    participant Guard as SQLGlot
    participant DB as Database

    User->>UI: Ask a question in English
    UI->>API: Submit natural language request
    API->>AI: Question + Database Schema
    AI-->>API: Generated SQL Query
    API->>Guard: Validate SQL

    alt Valid Read-Only Query
        Guard-->>API: Approved
        API-->>UI: Return validated SQL
        User->>UI: Execute query
        UI->>API: Execution request
        API->>Guard: Revalidate SQL
        API->>DB: Execute read-only query
        DB-->>API: Query results
        API-->>UI: Structured results
        UI-->>User: Tables, charts and insights
    else Invalid Query
        Guard-->>API: Validation failed
        API-->>UI: Reject or attempt bounded repair
    end
```

1. The user enters a question in natural language.
2. The backend supplies database schema metadata to the LLM.
3. The LLM generates a context-aware SQL query.
4. SQLGlot validates the query against security restrictions.
5. The approved query is executed in read-only mode.
6. Results are displayed through tables, charts, and optional AI summaries.

---

## 💡 Example: Natural Language to SQL

**User Input**

> Show the total number of orders placed by each customer.

**Generated SQL — Illustrative Example**

```sql
SELECT
    customer_id,
    COUNT(*) AS total_orders
FROM orders
GROUP BY customer_id
ORDER BY total_orders DESC;
```

**Application Output**

- Executable SQL query
- Interactive results table
- Automatically selected visualization
- AI-generated result summary
- Downloadable CSV report

### Example Business Questions

| Category | Natural Language Question |
| :--- | :--- |
| Revenue Analytics | What is the total revenue generated? |
| Product Performance | Show the top five best-selling products. |
| Customer Analytics | Which customers placed the most orders? |
| Sales Trends | Show monthly sales trends. |
| Category Analysis | Which category generates the most revenue? |
| Order Analytics | What is the average order value? |

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15, React 19, TypeScript |
| **UI & Styling** | Tailwind CSS v4, Lucide React |
| **Backend** | Python 3.12, FastAPI, Pydantic |
| **Generative AI** | Google Gemini, OpenAI, Anthropic Claude |
| **Local AI** | Ollama, LM Studio |
| **Prompt Engineering** | Schema-aware prompting, structured LLM responses |
| **SQL Validation** | SQLGlot AST Parser |
| **Database** | SQLite, MySQL |
| **Data Visualization** | Recharts |
| **Rate Limiting** | Upstash Redis |
| **API Communication** | REST APIs, HTTPX |
| **Testing** | Pytest, ESLint, TypeScript |
| **Deployment** | Vercel, GitHub |

---

## 🗄️ Database Design

The application uses a synthetic e-commerce relational database for demonstrating natural language analytics and business intelligence.

| Table | Records | Description |
| :--- | ---: | :--- |
| `customers` | 100 | Customer information |
| `categories` | 10 | Product categories |
| `products` | 100 | Product catalog |
| `orders` | 500 | Customer transactions |
| `order_items` | 1,500 | Individual order details |
| **Total** | **2,210** | **Relational database records** |

### Entity-Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in
    CATEGORIES ||--o{ PRODUCTS : categorizes
```

SQLite is the default database for cloud deployment, while MySQL is supported for local development.

---

## 🛡️ Security & Reliability

Unlike basic Text-to-SQL applications, QueryPilot AI implements defense-in-depth security controls to reduce the risk of unsafe database operations.

| Security Feature | Implementation |
| :--- | :--- |
| **SQL Validation** | SQLGlot AST inspection |
| **Read-Only Execution** | Only approved SELECT and non-recursive CTE queries |
| **Schema Protection** | Table, column, and function allowlists |
| **Database Security** | SQLite read-only mode and MySQL SELECT-only account |
| **API Authentication** | Shared internal API key |
| **Rate Limiting** | Upstash Redis |
| **Execution Timeout** | SQLite query deadline of 3 seconds |
| **Result Limitation** | Maximum 200 returned rows |
| **CSV Security** | Spreadsheet formula-injection protection |
| **Secret Management** | Server-side environment variables |

### SQL Security Examples

| SQL Query | Validation Result |
| :--- | :--- |
| `SELECT * FROM products` | ✅ Allowed |
| `SELECT COUNT(*) FROM orders` | ✅ Allowed |
| `DROP TABLE customers` | ❌ Blocked |
| `DELETE FROM orders` | ❌ Blocked |
| `UPDATE products SET price = 0` | ❌ Blocked |

---

## 🧪 Testing & Evaluation

The repository includes a **20-question SQL benchmark suite**, backend unit tests, security validation tests, and frontend build checks.

| Test Category | Evaluation Scope |
| :--- | :--- |
| SQL Generation | Natural language to SQL benchmark |
| SQL Security | Unsafe statement rejection |
| Database Execution | Read-only query execution |
| API Integration | Request and response validation |
| LLM Integration | Optional live Gemini integration |
| Frontend | Type checking, linting, production build |
| CSV & Charts | Data parsing, export and visualization |

### Run Backend Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest -v
```

### Run Frontend Checks

```bash
cd frontend
npm run typecheck
npm run lint
npm run build
```

---

## 🌐 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Backend health check |
| `GET` | `/ready` | Database readiness |
| `GET` | `/api/schema` | Database schema and relationships |
| `GET` | `/api/examples` | Example analytics questions |
| `GET` | `/api/usage` | AI usage and quota |
| `POST` | `/api/generate` | Generate SQL from natural language |
| `POST` | `/api/validate` | Validate SQL query |
| `POST` | `/api/execute` | Execute read-only SQL |
| `POST` | `/api/explain` | Explain generated SQL |
| `POST` | `/api/summarize` | Generate AI result summary |

Protected backend endpoints require internal API authentication.

---

## 🚀 Quickstart

### 1. Clone Repository

```bash
git clone https://github.com/Charan-Kadamati/QueryPilotAI.git
cd QueryPilotAI
```

### 2. Backend Setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/create_database.py
```

Configure `backend/.env`:

```env
APP_ENV=development
DATABASE_ENGINE=sqlite
SQLITE_DB_PATH=data/querypilot.db
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-2.5-flash
INTERNAL_API_KEY=your_secure_internal_key
```

Start the backend:

```bash
python -m uvicorn app:app --reload
```

### 3. Frontend Setup

Open a new terminal from the repository root:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
```

Configure `frontend/.env.local`:

```env
BACKEND_URL=http://localhost:8000
INTERNAL_API_KEY=your_secure_internal_key
```

Use the same internal API key in both environment files.

```bash
npm run dev
```

| Service | Local URL |
| :--- | :--- |
| Frontend | http://localhost:3000 |
| Dashboard | http://localhost:3000/dashboard |
| Backend | http://localhost:8000 |
| Swagger API Docs | http://localhost:8000/docs |

> Never commit actual API keys or environment secrets to GitHub.

---

## ☁️ Deployment

QueryPilot AI is designed for Vercel deployment using a Next.js frontend, FastAPI backend, bundled SQLite database, and external AI APIs.

Refer to [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md) for deployment configuration, environment variables, and service routing.

The public demo is subject to AI provider quotas and hosting plan limits.

---

## 📁 Repository Structure

```text
QueryPilotAI/
├── frontend/                   # Next.js frontend
│   ├── app/                    # Pages and API routes
│   ├── lib/                    # Backend integration
│   ├── tests/                  # Frontend tests
│   └── .env.example
├── backend/                    # FastAPI backend
│   ├── app.py                  # API entry point
│   ├── data/                   # SQLite database
│   ├── scripts/                # Database initialization
│   ├── requirements.txt
│   └── .env.example
├── database/                   # MySQL schema and seed scripts
├── docs/
│   └── screenshots/            # Application screenshots
├── ARCHITECTURE.md
├── VERCEL_DEPLOYMENT.md
├── vercel.json
└── README.md
```

---

## 👤 Author

**Charan Kadamati**

B.Tech — Computer Science and Engineering (AI & ML)  
SRM University, Chennai

[![GitHub](https://img.shields.io/badge/GitHub-Charan--Kadamati-181717?style=for-the-badge&logo=github)](https://github.com/Charan-Kadamati)

---

<div align="center">

**QueryPilot AI — Making database intelligence accessible through natural language.**

⭐ Star this repository if you find it useful.

</div>
