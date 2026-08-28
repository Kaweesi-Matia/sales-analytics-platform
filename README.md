# 📊 Sales Analytics Platform

A full-stack business intelligence app: upload a CSV of sales data, and get
an interactive dashboard with revenue/profit trends, top products, top
regions, and customer analysis.

- **Frontend:** React + Vite + Tailwind + Recharts
- **Backend:** FastAPI + SQLAlchemy + Pandas + JWT auth
- **Database:** PostgreSQL



---

## Part 0 — What you're about to install

| Tool | What it's for |
|---|---|
| Python 3.11+ | Runs the FastAPI backend |
| PostgreSQL | The database that stores your sales data |
| Node.js 18+ | Runs the React frontend |
| VS Code extensions: **Python** and **ES7+ React snippets** | Nice-to-have, not required |

If you'd rather skip installing PostgreSQL/Python directly and use Docker
instead, jump to **Part 5**. Otherwise, keep going — the manual path below
is the best way to actually learn what's happening.

---

## Part 1 — Install the tools

### 1. Python
Download from https://www.python.org/downloads/ (get 3.11 or newer).
**Windows users:** during install, tick the box **"Add Python to PATH"** —
this is the #1 thing beginners forget.

Check it worked — open a terminal (in VS Code: `Terminal` → `New Terminal`)
and run:
```bash
python3 --version
```
You should see something like `Python 3.11.x`. (On Windows it might just
be `python --version`.)

### 2. PostgreSQL
Download from https://www.postgresql.org/download/. During setup it will
ask you to set a **password for the `postgres` superuser** — remember it,
you'll need it once.

It also installs **pgAdmin**, a visual tool for looking at your database.
You won't strictly need it (we'll use the terminal), but it's nice to have
if you want to *see* your tables later.

### 3. Node.js
Download the **LTS** version from https://nodejs.org. Check it worked:
```bash
node --version
npm --version
```

---

## Part 2 — Open the project in VS Code

1. Unzip the folder you downloaded.
2. In VS Code: `File` → `Open Folder` → select `sales-analytics-platform`.
3. You'll see two main folders: `backend/` and `frontend/`.

---

## Part 3 — Set up the database

We need to create an empty PostgreSQL database for the app to use. Open a
terminal and connect to Postgres using the `psql` command-line tool that
was installed alongside it:

```bash
psql -U postgres
```

It will ask for the password you set during install. Once you're in
(prompt changes to `postgres=#`), run these three SQL commands **one at a
time** (they create a dedicated user and database instead of using the
`postgres` superuser for everything — a good habit):

```sql
CREATE USER sales_user WITH PASSWORD 'sales_password';
CREATE DATABASE sales_analytics OWNER sales_user;
GRANT ALL PRIVILEGES ON DATABASE sales_analytics TO sales_user;
```

Then exit:
```sql
\q
```

That's it — you don't need to create any tables by hand. The backend does
that for you automatically the first time it runs (using SQLAlchemy).

> **What just happened, in plain English:** a PostgreSQL *server* can host
> many databases. We made a new one called `sales_analytics`, and a new
> login (`sales_user`) that's allowed to read/write it. The backend will
> connect using that login.

---

## Part 4 — Run the backend (FastAPI)

Open a terminal **inside `backend/`**:
```bash
cd backend
```

### 1. Create a virtual environment
This is a private, isolated copy of Python just for this project, so its
packages don't clash with anything else on your machine.
```bash
python3 -m venv venv
```

