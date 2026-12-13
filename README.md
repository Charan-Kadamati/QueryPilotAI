# 🚀 QueryPilot AI — Intelligent Text-to-SQL Copilot

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Gemini](https://img.shields.io/badge/Google_Gemini-2.5_Flash-4285F4?style=for-the-badge&logo=google)](https://ai.google.dev/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite)](https://www.sqlite.org/)
[![MySQL](https://img.shields.io/badge/MySQL-Supported-4479A1?style=for-the-badge&logo=mysql)](https://www.mysql.com/)
[![Redis](https://img.shields.io/badge/Redis-Rate_Limiting-DC382D?style=for-the-badge&logo=redis)](https://redis.io/)
[![Vercel](https://img.shields.io/badge/Vercel-Deployment-black?style=for-the-badge&logo=vercel)](https://vercel.com/)
[![SQLGlot](https://img.shields.io/badge/SQLGlot-AST_Validation-success?style=for-the-badge)](https://github.com/tobymao/sqlglot)

> **Ask in English. Get answers in SQL.**
>
> An intelligent, secure, full-stack AI SQL Copilot that transforms natural language questions into actionable database insights.
>
> **GitHub Repository:** [QueryPilot AI](https://github.com/Charan-Kadamati/QueryPilotAI)

---

## 📌 Executive Summary

Traditional database analytics requires knowledge of SQL, database schemas, relationships, joins, and aggregation functions. This creates a barrier for business analysts, product managers, and non-technical users who need quick access to data-driven insights.

**QueryPilot AI** bridges this gap by combining Generative AI, schema-aware prompt engineering, Abstract Syntax Tree (AST) validation, and interactive data visualization into a unified analytics platform.

Users can ask questions in plain English, generate SQL queries, execute them against a realistic e-commerce database, and explore the results through interactive charts, tables, AI-generated summaries, and downloadable CSV reports.

Unlike basic Text-to-SQL applications, QueryPilot AI incorporates multiple layers of database security, conversational query refinement, multi-provider LLM support, and read-only execution controls.

### 🌟 Key Portfolio Highlights

- **2,210 Synthetic Database Records:** A relational e-commerce dataset distributed across five interconnected tables.
- **Four LLM Provider Options:** Google Gemini, OpenAI, Anthropic Claude, and local OpenAI-compatible models.
- **Schema-Aware SQL Generation:** Uses actual database metadata to generate contextually relevant SQL queries.
- **AST-Based SQL Security:** SQLGlot validation restricts execution to approved read-only queries.
- **Conversational Analytics:** Supports follow-up questions and contextual SQL refinement.
- **Bring Your Own CSV:** Analyze custom CSV datasets using ephemeral in-memory SQLite.
- **Interactive Data Visualization:** Automatically generates bar, line, and pie charts.
- **20-Question Benchmark Suite:** Includes backend, security, and SQL generation evaluation tests.
- **Full-Stack Architecture:** Next.js frontend and FastAPI backend designed for Vercel deployment.

---

## 📊 Project at a Glance

| Metric | Details |
| :--- | :--- |
| Total Database Records | **2,210** |
| Relational Database Tables | **5** |
| Supported LLM Provider Options | **4** |
| Curated Example Questions | **15** |
| Benchmark Test Questions | **20** |
| Maximum Query Results | **200 Rows** |
| SQL Execution Deadline | **3 Seconds** |
| Maximum CSV Upload Size | **512 KB** |
| Maximum CSV Records | **2,000 Rows** |
| Supported Database Engines | **SQLite & MySQL** |
| Default Daily AI Quota | **20 Requests** |
| Application Architecture | **Next.js + FastAPI** |

---

## 📸 Application Gallery

### 01. Landing Page & Live SQL Preview

| Landing Page | Interactive SQL Preview |
| :---: | :---: |
| [![Landing Page](docs/screenshots/landing-desktop.png)](docs/screenshots/landing-desktop.png) | [![Live Preview](docs/screenshots/landing-live-preview.png)](docs/screenshots/landing-live-preview.png) |
| *Modern landing page with application overview* | *Natural language to SQL demonstration* |

### 02. AI Copilot Workspace & Analytics

| SQL Results Dashboard | AI-Generated Summary |
| :---: | :---: |
| [![Results Dashboard](docs/screenshots/dashboard-results-table.png)](docs/screenshots/dashboard-results-table.png) | [![AI Summary](docs/screenshots/Ai%20Summary.png)](docs/screenshots/Ai%20Summary.png) |
| *Generated SQL and interactive query results* | *Plain-English insights from database results* |

### 03. Data Visualization & Database Schema

| Interactive Charts | Entity-Relationship Diagram |
| :---: | :---: |
| [![Charts](docs/screenshots/dashboard-chart.png)](docs/screenshots/dashboard-chart.png) | [![ER Diagram](docs/screenshots/dashboard-er-diagram.png)](docs/screenshots/dashboard-er-diagram.png) |
| *Automatic data visualization using Recharts* | *Interactive relational database exploration* |

### 04. Multi-Provider AI & Custom CSV Analytics

| AI Model Configuration | Bring Your Own CSV |
| :---: | :---: |
| [![Model Settings](docs/screenshots/dashboard-model-settings.png)](docs/screenshots/dashboard-model-settings.png) | [![CSV Workspace](docs/screenshots/dashboard-byo-csv.png)](docs/screenshots/dashboard-byo-csv.png) |
| *Multiple LLM providers and API configuration* | *Natural language analytics on custom datasets* |

<details>
<summary>📱 View Responsive Mobile Workspace</summary>

![Mobile Workspace](docs/screenshots/dashboard-mobile.png)

</details>

### Detailed Application Breakdown

| Module | Description | Key Capabilities |
| :--- | :--- | :--- |
| **AI SQL Copilot** | Natural language database assistant | Schema-aware SQL generation, clarification, conversational refinement |
| **SQL Playground** | Manual SQL development environment | SQL editing, validation, execution, syntax highlighting |
| **Analytics Dashboard** | Interactive result exploration | Tables, pagination, charts, execution latency |
| **AI Summary** | Natural language result interpretation | Trends, top contributors, outliers |
| **Schema Explorer** | Database structure visualization | Tables, columns, primary keys, foreign keys, ER diagrams |
| **Model Settings** | LLM provider configuration | Gemini, OpenAI, Claude, local models |
| **CSV Workspace** | Custom dataset analytics | Browser-side parsing, ephemeral SQLite execution, CSV export |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Client["🖥️ Client Application"]
        U["User"]
        UI["Next.js 15 + React 19"]
        U --> UI
    end

    subgraph Frontend["🎨 Frontend Layer"]
        UI --> CHAT["Natural Language Copilot"]
        UI --> PLAY["SQL Playground"]
        UI --> SCHEMA["Schema Explorer"]
        UI --> CSV["CSV Workspace"]
        CHAT --> BFF["Next.js Backend-for-Frontend"]
        PLAY --> BFF
        SCHEMA --> BFF
        CSV --> BFF
    end

    subgraph Backend["⚙️ FastAPI Backend"]
        BFF -->|"Internal API Authentication"| API["FastAPI REST API"]
        API --> META["Database Schema Metadata"]
        API --> LIMIT["Redis Rate Limiting"]
        API --> ENGINE["LLM Orchestration"]
    end

    subgraph Intelligence["🧠 Generative AI Layer"]
        META --> ENGINE
        ENGINE --> GEMINI["Google Gemini"]
        ENGINE --> OPENAI["OpenAI"]
        ENGINE --> CLAUDE["Anthropic Claude"]
        ENGINE --> LOCAL["Local LLM"]
        GEMINI & OPENAI & CLAUDE & LOCAL --> SQL["Generated SQL"]
    end

    subgraph Security["🛡️ SQL Security Layer"]
        SQL --> AST["SQLGlot AST Parser"]
        AST --> VALIDATE{"Valid Read-Only SQL?"}
        VALIDATE -->|No| REJECT["Reject or Bounded Repair"]
        VALIDATE -->|Yes| EXEC["Read-Only Query Executor"]
    end

    subgraph Data["🗄️ Database Layer"]
        EXEC --> SQLITE[("SQLite Database")]
        EXEC --> MYSQL[("Optional Local MySQL")]
        EXEC --> MEMORY[("Ephemeral CSV Database")]
    end

    subgraph Output["📊 Analytics & Insights"]
        SQLITE & MYSQL & MEMORY --> RESULTS["Query Results"]
        RESULTS --> TABLE["Interactive Results Table"]
        RESULTS --> CHART["Recharts Visualization"]
        RESULTS --> SUMMARY["AI Result Summary"]
        RESULTS --> EXPORT["CSV Export"]
    end

    REJECT --> UI
    TABLE & CHART & SUMMARY & EXPORT --> UI
```

For additional technical documentation, refer to [ARCHITECTURE.md](./ARCHITECTURE.md).

---

## 🔄 Natural Language to SQL Workflow

```mermaid
sequenceDiagram
    actor User
    participant UI as Next.js Frontend
    participant API as FastAPI Backend
    participant LLM as AI Model
    participant Guard as SQLGlot Validator
    participant DB as Read-Only Database

    User->>UI: Ask a question in English
    UI->>API: Send natural language request
    API->>API: Check quota and retrieve schema
    API->>LLM: Question + schema-aware prompt
    LLM-->>API: Structured SQL response
    API->>Guard: Parse and validate SQL

    alt Valid SQL
        Guard-->>API: Validation successful
        API-->>UI: Return generated SQL
        User->>UI: Execute SQL
        UI->>API: Submit SQL for execution
        API->>Guard: Revalidate SQL
        API->>DB: Execute read-only query
        DB-->>API: Return query results
        API-->>UI: Results and execution metadata
        UI-->>User: Display table and charts
    else Invalid SQL
        Guard-->>API: Validation error
        API-->>UI: Reject or attempt bounded repair
    end
```

### ⚡ Query Processing Pipeline

1. **Natural Language Input:** The user submits a business analytics question.
2. **Schema Retrieval:** The backend retrieves relevant database tables and relationships.
3. **Prompt Engineering:** Database metadata and conversational context are supplied to the selected LLM.
4. **SQL Generation:** The model produces a structured SQL response.
5. **AST Validation:** SQLGlot checks the query against read-only security rules.
6. **Query Execution:** Validated SQL is executed against the selected database.
7. **Result Processing:** Query output is formatted into structured records.
8. **Visualization:** Appropriate charts are generated from the returned data.
9. **AI Summarization:** Users can request a plain-English explanation of the results.

---

## ✨ Core Features

### 🤖 1. Intelligent Text-to-SQL Generation

- Converts natural language questions into executable SQL.
- Uses live database schema metadata.
- Supports joins, aggregations, filtering, grouping, and subqueries.
- Requests clarification for ambiguous questions.
- Supports conversational follow-up queries.
- Allows one bounded SQL repair attempt.

### 🧠 2. Multi-Provider LLM Support

| AI Provider | Model / Interface | Configuration |
| :--- | :--- | :--- |
| **Google Gemini** | Gemini 2.5 Flash | Default provider |
| **OpenAI** | OpenAI API | User-provided API key |
| **Anthropic** | Claude API | User-provided API key |
| **Local Models** | Ollama / LM Studio | Local OpenAI-compatible endpoint |

Local model connectivity depends on the deployment environment. A cloud-hosted backend cannot directly access a model running on a user's localhost.

### 🛡️ 3. SQLGlot AST Security Engine

Every generated or manually edited SQL query is parsed into an Abstract Syntax Tree before execution.

The validation layer checks:

- Statement type.
- Approved database tables.
- Approved columns.
- Allowed SQL functions.
- Multiple-statement restrictions.
- Read-only query requirements.
- Non-recursive CTE restrictions.

Only approved read-only queries are allowed to proceed.

### 📈 4. Interactive Data Visualization

- Bar charts for categorical comparisons.
- Line charts for time-series trends.
- Pie charts for proportional distributions.
- Interactive and paginated results tables.
- Query execution latency.
- CSV export with spreadsheet formula-injection protection.

### 📂 5. Bring Your Own CSV

Users can upload their own CSV datasets and perform natural language analytics without manually creating database tables.

- Maximum file size: **512 KB**.
- Maximum records: **2,000 rows**.
- Browser-memory CSV parsing.
- Ephemeral in-memory SQLite processing.
- No persistent server-side CSV storage.

### 💬 6. Conversational Query Refinement

QueryPilot AI supports contextual follow-up questions.

**Example conversation:**

| User Question | Query Intent |
| :--- | :--- |
| Show total sales by category | Category-level revenue aggregation |
| Only show the top five | Ranking and result limitation |
| Filter for last month | Date-based filtering |
| Explain these results | Natural language result summarization |

### 🗄️ 7. Interactive Database Schema Explorer

- Explore database tables and columns.
- Identify primary and foreign keys.
- Understand relationships using ER diagrams.
- Inspect database row counts.
- View the active SQL dialect.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15, React 19, TypeScript |
| **UI & Styling** | Tailwind CSS v4, Lucide React |
| **Visualization** | Recharts |
| **Backend** | Python 3.12, FastAPI, Pydantic v2 |
| **Generative AI** | Google Gemini, OpenAI, Anthropic Claude |
| **Local AI** | Ollama, LM Studio |
| **Prompt Engineering** | Schema-aware prompting, structured responses |
| **SQL Validation** | SQLGlot AST Parser |
| **Database** | SQLite, MySQL |
| **Database Connectivity** | sqlite3, PyMySQL |
| **HTTP Communication** | HTTPX, REST APIs |
| **Rate Limiting** | Upstash Redis |
| **Testing** | Pytest, TypeScript checks, ESLint |
| **Deployment** | Vercel |
| **Version Control** | Git, GitHub |

---

## 📊 E-Commerce Dataset

QueryPilot AI uses a realistic synthetic e-commerce relational database to demonstrate business intelligence and natural language analytics.

### Dataset Distribution

| Database Table | Records | Purpose |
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

The diagram represents the logical relationships between the five core database entities.

---

## 💡 Example Analytics Questions

| Category | Natural Language Question |
| :--- | :--- |
| **Revenue Analytics** | What is the total revenue generated? |
| **Product Performance** | Show the top five best-selling products. |
| **Customer Analytics** | Which customers placed the most orders? |
| **Category Analysis** | Which product category generates the most revenue? |
| **Sales Trends** | Show monthly sales trends. |
| **Order Analytics** | What is the average order value? |
| **Business Intelligence** | Compare sales performance across product categories. |
| **Ranking** | Find the ten highest-value customers. |

### Illustrative SQL Generation Example

**Natural Language Input:**

> Show the total number of orders placed by each customer.

**Illustrative SQL Output:**

```sql
SELECT
    customer_id,
    COUNT(*) AS total_orders
FROM orders
GROUP BY customer_id
ORDER BY total_orders DESC;
```

**Expected Output Format:**

| customer_id | total_orders |
| :--- | ---: |
| 12 | 15 |
| 38 | 13 |
| 57 | 11 |

*The values above are illustrative, not measured database results.*

---

## 🛡️ Security & Privacy Architecture

QueryPilot AI uses defense-in-depth controls rather than relying solely on the LLM to produce safe SQL.

```mermaid
flowchart TD
    A["Incoming API Request"] --> B["Internal API Authentication"]
    B --> C["Redis Rate Limiting"]
    C --> D["SQLGlot AST Validation"]
    D --> E{"Approved Read-Only Query?"}
    E -->|No| F["Reject Query"]
    E -->|Yes| G["Database Read-Only Mode"]
    G --> H["Database Authorization"]
    H --> I["Execution Deadline"]
    I --> J["Result Row Limit"]
    J --> K["Safe Result Formatting"]
    K --> L["Protected CSV Export"]
```

### Security Controls

| Security Layer | Implementation |
| :--- | :--- |
| **API Authentication** | Shared internal API key with constant-time comparison |
| **SQL Validation** | SQLGlot AST inspection |
| **Statement Restrictions** | Single read-only SELECT or approved WITH query |
| **Schema Restrictions** | Approved table, column, and function allowlists |
| **SQLite Protection** | Read-only URI mode and query-only pragma |
| **MySQL Protection** | Dedicated SELECT-only database user |
| **Execution Deadline** | SQLite progress-handler execution control |
| **Result Limitation** | Maximum 200 returned rows |
| **Rate Limiting** | Upstash Redis quota controls |
| **CSV Protection** | Spreadsheet formula-injection neutralization |
| **Secret Management** | Server-side environment variables |
| **Privacy** | No persistent server-side question history |

### SQL Validation Examples

| SQL Statement | Expected Behavior |
| :--- | :--- |
| `SELECT * FROM products` | Allowed |
| `SELECT COUNT(*) FROM orders` | Allowed |
| `DELETE FROM customers` | Rejected |
| `DROP TABLE products` | Rejected |
| `UPDATE products SET price = 0` | Rejected |
| `INSERT INTO orders VALUES (...)` | Rejected |

---

## 🚀 Quickstart & Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Charan-Kadamati/QueryPilotAI.git
cd QueryPilotAI
```

### 2. Backend Setup

Open a PowerShell terminal:

```powershell
cd backend

python -m venv .venv

.venv\Scripts\Activate.ps1

pip install -r requirements.txt

Copy-Item .env.example .env

python scripts/create_database.py
```

### 3. Configure Backend Environment Variables

Generate a secure internal API key:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Configure `backend/.env` using your own values:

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

Backend development URL:

```text
http://localhost:8000
```

Swagger API documentation:

```text
http://localhost:8000/docs
```

### 4. Frontend Setup

Open a new PowerShell terminal from the project root:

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

Use the same `INTERNAL_API_KEY` in both frontend and backend configuration files.

Start the frontend:

```powershell
npm run dev
```

Open the application:

```text
http://localhost:3000
```

Dashboard:

```text
http://localhost:3000/dashboard
```

---

## 🔑 Environment Variables

Refer to the provided environment configuration templates:

- [Backend Environment Template](./backend/.env.example)
- [Frontend Environment Template](./frontend/.env.example)

| Variable | Application | Description |
| :--- | :--- | :--- |
| `BACKEND_URL` | Frontend | Backend service URL |
| `INTERNAL_API_KEY` | Both | Shared internal authentication secret |
| `APP_ENV` | Backend | Application environment |
| `DATABASE_ENGINE` | Backend | SQLite or MySQL |
| `SQLITE_DB_PATH` | Backend | SQLite database file path |
| `GEMINI_API_KEY` | Backend | Google Gemini API key |
| `GEMINI_MODEL` | Backend | Selected Gemini model |
| `UPSTASH_REDIS_REST_URL` | Backend | Redis REST endpoint |
| `UPSTASH_REDIS_REST_TOKEN` | Backend | Redis authentication token |
| `MYSQL_HOST` | Backend | Optional MySQL host |
| `MYSQL_PORT` | Backend | Optional MySQL port |
| `MYSQL_DATABASE` | Backend | MySQL database name |
| `MYSQL_USER` | Backend | Read-only MySQL user |
| `MYSQL_PASSWORD` | Backend | MySQL user password |

> Never commit actual API keys, database passwords, Redis tokens, or `.env` files to GitHub.

---

## 🗄️ Optional MySQL Workbench Integration

QueryPilot AI also supports local MySQL databases.

1. Open MySQL Workbench.
2. Execute [mysql_schema.sql](./database/mysql_schema.sql).
3. Execute [mysql_seed.sql](./database/mysql_seed.sql).
4. Configure the read-only user using [mysql_readonly_setup.sql](./database/mysql_readonly_setup.sql).
5. Update the backend environment variables.

```env
DATABASE_ENGINE=mysql
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DATABASE=querypilot
MYSQL_USER=querypilot_ro
MYSQL_PASSWORD=your_readonly_password
```

Restart the FastAPI backend after updating the configuration.

The application supports dialect-aware SQL generation for SQLite and MySQL.

---

## 🌐 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Application metadata |
| `GET` | `/health` | Backend health check |
| `GET` | `/ready` | Database and configuration readiness |
| `GET` | `/api/schema` | Database schema and relationships |
| `GET` | `/api/examples` | Curated natural language questions |
| `GET` | `/api/usage` | AI usage and quota information |
| `POST` | `/api/generate` | Natural language to SQL generation |
| `POST` | `/api/validate` | SQL AST validation |
| `POST` | `/api/execute` | Read-only SQL execution |
| `POST` | `/api/explain` | Plain-English SQL explanation |
| `POST` | `/api/summarize` | AI-generated result summary |

Protected endpoints require the internal API authentication header.

---

## 🧪 Testing & Evaluation

The project includes backend unit tests, SQL security tests, a 20-question benchmark suite, and frontend validation checks.

### Backend Testing

```powershell
cd backend

pip install -r requirements-dev.txt

pytest -v
```

### Optional Live Gemini Integration Test

```powershell
$env:RUN_LIVE_GEMINI_TESTS="1"
$env:GEMINI_API_KEY="your_api_key"

pytest -v -k test_live_gemini_end_to_end
```

This test consumes a Gemini API request.

### Frontend Validation

```powershell
cd frontend

npm run typecheck
npm run lint
npm run build

node --test tests/csv-and-chart.test.mjs
```

### Evaluation Coverage

| Test Category | Evaluation Scope |
| :--- | :--- |
| **SQL Generation** | Natural language query benchmark |
| **SQL Security** | AST validation and unsafe statement rejection |
| **Database Execution** | Read-only query execution |
| **API Integration** | Request and response handling |
| **LLM Integration** | Optional live Gemini API test |
| **CSV Processing** | Parsing and export behavior |
| **Visualization** | Chart selection and formatting |
| **Frontend Quality** | Type checking, linting, production build |

Benchmark accuracy should be reported only after executing the evaluation suite.

---

## ☁️ Vercel Deployment

QueryPilot AI is designed for cloud deployment using Next.js, FastAPI, a bundled read-only SQLite database, and external AI APIs.

```mermaid
flowchart TD
    USER["🌍 Web Browser"] --> VERCEL["Vercel Deployment"]

    subgraph Application["QueryPilot AI"]
        VERCEL --> FRONTEND["Next.js Frontend"]
        FRONTEND --> BFF["Next.js BFF Routes"]
        BFF --> BACKEND["FastAPI Backend"]
        BACKEND --> DB[("Bundled SQLite Database")]
    end

    BACKEND --> AI["Google Gemini API"]
    BACKEND --> REDIS["Upstash Redis"]
```

### Deployment Checklist

- Push the complete project to GitHub.
- Configure the Vercel service routing.
- Configure frontend and backend environment variables.
- Set the shared internal API key.
- Configure Gemini and Redis credentials.
- Deploy the application.
- Verify backend health and readiness.
- Test natural language SQL generation.
- Test SQL execution and result visualization.

Refer to [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md) for deployment configuration.

The repository supports a bundled SQLite database to avoid requiring a separately hosted relational database for the portfolio demo.

Hosting and AI usage remain subject to provider plan limits and availability.

---

## 📁 Repository Structure

```text
QueryPilotAI/
│
├── frontend/                       # Next.js frontend
│   ├── app/                        # App Router and API routes
│   ├── lib/                        # Backend integration utilities
│   ├── tests/                      # Frontend tests
│   └── .env.example                # Environment template
│
├── backend/                        # FastAPI backend
│   ├── app.py                      # Backend entry point
│   ├── data/
│   │   └── querypilot.db            # SQLite database
│   ├── scripts/
│   │   └── create_database.py       # Database initialization
│   ├── requirements.txt            # Runtime dependencies
│   ├── requirements-dev.txt        # Development dependencies
│   └── .env.example                # Environment template
│
├── database/                       # MySQL database scripts
│   ├── mysql_schema.sql
│   ├── mysql_seed.sql
│   └── mysql_readonly_setup.sql
│
├── docs/
│   └── screenshots/                # Application screenshots
│
├── ARCHITECTURE.md                  # Architecture documentation
├── VERCEL_DEPLOYMENT.md             # Deployment instructions
├── vercel.json                     # Vercel configuration
└── README.md                       # Project documentation
```

---

## ⚠️ Known Limitations

- The default database contains synthetic e-commerce data.
- SQL execution is restricted to read-only operations.
- Query results are limited to 200 rows.
- SQLite query execution has a configured three-second deadline.
- AI features depend on provider availability and quota limits.
- Local LLM endpoints require a compatible network environment.
- CSV datasets are limited to 512 KB and 2,000 records.
- The default public AI quota is 20 requests per day.
- Vercel Hobby hosting is intended for eligible personal and non-commercial projects.

The manual SQL playground remains available when AI generation quotas are exhausted, subject to application availability.

---

## 🎯 Real-World Applications

| Domain | Application |
| :--- | :--- |
| **Business Intelligence** | Natural language reporting and KPI exploration |
| **E-Commerce** | Revenue, customer, product, and order analytics |
| **Product Management** | Data-driven product performance analysis |
| **Education** | Interactive SQL learning and database exploration |
| **Data Analytics** | Rapid exploratory analysis and visualization |
| **Operations** | Self-service reporting for non-technical teams |

---

## 🔮 Future Enhancements

- Retrieval-Augmented Generation for large database schemas.
- Support for additional database engines.
- Expanded SQL generation evaluation benchmarks.
- Query performance optimization suggestions.
- Advanced dashboard customization.
- Multi-dataset analytics.
- Enhanced conversational memory.
- Role-based access control.
- Additional data export formats.

These are proposed enhancements rather than currently implemented features.

---

## 👤 Author

**Charan Kadamati**

B.Tech — Computer Science and Engineering  
Artificial Intelligence & Machine Learning

SRM University, Chennai

[![GitHub](https://img.shields.io/badge/GitHub-Charan--Kadamati-black?style=for-the-badge&logo=github)](https://github.com/Charan-Kadamati)

---

## 🙏 Acknowledgments

- Google Gemini — Generative AI capabilities.
- SQLGlot — SQL parsing and AST validation.
- FastAPI — Backend REST API framework.
- Next.js — Full-stack React framework.
- Recharts — Interactive data visualization.
- Upstash — Redis infrastructure.
- Vercel — Cloud deployment platform.

---

<div align="center">

### ⭐ If you find this project useful, consider starring the repository!

**QueryPilot AI — Making database intelligence accessible through natural language.**

Built with Generative AI, secure database engineering, and modern full-stack technologies.

</div>
