# CareFlow — Hospital Management System (HMS)

A production-oriented, role-based Hospital Management System built with **Flask**, **PostgreSQL**, **Redis**, **Celery**, and **Vue 3 + TypeScript**.

---

## 1. The Problem & Platform Overview

**CareFlow** is a full-stack hospital management platform serving three role-based portals:
- **Admin:** Manages doctors, patients, departments, and hospital-wide appointment metrics.
- **Doctor:** Configures 7-day availability windows, manages upcoming appointments, and records diagnoses, prescriptions, and follow-up visits.
- **Patient:** Browses departments and doctors, books/reschedules/cancels appointments, views treatment history, and exports records as CSV.

Basic clinic scheduling apps break down under real-world conditions:
- **Double-booking race conditions:** Two patients requesting the same doctor slot simultaneously can both pass an application-level `SELECT` check before either `INSERT` commits.
- **Unbounded & unvalidated endpoints:** Without schema validation, pagination, rate limiting, and object-level authorization (IDOR checks), APIs are fragile and exposed.
- **Synchronous bottlenecks & duplicate notifications:** Generating monthly doctor reports, exporting CSVs, and sending daily patient reminders inline blocks HTTP workers, while naive retries can send duplicate emails.

CareFlow solves these with **PostgreSQL partial unique slot constraints**, **RBAC + object-level authorization**, **versioned & validated REST APIs (`/api/v1`)**, **idempotent Celery background jobs with exponential-backoff retries**, and **Redis caching**.

---

## 2. Architecture Diagram

```mermaid
flowchart LR
    Client["Browser / Mobile (Vue 3 + TypeScript)"] -->|HTTP /api/v1/*| Nginx["Nginx Reverse Proxy"]
    Nginx -->|Static SPA| Client
    Nginx -->|Proxy /api/ & /health| API["Flask + Gunicorn API"]

    API -->|SQLAlchemy + Alembic| PG[("PostgreSQL 16\n(Partial Unique Index on Booked Slots)")]
    API -->|Cache & Rate Limits| Redis[("Redis 7")]
    API -->|Enqueue CSV Export| Broker[("Redis Celery Broker")]

    Beat["Celery Beat\n(Daily Reminders & Monthly Reports)"] --> Broker
    Broker --> Worker["Celery Worker\n(Retries + Idempotency Keys)"]
    Worker --> PG
    Worker --> Redis
    Worker -->|SMTP| Mail["Email Notifications"]
```

---

## 3. Setup Steps

### Option A: Docker Compose (Recommended — Full Stack)
Prerequisites: **Docker** & **Docker Compose**

```bash
cd careflow
docker compose up --build
```

Services started:
- **Frontend (Nginx):** `http://localhost:8080`
- **Backend API (Gunicorn):** `http://localhost:5000` (Health check: `GET /api/v1/health`)
- **PostgreSQL 16:** `localhost:5432`
- **Redis 7:** `localhost:6379`
- **Celery Worker & Beat:** Background reminders, monthly reports, and async CSV exports

To apply migrations and seed initial demo data inside the backend container:
```bash
docker compose exec backend flask db upgrade
docker compose exec backend python seed.py
```

---

### Option B: Local Development
Prerequisites: **Python 3.10+**, **Node.js 18+**, and **Redis** (optional; falls back cleanly if unavailable).

#### Backend
```bash
cd careflow/backend
python -m venv venv
venv\Scripts\activate          # Windows (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
flask --app app:app db upgrade # Apply Alembic migrations
python seed.py                 # Seed demo users/departments
python app.py                  # Run Flask server on http://localhost:5000
```

#### Frontend
```bash
cd careflow/frontend
npm install
npm run typecheck              # Run vue-tsc --noEmit
npm run dev                    # Run Vite dev server on http://localhost:5173
```

#### Celery Worker & Beat (Optional for local async jobs)
```bash
cd careflow/backend
celery -A app.celery worker --loglevel=info
celery -A app.celery beat --loglevel=info
```