Activate it:
- **Mac/Linux:** `source venv/bin/activate`
- **Windows (cmd):** `venv\Scripts\activate.bat`
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`

Your terminal prompt should now start with `(venv)`. **Every time you open
a new terminal to work on the backend, activate it again first.**

### 2. Install dependencies
```bash
pip install -r requirements.txt
```
This reads `requirements.txt` and installs FastAPI, SQLAlchemy, Pandas,
etc. into your `venv`.

### 3. Create your `.env` file
Copy the example file:
```bash
cp .env.example .env
```
(Windows cmd: `copy .env.example .env`)

Open `.env` in VS Code. If you used the exact database name/user/password
from Part 3, you can leave `DATABASE_URL` as-is. Change `SECRET_KEY` to
any random long string (this signs your login tokens).

### 4. Run the server
```bash
uvicorn app.main:app --reload
```
- `app.main:app` means "the `app` object inside `app/main.py`".
- `--reload` restarts the server automatically whenever you save a file.

You should see `Application startup complete`. It also just created all
your database tables (users, products, regions, customers, sales).

### 5. Check it's alive
Open http://localhost:8000/docs in your browser. This is FastAPI's
**auto-generated API documentation** — you can try every endpoint here
without writing any frontend code. Try `GET /health`.

Leave this terminal running. Open a **new terminal** for the frontend.

---

## Part 5 — Run the frontend (React)

In a new terminal:
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. You should see a login page.

---

## Part 6 — Use the app

1. Click **Register**. The **first account you create automatically
   becomes an admin** — after that, everyone else is a normal user.
2. Log in, then go to **Upload Data**.
3. Upload `backend/sample_data/sample_sales.csv` (included in this
   project) to see the dashboard populate with real numbers.
4. Go to **Dashboard** — you'll see revenue/profit trends, top products,
   top regions, and top customers, all computed live from the database.
5. Try the date/product/region filters, and the **Export CSV** button.

### CSV format for your own data
Your CSV needs these exact column headers:
```
date,product_name,category,region,customer_name,customer_email,quantity,unit_price,cost_price
```
- `date` as `YYYY-MM-DD`
- `unit_price` = what you sold it for, `cost_price` = what it cost you
  (this is what lets the app calculate profit, not just revenue)

Bad rows (missing values, negative numbers, unparseable dates) are
skipped and reported back to you instead of crashing the import — that's
the "data validation" part of the project.

---

## Part 7 (optional) — Run everything with Docker instead

If you have Docker Desktop installed, you can skip Parts 1, 3, 4, and 5
entirely:
```bash
docker compose up --build
```
This builds and starts Postgres, the backend, and the frontend together.
Same URLs as above (`localhost:5173` and `localhost:8000/docs`).

---

## How the pieces fit together (for your interview explanation)

1. **React (frontend)** collects filters from the UI and calls the
   FastAPI backend over HTTP using `axios`, sending your JWT token in the
   `Authorization` header.
2. **FastAPI (backend)** validates the token, then either:
   - runs a **Pandas** pipeline to clean and validate an uploaded CSV
     before inserting it (see `backend/app/services/csv_processor.py`), or
   - runs **SQL aggregation queries** via SQLAlchemy (`GROUP BY`, `SUM`,
     `date_trunc`, joins across `sales`, `products`, `regions`,
     `customers`) to compute dashboard numbers (see
     `backend/app/services/analytics.py`).
3. **PostgreSQL** stores the normalized data: one table per entity
   (`users`, `products`, `regions`, `customers`, `sales`), connected by
   foreign keys.
4. **Recharts** turns the JSON the backend returns into the line/bar/pie
   charts you see.

## Project structure
```
sales-analytics-platform/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + startup
│   │   ├── core/                # config, JWT/password hashing
│   │   ├── db/database.py       # SQLAlchemy engine/session
│   │   ├── models/               # User, Product, Region, Customer, Sale
│   │   ├── schemas/              # Pydantic request/response shapes
│   │   ├── api/routes/           # auth, upload, dashboard, admin endpoints
│   │   └── services/              # csv_processor.py, analytics.py
│   ├── sample_data/sample_sales.csv
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/                # Login, Register, Dashboard, Upload
│   │   ├── components/           # Navbar, charts, filters
│   │   ├── context/AuthContext.jsx
│   │   └── api/client.js
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Troubleshooting

- **`uvicorn: command not found`** — your virtual environment isn't
  activated. Re-run the `source venv/bin/activate` (or Windows
  equivalent) step.
- **Backend can't connect to the database** — double check the
  `DATABASE_URL` in `.env` matches the user/password/database name you
  created in Part 3, and that PostgreSQL is actually running.
- **CORS error in the browser console** — make sure `FRONTEND_ORIGIN` in
  `.env` matches the URL your React app is actually running on
  (`http://localhost:5173` by default).
- **`psql: command not found`** — on Windows, you may need to add
  PostgreSQL's  `bin` folder to your PATH, or use the "SQL Shell (psql)"
  app that comes with the installer instead of a regular terminal.
