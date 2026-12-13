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

[![Database Records](https://img.shields.io/badge/Database_Records-2%2C210-success?style=flat-square)](#-database-design)
[![LLM Providers](https://img.shields.io/badge/LLM_Providers-4-blueviolet?style=flat-square)](#-technology-stack)
[![Benchmark Questions](https://img.shields.io/badge/Benchmark_Questions-20-blue?style=flat-square)](#-testing--evaluation)
[![SQL Security](https://img.shields.io/badge/SQL_Security-Read_Only-success?style=flat-square)](#-security--reliability)

**[🌐 Live Demo](https://querypilotai.vercel.app/)** •
[Features](#-key-features) •
[Screenshots](#-application-gallery) •
[Architecture](#-system-architecture) •
[Security](#-security--reliability) •
[Quickstart](#-quickstart)

</div>

---

## 📌 Project Overview

Accessing relational databases traditionally requires knowledge of SQL, database schemas, joins, and aggregation functions.

**QueryPilot AI** simplifies this process by allowing users to ask business questions in plain English and receive validated SQL queries, real database results, interactive visualizations, and AI-generated insights.

The application combines **Large Language Models (LLMs), schema-aware prompt engineering, Abstract Syntax Tree (AST) validation, and read-only database execution** within a modern full-stack architecture.

> **Problem:** Non-technical users depend on SQL expertise to access business data.
>
> **Solution:** A conversational AI copilot that translates natural language into validated SQL and actionable analytics.

---

## 📊 Project at a Glance

<div align="center">

| Database Records | Relational Tables | LLM Providers | Benchmark Questions |
| :---: | :---: | :---: | :---: |
| **2,210** | **5** | **4** | **20** |

| Query Result Limit | SQLite Execution Deadline | Database Engines | CSV Row Limit |
| :---: | :---: | :---: | :---: |
| **200 Rows** | **3 Seconds** | **2** | **2,000 Rows** |

</div>

---

## ✨ Key Features

| Feature | Description |
| :--- | :--- |
| 🤖 **Text-to-SQL Generation** | Converts natural language into SQL using schema-aware LLM prompting. |
| 🛡️ **AST-Based SQL Validation** | Uses SQLGlot to restrict queries to approved read-only operations. |
| 💬 **Conversational Analytics** | Supports follow-up questions and contextual SQL refinement. |
| 📈 **Interactive Visualization** | Automatically selects bar, line, or pie charts based on query results. |
| 🧠 **AI Result Summarization** | Explains trends, top contributors, and outliers in plain English. |
| 📂 **Bring Your Own CSV** | Supports custom CSV analytics through ephemeral SQLite databases. |
| 🗄️ **Schema Explorer** | Interactive database tables, relationships, and ER diagrams. |
| ⚡ **SQL Playground** | Manually write, validate, and execute read-only SQL queries. |
| 🔄 **Bounded Query Repair** | Allows one controlled repair attempt when generated SQL fails validation. |
| 🔐 **Multi-Provider AI** | Supports Gemini, OpenAI, Anthropic Claude, and compatible local models. |

---

## 📸 Application Gallery

| 01. Landing Page | 02. Live SQL Generation |
| :---: | :---: |
| [![Landing Page](docs/screenshots/landing-desktop.png)](docs/screenshots/landing-desktop.png) | [![Live SQL Preview](docs/screenshots/landing-live-preview.png)](docs/screenshots/landing-live-preview.png) |
| *Modern application interface* | *Natural language to SQL conversion* |

| 03. AI Copilot Workspace | 04. Interactive Data Visualization |
| :---: | :---: |
| [![Copilot Workspace](docs/screenshots/dashboard-results-table.png)](docs/screenshots/dashboard-results-table.png) | [![Data Visualization](docs/screenshots/dashboard-chart.png)](docs/screenshots/dashboard-chart.png) |
| *SQL generation and database results* | *Automated business analytics* |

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
        UI["Copilot Workspace"]
        BFF["Backend-for-Frontend"]
        OUTPUT["Results / Charts / AI Summary"]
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

    subgraph External["External Services"]
        AI["Gemini / OpenAI / Claude / Local LLM"]
        REDIS[("Upstash Redis")]
    end

    subgraph Database["Database Layer"]
        DB[("SQLite / Local MySQL")]
    end

    USER --> UI
    BFF -->|"Authenticated REST API"| API
    API <-->|Quota Management| REDIS
    LLM <-->|Schema-Aware Prompt| AI
    LLM -->|Generated SQL| VALIDATOR
    CHECK -->|Rejected| API
    EXEC --> DB
    DB -->|Query Results| API
    API --> BFF
    BFF --> OUTPUT

    classDef frontend fill:#2563eb,color:#fff,stroke:#1d4ed8
    classDef backend fill:#0891b2,color:#fff,stroke:#0e7490
    classDef intelligence fill:#7c3aed,color:#fff,stroke:#6d28d9
    classDef security fill:#d97706,color:#fff,stroke:#b45309
    classDef database fill:#059669,color:#fff,stroke:#047857

    class UI,BFF,OUTPUT frontend
    class API,SCHEMA backend
    class AI,LLM intelligence
    class VALIDATOR,CHECK,EXEC security
    class DB,REDIS database
```

### Query Processing Pipeline

```mermaid
flowchart LR
    A["Natural Language"] --> B["Schema-Aware Prompt"]
    B --> C["LLM SQL Generation"]
    C --> D["AST Validation"]
    D --> E["Read-Only Execution"]
    E --> F["Results & Insights"]
```

1. The user submits a natural language question.
2. Database metadata and conversational context are supplied to the selected LLM.
3. The model generates a structured SQL response.
4. SQLGlot validates the query against approved statements, tables, columns, and functions.
5. The user can execute the validated SQL, which is checked again before database execution.
6. Results are presented through interactive tables, charts, CSV exports, and optional AI summaries.

For additional details, see [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## 💡 Example: Natural Language to SQL

### User Question

> Show the total number of orders placed by each customer.

### Illustrative Generated SQL

```sql
SELECT
    customer_id,
    COUNT(*) AS total_orders
FROM orders
GROUP BY customer_id
ORDER BY total_orders DESC;
```

### Application Output

- Validated SQL query
- Interactive database results
- Automatically selected visualization
- Optional AI-generated business insights
- Downloadable CSV report

**[▶ Try QueryPilot AI](https://querypilotai.vercel.app/)**

### Example Business Use Cases

| Business Objective | Natural Language Question |
| :--- | :--- |
| Revenue Analysis | What is the total revenue generated? |
| Product Performance | Show the top five best-selling products. |
| Customer Analytics | Which customers placed the most orders? |
| Sales Trends | Show historical monthly sales trends. |
| Category Performance | Which category generates the most revenue? |

---

## ⚙️ Engineering Decisions

| Design Decision | Reason |
| :--- | :--- |
| **Schema-Aware Prompting** | Grounds SQL generation in actual database tables and relationships, reducing unsupported schema references. |
| **SQLGlot AST Validation** | Provides structural SQL inspection instead of relying solely on keyword filtering. |
| **Read-Only Database Execution** | Adds database-level protection even if generated SQL is incorrect. |
| **Bounded SQL Repair** | Limits repeated model calls and uncontrolled retry loops. |
| **Next.js Backend-for-Frontend** | Keeps shared internal credentials server-side and separates UI logic from backend services. |
| **SQLite for Cloud Deployment** | Avoids the need for a separately hosted relational database for the portfolio demonstration. |
| **MySQL for Local Development** | Demonstrates support for a second relational database engine and SQL dialect. |
| **Redis Rate Limiting** | Controls AI request quotas and helps prevent excessive API usage. |
| **Ephemeral CSV Processing** | Enables custom dataset analysis without persistent server-side file storage. |

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15, React 19, TypeScript |
| **UI & Styling** | Tailwind CSS v4, Lucide React |
| **Backend** | Python 3.12, FastAPI, Pydantic |
| **Generative AI** | Google Gemini, OpenAI, Anthropic Claude |
| **Local LLMs** | Ollama, LM Studio |
| **Prompt Engineering** | Schema-aware prompting, structured outputs, conversational context |
| **SQL Security** | SQLGlot Abstract Syntax Tree |
| **Database** | SQLite, MySQL |
| **Data Visualization** | Recharts |
| **Rate Limiting** | Upstash Redis |
| **API Communication** | REST APIs, HTTPX |
| **Testing** | Pytest, ESLint, TypeScript |
| **Deployment** | Vercel, GitHub |

---

## 🗄️ Database Design

QueryPilot AI uses a synthetic e-commerce relational database containing **2,210 records across five interconnected tables**.

| Table | Records | Description |
| :--- | ---: | :--- |
| `customers` | 100 | Customer information |
| `categories` | 10 | Product categories |
| `products` | 100 | Product catalog |
| `orders` | 500 | Customer transactions |
| `order_items` | 1,500 | Individual order line items |
| **Total** | **2,210** | **Relational database records** |

### Entity-Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : included_in
    CATEGORIES ||--o{ PRODUCTS : categorizes
```

The database supports realistic analytics involving joins, aggregations, grouping, filtering, ranking, and historical sales trends.

**SQLite** is used for cloud deployment, while **MySQL** is supported for local development.

---

## 🛡️ Security & Reliability

QueryPilot AI implements defense-in-depth security controls rather than trusting LLM-generated SQL directly.

```mermaid
flowchart LR
    A["Generated or Manual SQL"] --> B["SQLGlot AST Inspection"]
    B --> C{"Read-Only and Approved?"}
    C -->|No| D["Reject Query"]
    C -->|Yes| E["Read-Only Database"]
    E --> F["Execution Deadline"]
    F --> G["Result Row Limit"]
    G --> H["Safe Output"]

    classDef blocked fill:#dc2626,color:#fff,stroke:#b91c1c
    classDef approved fill:#059669,color:#fff,stroke:#047857

    class D blocked
    class E,F,G,H approved
```

| Security Control | Implementation |
| :--- | :--- |
| **SQL Validation** | SQLGlot AST inspection before execution |
| **Statement Restrictions** | Single SELECT or approved non-recursive CTE |
| **Schema Protection** | Approved table, column, and function allowlists |
| **SQLite Security** | Read-only URI, query-only pragma, authorizer callback |
| **MySQL Security** | Dedicated SELECT-only database account |
| **API Authentication** | Shared internal API key |
| **Rate Limiting** | Redis-backed AI usage quotas |
| **Execution Control** | Three-second SQLite execution deadline |
| **Result Protection** | Maximum 200 returned rows |
| **CSV Export Security** | Spreadsheet formula-injection protection |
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
| **SQL Generation** | 20-question natural language SQL benchmark |
| **SQL Security** | Unsafe statement rejection and AST validation |
| **Database Execution** | Read-only query execution |
| **API Integration** | Request and response validation |
| **LLM Integration** | Optional live Gemini integration test |
| **Frontend Quality** | Type checking, linting, production build |
| **CSV & Visualization** | Data parsing, export, and chart selection |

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

## 🌐 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Backend health check |
| `GET` | `/ready` | Database readiness |
| `GET` | `/api/schema` | Database schema and relationships |
| `GET` | `/api/examples` | Curated example questions |
| `GET` | `/api/usage` | AI quota and usage information |
| `POST` | `/api/generate` | Generate SQL from natural language |
| `POST` | `/api/validate` | Validate SQL using AST inspection |
| `POST` | `/api/execute` | Execute approved read-only SQL |
| `POST` | `/api/explain` | Explain generated SQL |
| `POST` | `/api/summarize` | Generate AI result summaries |

Protected backend endpoints require internal API authentication.

---

## 🚀 Quickstart

### Prerequisites

- Python 3.12
- Node.js compatible with Next.js 15
- Google Gemini API key
- Git

<details>
<summary><b>1. Clone and configure the backend</b></summary>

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
<summary><b>2. Configure and launch the frontend</b></summary>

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

### Local Application URLs

| Service | URL |
| :--- | :--- |
| Frontend | http://localhost:3000 |
| Copilot Dashboard | http://localhost:3000/dashboard |
| FastAPI Backend | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |

> Never commit actual API keys, passwords, or environment secrets to GitHub.

---

## ☁️ Deployment

[![Live Application](https://img.shields.io/badge/Vercel-Live_Application-000000?style=for-the-badge&logo=vercel)](https://querypilotai.vercel.app/)

**Live URL:** https://querypilotai.vercel.app/

QueryPilot AI uses a Vercel deployment architecture with a Next.js frontend, FastAPI backend, bundled read-only SQLite database, and external AI services.

Deployment configuration and required environment variables are documented in [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md).

The public application is subject to hosting limits, model availability, and AI provider quotas.

---

## 📁 Repository Structure

```text
QueryPilotAI/
├── frontend/                 # Next.js frontend
│   ├── app/                  # Pages and BFF API routes
│   ├── lib/                  # Backend integration
│   ├── tests/                # Frontend tests
│   └── .env.example
│
├── backend/                  # FastAPI backend
│   ├── app.py                # API entry point
│   ├── data/                 # SQLite database
│   ├── scripts/              # Database initialization
│   ├── requirements.txt
│   └── .env.example
│
├── database/                 # MySQL schema and seed scripts
├── docs/
│   └── screenshots/          # Application screenshots
│
├── ARCHITECTURE.md           # Technical architecture
├── VERCEL_DEPLOYMENT.md      # Deployment documentation
├── vercel.json               # Vercel configuration
└── README.md
```

---

## ⚠️ Current Limitations

- The default database contains synthetic e-commerce data.
- Database execution is intentionally restricted to read-only queries.
- Query results are limited to 200 rows.
- CSV uploads are limited to 512 KB and 2,000 rows.
- AI generation depends on provider availability and configured quotas.
- Local LLMs require a compatible local network environment.
- Benchmark accuracy depends on the selected model and evaluation dataset.

---

## 👤 Author

<div align="center">

### Charan Kadamati

**B.Tech — Computer Science and Engineering (AI & ML)**

SRM University, Chennai

[![GitHub](https://img.shields.io/badge/GitHub-Charan--Kadamati-181717?style=for-the-badge&logo=github)](https://github.com/Charan-Kadamati)
[![Live Demo](https://img.shields.io/badge/Live_Demo-QueryPilot_AI-22C55E?style=for-the-badge&logo=vercel)](https://querypilotai.vercel.app/)

</div>