#### Running Tests & Benchmarks
```bash
# Backend unit, integration, concurrency & permission tests
cd careflow/backend
pytest --cov=. --cov-report=term-missing
python scripts/benchmark.py

# Frontend TypeScript check, build & Playwright E2E smoke test
cd careflow/frontend
npm run typecheck && npm run build
npm run test:e2e
```

---

## 4. Roles & Default Credentials

| Role    | Username | Password   |
|---------|----------|------------|
| Admin   | admin    | admin123   |
| Doctor  | dr.smith | doctor123  |
| Patient | john     | patient123 |

---

## 5. Results (Verified Locally)

- **Backend Test Suite (`pytest --cov=.`):** **97 passed**, **79% overall coverage** (`100%` across all SQLAlchemy models, `98%` `schemas.py`, `82–87%` across core route blueprints, `88–100%` Celery tasks), covering:
  - **Every protected route** across `auth`, `admin`, `doctor`, `patient`, `appointments`, and `export` for unauthenticated (`401`), wrong-role (`403`), and cross-user ownership (`403`/`404`) isolation (`backend/tests/test_permissions.py`).
  - **Cancel, reschedule & concurrency:** Multi-threaded concurrent booking (`201` vs. `409 Conflict`) plus verification that rescheduling and cancelling free slots under the partial unique index (`backend/tests/test_booking_concurrency.py`).
  - Marshmallow `422` validation, pagination metadata, `/api/v1/health`, and Celery task idempotency (`backend/tests/test_api_and_tasks.py`).
- **Frontend Build, Type-Check & E2E:**
  - `vue-tsc --noEmit` and `vite build` pass with 0 errors.
  - Playwright E2E smoke test (`frontend/e2e/smoke.spec.ts`): **1 passed (4.8s)** — verifies patient registration → `/patient` dashboard redirect on a mobile viewport (`390×844`) with zero horizontal overflow.
- **Latency & Cache Benchmark (`backend/scripts/benchmark.py`):**
  - `/api/v1/health` concurrency (200 requests, `c=20`): **`p50 = 5.21ms`**, **`p95 = 36.52ms`**, **`p99 = 69.46ms`**.
  - `GET /api/v1/patient/departments` (seeded with **10 departments, 100 doctors, 500 appointments**):
    - **Before caching:** `p50 = 55.92ms`, **`p95 = 96.59ms`**
    - **After caching:** `p50 = 1.66ms`, **`p95 = 2.10ms`** (**46× p95 reduction**)
- **PostgreSQL 16 Index Verification (`EXPLAIN ANALYZE` on 10,000 rows):**
  - `SELECT id, time FROM appointments WHERE patient_id = 1 AND date >= '2026-01-01'`:
    - **Before index:** `Seq Scan` (`cost=0.00..224.00`, `Rows Removed by Filter: 9950`, `Execution Time: 0.403 ms`)
    - **After `(patient_id, date)` index:** `Bitmap Index Scan on ix_explain_patient_date` + `Bitmap Heap Scan` (`cost=4.80..75.86`, `Execution Time: 0.099 ms` — **4× faster**)
- **Security Basics:** `werkzeug` password hashing, 24h JWT expiry (`JWT_ACCESS_TOKEN_EXPIRES`), ephemeral/env-driven `JWT_SECRET_KEY` (no hardcoded secret), and CORS restricted to configured frontend origins.
- **Database Migrations:** Alembic migration history initialized at `backend/migrations/versions/c62e09eb8216_initial_schema.py`, including all 4 query and partial unique indexes.
- **CI Pipeline:** GitHub Actions workflow (`.github/workflows/ci.yml`) runs backend `pytest` + coverage, frontend `typecheck` + `build`, and Playwright E2E tests on every push and PR.

---

## 6. Known Limits

- **No live cloud deployment URL yet:** The stack is containerized with Docker Compose and verified locally, but not yet deployed to a hosted environment (e.g., Render/Railway/VPS).
- **Single-tenant scope:** Designed for a single hospital/clinic instance (no multi-tenant isolation or payment/billing integration).
