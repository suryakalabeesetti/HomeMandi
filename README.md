# Home Mandi

A full-stack restaurant ordering platform demo: customer ordering, a restaurant owner dashboard,
a Home Mandi admin dashboard, and a reusable "Royal Dining - Smart Return" steel thali deposit system,
all backed by a real FastAPI + SQLAlchemy backend and a SQL database (SQLite by default, PostgreSQL-ready).

All restaurants, menus, ratings and reviews in this build are **fictional demo data** created to showcase
the platform to prospective restaurant partners. Payments go through a **simulated demo payment provider**
- no real money is transferred, and no real card/UPI details are ever collected.

---

## 1. Prerequisites

- Python 3.11+ (3.13 tested)
- Node.js 18+ and npm
- A database: SQLite works automatically with zero config for local dev; a free
  [Supabase](https://supabase.com) PostgreSQL project is recommended before a public demo
  (section 3a) - a local PostgreSQL 14+ install also works (section 3)

## 2. Project Structure

```
home-mandi/
├── backend/            FastAPI app, SQLAlchemy models, routes
│   ├── seed.py              Idempotent demo-data seeding (--reset for a full wipe)
│   ├── verify_database.py   Connection/readiness check (never prints credentials)
│   ├── render.yaml          Render deployment blueprint
│   └── requirements.txt
├── frontend/            React + Vite customer / restaurant / admin apps
│   └── vercel.json          SPA routing config for Vercel
├── .env.example         Backend environment variable template
└── README.md
```

## 3. PostgreSQL Configuration (optional, local Postgres)

By default the backend uses a local SQLite file (`backend/homemandi.db`) - nothing to configure, it
just works. To use a local PostgreSQL instead of Supabase:

1. Create a database and user, e.g.:
   ```sql
   CREATE DATABASE homemandi;
   CREATE USER homemandi WITH PASSWORD 'homemandi';
   GRANT ALL PRIVILEGES ON DATABASE homemandi TO homemandi;
   ```
2. Set `DATABASE_URL` in `backend/.env` (see step 4) to:
   ```
   DATABASE_URL=postgresql://homemandi:homemandi@localhost:5432/homemandi
   ```

## 3a. Supabase PostgreSQL Configuration (recommended for a public demo)

Home Mandi talks to Supabase the same way it talks to any PostgreSQL database - through
SQLAlchemy and a plain `DATABASE_URL`. **No Supabase SDK, anon key, or service-role key is
needed** - the backend never calls the Supabase REST/Auth API, only the Postgres connection
itself, so the only credential required is the database connection string.

**Where to find it:**

1. Open your project at [supabase.com/dashboard](https://supabase.com/dashboard).
2. Go to **Project Settings -> Database**.
3. Under **Connection string**, select the **Session pooler** tab (not "Direct connection" and
   not "Transaction pooler") - the session pooler is IPv4-compatible and behaves like a normal
   Postgres connection, which SQLAlchemy needs for things like prepared statements.
4. Copy the URI. It looks like:
   ```
   postgresql://postgres.xxxxxxxxxxxx:[YOUR-PASSWORD]@aws-0-<region>.pooler.supabase.com:5432/postgres
   ```
5. Replace `[YOUR-PASSWORD]` with your actual database password (set when the project was
   created, or reset it under **Database -> Database Password**).

**Configure it securely:**

1. `cp .env.example backend/.env` (if you haven't already).
2. Open `backend/.env` and set:
   ```
   DATABASE_URL=postgresql://postgres.xxxxxxxxxxxx:your-real-password@aws-0-<region>.pooler.supabase.com:5432/postgres
   ENVIRONMENT=development
   ```
3. **Never** paste this URL into a terminal command, a commit, a log, or this chat - `backend/.env`
   is already excluded from Git (see `.gitignore`), and that's the only place it should live.
4. Set `ENVIRONMENT=production` only once you deploy publicly (see section 14) - at that point the
   app refuses to start unless `DATABASE_URL` is a real PostgreSQL URL and `SECRET_KEY` has been
   changed from its default, so a misconfigured deploy fails loudly instead of silently using
   SQLite or a throwaway JWT secret.

**Create the tables and seed demo data:**

```bash
cd backend
source venv/bin/activate        # Windows: venv\Scripts\activate
python -c "from app.database import Base, engine; from app import models; Base.metadata.create_all(bind=engine)"
python seed.py
python verify_database.py
```

(The backend also runs `Base.metadata.create_all` itself on every startup, so the explicit
`create_all` line above isn't strictly required once you've started the server at least once -
it's shown for clarity and for running it ahead of time in automation.)

**Lock down Supabase's public REST API (recommended, one-time):**

Every Supabase project exposes an auto-generated PostgREST API alongside the raw Postgres
connection. This app never uses that API - it only ever connects via `DATABASE_URL` - but the
REST endpoints are still reachable by anyone with the project's anon/public API key unless
Row Level Security (RLS) is enabled per table. Run `backend/supabase_rls_lockdown.sql` once in
the Supabase dashboard's **SQL Editor** to enable RLS with no policies on every app table, which
makes them unreadable/unwritable through the REST API while leaving this backend's direct
Postgres connection completely unaffected.

## 4. Environment Setup

```bash
cp .env.example backend/.env
cp frontend/.env.example frontend/.env
```

Edit `backend/.env` if you want to use PostgreSQL or change the JWT secret. The defaults work out of
the box for a local demo.

## 5. Backend Installation

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 6. Frontend Installation

```bash
cd frontend
npm install
```

## 7. Database Initialization & Seed Data

The seed script populates the demo restaurants/menus/admin/customer/coupons. **By default it is
non-destructive and safe to re-run any number of times** - it checks what already exists (by
email/code/slug) and only adds what's missing, against whichever database `DATABASE_URL` points
at (SQLite or Supabase/PostgreSQL).

```bash
cd backend
source venv/bin/activate        # Windows: venv\Scripts\activate
python seed.py
```

To wipe everything and start completely fresh instead, pass `--reset` - this drops and recreates
every table, so it asks for a typed `RESET` confirmation, and it's blocked outright when
`ENVIRONMENT=production` (never run it against a live/shared database):

```bash
python seed.py --reset
```

If you have an **existing SQLite** install from before the Restaurant Partner Portal was added and
don't want to use `seed.py --reset`, run the one-off idempotent migration instead (SQLite only -
not needed for a fresh Supabase database, since `create_all` already creates every current column
and table there):

```bash
python migrate_restaurant_partner.py
```

**Verify the database connection** (confirms you're actually talking to Supabase, not a leftover
SQLite file, and that read/write both work) - credentials are never printed:

```bash
python verify_database.py
```

## 8. Running the Backend

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

- API root: http://localhost:8000
- Interactive Swagger docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

If port 8000 is already used by something else on your machine, run on another port
(`--port 8001`) and update `frontend/.env`'s `VITE_API_URL` to match.

## 9. Running the Frontend

```bash
cd frontend
npm run dev
```

Open http://localhost:5173

## 10. Demo Credentials

| Role | Email | Password |
|---|---|---|
| Customer | `customer@homemandi.demo` | `Customer@123` |
| Admin | `admin@homemandi.demo` | `Admin@123` |
| Royal Mandi House (owner) | `owner.royalmandi@homemandi.demo` | `Owner@123` |
| Arabian Nights Mandi (owner) | `owner.arabiannights@homemandi.demo` | `Owner@123` |
| Mandi Mahal (owner) | `owner.mandimahal@homemandi.demo` | `Owner@123` |
| Desert Spice Mandi (owner) | `owner.desertspice@homemandi.demo` | `Owner@123` |
| Sultan's Mandi Court (owner) | `owner.sultansmandi@homemandi.demo` | `Owner@123` |
| Old City Mandi Junction (owner) | `owner.oldcitymandi@homemandi.demo` | `Owner@123` |
| Al Noor Mandi (owner) | `owner.alnoormandi@homemandi.demo` | `Owner@123` |

All restaurant owner passwords are `Owner@123`. You can also register a brand-new customer account from
the site, or apply as a brand-new restaurant partner at `/restaurant/register` (that application starts
`pending` and needs an admin approval at `/admin/restaurants` before its dashboard unlocks - it is
**not** pre-approved, unlike the 11 seeded demo restaurants above).

## 11. Main Application Routes

**Customer** (http://localhost:5173)
`/`, `/restaurants`, `/restaurants/:id`, `/cart`, `/checkout`, `/orders`, `/orders/:id`, `/profile`,
`/addresses`, `/returns`, `/offers`, `/about`, `/contact`, `/login`, `/register`

**Restaurant owner / partner**
`/restaurant/register` (apply to become a partner), `/restaurant/login`,
`/restaurant/application-status` (pending/needs-info/rejected status, resubmission, onboarding
checklist), `/restaurant/dashboard`, `/restaurant/orders`, `/restaurant/menu`, `/restaurant/offers`,
`/restaurant/reviews`, `/restaurant/earnings`, `/restaurant/returns`, `/restaurant/profile`

**Admin**
`/admin/login`, `/admin/dashboard`, `/admin/restaurants` (review/approve/reject/request-info/
suspend/reactivate applications), `/admin/customers`, `/admin/orders`, `/admin/payments`,
`/admin/returns`, `/admin/coupons`, `/admin/support`, `/admin/audit-log`, `/admin/settings`

## 11a. Restaurant Partner Portal

A real restaurant now goes through a genuine application-and-review flow instead of being created
pre-approved by an admin:

1. **Apply** at `/restaurant/register` - owner account + restaurant + FSSAI/business-registration/bank
   details are all submitted together and stored on the `restaurants` row (`status=pending`). The
   owner can log in immediately to check their status, but the dashboard stays locked until approved.
2. **Admin review** at `/admin/restaurants` - approve, reject (with a reason), request more info, or
   later suspend/reactivate an already-approved restaurant. Every action is written to the
   `admin_audit_logs` table and visible at `/admin/audit-log`.
3. **Resubmission** - a rejected or needs-info application can be edited and resubmitted by the owner
   at `/restaurant/application-status`, which puts it back to `pending`.
4. **Onboarding** - once approved, the owner must acknowledge the commission structure and the steel
   thali deposit policy before the dashboard unlocks (`onboarding_completed`).
5. **Sensitive fields** (bank account, FSSAI number, business registration number, ID proof) are only
   ever returned to the owning restaurant owner and to admins - the public restaurant API (`RestaurantOut`)
   and customer-facing pages never include them.
6. **Restaurant-level offers** (`/restaurant/offers`) are separate from admin-controlled platform
   coupons; at checkout an offer always takes precedence over a coupon if a customer could use either.
7. **Reviews** (`/restaurant/reviews`) can only be left by a customer against their own delivered order;
   an owner can post one public reply but can never edit or delete the customer's rating/comment.
8. **Price changes never retroactively affect placed orders** - every `OrderItem` stores the price at
   the moment of purchase (`price_snapshot`), and a menu price change is recorded in
   `menu_price_history` without altering any existing order.
9. **Payments are verified, read-only records** for restaurant owners (`/restaurant/earnings`, with a
   CSV export) - never editable, and delivery fees / refundable steel thali deposits are always kept
   out of the "food revenue" figures reported to the restaurant.

## 12. API Documentation

Full interactive Swagger UI is auto-generated by FastAPI at **http://localhost:8000/docs** once the
backend is running (ReDoc alternative at `/redoc`).

## 13. Payment Simulation - Limitations

- Payments are processed by a mock provider (`backend/app/services/payment_provider.py`) that always
  marks UPI / card / demo-online charges as `successful` and COD as `pending` until delivery.
- No real card, UPI or bank details are ever requested, transmitted or stored.
- Refunds (order cancellations, rejected orders, steel thali deposit refunds) are recorded as `Refund`
  rows with a simulated transaction ID - no real money moves.
- All payment/refund database models and API shapes mirror what a real gateway integration would need.

## 14. Future Real Payment Gateway Integration

To connect a real provider (Razorpay, Stripe, PayU, etc.):

1. Implement the two functions in `backend/app/services/payment_provider.py` (`charge`, `refund`)
   against the provider's SDK/API, keeping the same return shape.
2. Add webhook endpoints to verify payment confirmation server-side (never trust client callbacks alone).
3. Store the provider's real secret keys in `backend/.env`, never in frontend code.
4. The rest of the application (orders, commission, earnings, refunds) needs no further changes.

## 15. Steel Thali Return Workflow ("Royal Dining - Smart Return")

1. **Issued** - a container record is created automatically at checkout when "steel thali" is selected,
   with a deposit calculated from the platform's configurable per-container rate.
2. **Return Requested** - the customer requests a return from `/returns` against an issued container.
3. **Pickup Scheduled / Collected** - the restaurant (or admin) schedules and marks the pickup collected.
4. **Verified** - the restaurant/admin records verified-good / damaged / missing quantities; the
   refundable amount is computed from verified-good quantity only.
5. **Refunded** - the restaurant or admin approves the refund, which creates a `Refund` record via the
   simulated payment provider and updates the container status.

Steel thali deposits are tracked completely separately from order subtotal/commission at every step, so
they are never counted as platform or restaurant revenue.

## 16. Known Limitations / Simplified Areas

- **Payments & refunds** are simulated (see section 13) - this is by design for the demo.
- **Image uploads**: menu/restaurant images are set via URL rather than file upload, to avoid needing
  object storage for the demo. Any direct image URL works.
- **Notifications** are in-app/database-backed only (no email/SMS), per the spec's MVP scope.
- **Order status updates** use simple polling (every 10s) on the order tracking page rather than
  WebSockets, to keep the stack lightweight.
- **Single login session**: the browser holds one active Home Mandi session (customer, restaurant or
  admin) at a time; use separate browser profiles/incognito windows to be logged into more than one
  portal simultaneously for a demo.

## 17. Deploying to Production (GitHub + Render + Vercel + Supabase)

This section prepares the app for deployment - it does not deploy it automatically. Steps:

**A. Supabase (database - do this first, see section 3a)**

Create your Supabase project, get the Session pooler `DATABASE_URL`, and run `seed.py` +
`verify_database.py` against it locally (section 3a/7) before deploying anything, so you know the
database side already works.

**B. GitHub**

```bash
git init
git add .
git commit -m "Home Mandi - ready for deployment"
git remote add origin <your-repo-url>
git push -u origin main
```

`backend/.env`, `frontend/.env`, `backend/venv/`, `backend/*.db`, and `frontend/node_modules/` are
all already excluded via `.gitignore` - double-check `git status` before pushing that nothing
sensitive is staged.

**C. Render (FastAPI backend)**

1. New Web Service -> connect your GitHub repo -> root directory `backend`.
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   (a `backend/render.yaml` blueprint with these values is already included.)
4. Set environment variables in the Render dashboard (never in the repo):
   - `ENVIRONMENT=production`
   - `DATABASE_URL` = your Supabase session-pooler connection string
   - `SECRET_KEY` = a long random value (e.g. `python -c "import secrets; print(secrets.token_urlsafe(48))"`)
   - `FRONTEND_ORIGIN` = your Vercel URL once you have it (comma-separate multiple origins)
5. Deploy, then run `GET https://your-render-url/api/health` to confirm it's up.

**D. Vercel (React frontend)**

1. New Project -> import the repo -> root directory `frontend`.
2. Build command `npm run build`, output directory `dist` (Vercel auto-detects Vite).
3. Set environment variable `VITE_API_URL` = your Render backend URL.
4. `frontend/vercel.json` is already included so client-side routes (e.g. `/restaurants/3`,
   `/restaurant/dashboard`) resolve correctly on refresh instead of 404ing.
5. Deploy, then go back to Render and set `FRONTEND_ORIGIN` to this Vercel URL so CORS allows it.

**E. Final check**

Visit the Vercel URL and walk through the section 13 end-to-end test scenario once against the
real deployed stack (register a restaurant, approve it, place an order, etc.).

---

Built as a functional MVP foundation: all core order, payment, commission and steel thali workflows are
wired end-to-end against the real backend and database - verified via automated API tests covering the
full customer → restaurant → admin → thali-return lifecycle.
