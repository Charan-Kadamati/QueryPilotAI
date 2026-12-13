# QueryPilot AI — Vercel Deployment Guide

QueryPilot AI supports **Vercel Services** (in Beta on all Vercel plans), deploying both the Next.js `frontend` and FastAPI `backend` from the repository root (`vercel.json`) as **one Vercel project** with private service bindings (`BACKEND_URL`) and shared environment variables. (You can alternatively deploy `backend/` and `frontend/` as two separate Vercel projects.)

---

## 0. Recommended: Single-Project Deployment with Vercel Services (Beta)

Root [vercel.json](./vercel.json) defines two services:
- **`frontend`** (`root: "frontend"`, `framework: "nextjs"`): Public ingress (`/(.*)`), including all `/api/*` BFF Route Handlers. Declares a service binding to `backend` injected into `BACKEND_URL` at runtime.
- **`backend`** (`root: "backend"`, `framework: "fastapi"`, `entrypoint: "app:app"`): Internal/private service (no public rewrite), bundling `data/querypilot.db` via `services.backend.functions`.

### Local Testing with `vercel dev`
```powershell
npm i -g vercel
vercel dev
```
`vercel dev` runs both services together and injects `BACKEND_URL` automatically.

### Deploying as One Vercel Project
1. In the **Vercel Dashboard**, click **Add New → Project** and import your GitHub repository (`Charan-Kadamati/QueryPilotAI`).
2. Leave **Root Directory** at the repository root (`.`). Vercel reads `/vercel.json`.
3. Add **Environment Variables** in the project (do **not** set `BACKEND_URL` manually—Vercel injects it from the service binding):
   - **Required:**
     - `INTERNAL_API_KEY=<64_char_hex_secret>`
     - `APP_ENV=production`
     - `ENABLE_DOCS=false`
     - `DATABASE_ENGINE=sqlite`
     - `SQLITE_DB_PATH=data/querypilot.db`
   - **Recommended (for default server Gemini):**
     - `GEMINI_API_KEY=<your_free_tier_gemini_key>`
     - `GEMINI_MODEL=gemini-2.5-flash`
   - **Optional (persistent SQL rate limiting across serverless instances):**
     - `UPSTASH_REDIS_REST_URL=<your_upstash_rest_url>`
     - `UPSTASH_REDIS_REST_TOKEN=<your_upstash_rest_token>`
4. Click **Deploy** (or **Redeploy** after saving environment variables).

---

## 1. Free-Tier Eligibility & Limitations Check

Before deploying, verify account eligibility for each free service:

| Service | Plan | Monthly Cost | Key Free-Tier Limits & Restrictions |
| :--- | :--- | :--- | :--- |
| **Vercel Hobby** | Hobby | ₹0 ($0) | Personal, non-commercial projects only; 100 GB Fast Data Transfer, 1M Serverless Function invocations, 4 hrs active CPU/month, 100 deployments/day. |
| **GitHub Free** | Free | ₹0 ($0) | Unlimited public/private repos, 2,000 CI minutes/month for public/private repos (unlimited for public repos). |
| **Upstash Redis** | Free | ₹0 ($0) | 1 free database, 250 MB storage, 500,000 commands/month, 10 GB bandwidth/month; no credit card required. |
| **Google Gemini API** | Free Tier (AI Studio) | ₹0 ($0) | Free tier available for eligible regions (unavailable in EEA/UK/CH) for `gemini-2.5-flash` / `gemini-2.5-flash-lite`; subject to RPM/RPD limits and Google free-tier data review policies. Never attach billing if you want strict ₹0 cost. |

> **Important:** If your account is in a region where Google AI Studio Free Tier is unavailable, or if your free-tier Gemini daily quota is exhausted, QueryPilot AI reports the limitation cleanly and keeps the **Manual SQL Playground** functional instead of falling back to any paid API.

---

## 2. Deployment Order (Step-by-Step)

### Step 1: Generate the SQLite Database Locally
Ensure the synthetic demonstration database exists and is committed to GitHub:
```powershell
cd backend
python scripts/create_database.py
```
Verify `backend/data/querypilot.db` exists (contains only synthetic demonstration data).

### Step 2: Create a Free-Tier Gemini API Key
1. Open [Google AI Studio](https://aistudio.google.com/).
2. Create a new API key in a free-tier project (do **not** enable Cloud Billing).
3. Recommended model: `gemini-2.5-flash` (or `gemini-2.5-flash-lite` for higher free RPM/RPD).

### Step 3: Create a Free-Tier Upstash Redis Database
1. Sign in to [Upstash Console](https://console.upstash.com/).
2. Create a **Redis** database on the **Free** plan (choose a region close to your Vercel backend region, e.g., `us-east-1` / `ap-south-1`).
3. Copy **UPSTASH_REDIS_REST_URL** and **UPSTASH_REDIS_REST_TOKEN** from the REST API section.

### Step 4: Generate a Secure `INTERNAL_API_KEY`
Run this in PowerShell to generate a cryptographically random 32-byte hex secret:
```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```
Save this value—you will enter the **exact same secret** into both the backend and frontend Vercel projects.

### Step 5 & 6: Test Locally Before Pushing
1. Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to `frontend/.env.local`.
2. Fill in `GEMINI_API_KEY`, `INTERNAL_API_KEY`, and optionally `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN`.
3. Run backend tests (`pytest -v`), frontend checks (`npm run typecheck && npm run lint && npm run build`), and test locally in the browser.

### Step 7: Push Repository to GitHub
Confirm `.env` and `.env.local` are ignored by `.gitignore`, while `backend/data/querypilot.db` and `.env.example` files are committed.
```powershell
git status
git add .
git commit -m "Implement QueryPilot AI"
git push origin main
```

---

## 3. Deploy Backend Project (`querypilot-backend`)

1. In the **Vercel Dashboard**, click **Add New → Project** and import your GitHub repository.
2. Configure **Project Settings**:
   - **Project Name:** `querypilot-backend`
   - **Root Directory:** `backend`
   - **Framework Preset:** `FastAPI`
   - **Build Command:** Default (leave empty)
   - **Output Directory:** Default (leave empty)
   - **Install Command:** Default (uses `requirements.txt`)
   - **Python Version:** `3.12` (auto-detected from `backend/.python-version`)
   - **Hosting Plan:** `Hobby`
3. Add **Environment Variables** in Vercel (`querypilot-backend` → Settings → Environment Variables):
   ```text
   APP_ENV=production
   ENABLE_DOCS=false
   DATABASE_ENGINE=sqlite
   SQLITE_DB_PATH=data/querypilot.db
   GEMINI_API_KEY=<your_free_tier_gemini_key>
   GEMINI_MODEL=gemini-2.5-flash
   INTERNAL_API_KEY=<same_64_char_hex_secret>
   UPSTASH_REDIS_REST_URL=<your_upstash_rest_url>
   UPSTASH_REDIS_REST_TOKEN=<your_upstash_rest_token>
   MAX_QUERY_ROWS=200
   MAX_QUESTION_LENGTH=1000
   AI_RATE_LIMIT_REQUESTS=3
   AI_RATE_LIMIT_WINDOW_SECONDS=60
   DAILY_AI_REQUEST_LIMIT=20
   SQL_RATE_LIMIT_REQUESTS=10
   SQL_RATE_LIMIT_WINDOW_SECONDS=60
   ```
   > **Note:** Do **not** configure any `MYSQL_*` variables for Vercel production. `backend/vercel.json` automatically includes `data/querypilot.db` in the function bundle via `functions.app.py.includeFiles`.
4. **Deployment Protection Check:**
   - Under `querypilot-backend` → **Settings → Deployment Protection**, ensure **Vercel Authentication** is disabled (or Protection Bypass is configured) for production so server-to-server requests from your frontend BFF reach `/api/*` while remaining protected by `X-Internal-API-Key`.
5. Click **Deploy**.

### Step 9: Verify Backend Health & Readiness
After deployment completes, note the assigned URL (e.g., `https://querypilot-backend.vercel.app`) and test:
```powershell
curl.exe https://querypilot-backend.vercel.app/health
curl.exe https://querypilot-backend.vercel.app/ready
```
Confirm `/health` returns `{"status":"healthy",...}` and `/ready` returns `"database_ready": true`, `"ai_configured": true`, and `"rate_limiter_configured": true` (without exposing any secrets).

---

## 4. Deploy Frontend Project (`querypilot-ai`)

1. In the **Vercel Dashboard**, click **Add New → Project** and import the **same** GitHub repository a second time.
2. Configure **Project Settings**:
   - **Project Name:** `querypilot-ai`
   - **Root Directory:** `frontend`
   - **Framework Preset:** `Next.js`
   - **Build Command:** Default (`next build`)
   - **Output Directory:** Default (`.next`)
   - **Hosting Plan:** `Hobby`
3. Add **Environment Variables** in Vercel (`querypilot-ai` → Settings → Environment Variables):
   ```text
   BACKEND_URL=https://querypilot-backend.vercel.app
   INTERNAL_API_KEY=<exact_same_64_char_hex_secret>
   ```
   > Never use `NEXT_PUBLIC_` for `INTERNAL_API_KEY` or `BACKEND_URL`.
4. Click **Deploy**.

---

## 5. Post-Deployment Verification

Open your public URL (`https://querypilot-ai.vercel.app`) and verify:
1. Landing page loads cleanly and **Run Live Query** in Interactive Preview returns real SQLite rows & chart.
2. `/dashboard` loads the 5 e-commerce tables in the Schema Explorer (`Engine: SQLITE`).
3. Clicking an example question calls `/api/generate` → returns validated SQL + explanation → **Execute SQL** returns real rows, execution time, and chart.
4. Manual SQL Playground executes validated `SELECT` queries without consuming daily AI quota.
5. Unsafe SQL (e.g., `DROP TABLE customers;`) is rejected with a clear validation message.
