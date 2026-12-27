# CareFlow (HMS) — Production-Like Upgrade Roadmap

> HMS is the best base of your three web apps to describe, because it already has roles, JWT, Celery, Redis, and OpenAPI. Keep the parking and placement apps on GitHub, off the resume.

---

## Core Modules: Current Status & Progress

### 1. Roles & Permissions
- [x] `admin`, `doctor`, and `patient` roles with JWT authentication and role decorators (`backend/utils/decorators.py`).
- [x] Object-level authorization (IDOR fix) on `GET /api/v1/appointments/<id>` (`backend/routes/appointment.py`).
- [x] Automated permission tests (`backend/tests/test_permissions.py`) verifying `401`, `403`, and `200/201` across protected routes.

### 2. Booking & Concurrency Safety
- [x] Doctor 7-day availability schedule (`Availability` model) and booking/reschedule/cancel endpoints (`backend/routes/patient.py`).
- [x] **Database-level slot uniqueness enforcement** via partial unique index `uq_booked_doctor_slot` on `(doctor_id, date, time) WHERE status = 'Booked'` (`backend/models/appointment.py`) + `IntegrityError` → `409 Conflict`.
- [x] **Concurrent booking test** (`backend/tests/test_booking_concurrency.py`) proving only 1 of simultaneous requests wins the slot.

### 3. Database (SQLite → PostgreSQL)
- [x] PostgreSQL configuration via `DATABASE_URL` env var with `pool_pre_ping` (`backend/config.py`, `psycopg2-binary` in `requirements.txt`).
- [x] `Flask-Migrate` / Alembic wired into `backend/extensions.py` and `backend/app.py`, with initial migration `backend/migrations/versions/c62e09eb8216_initial_schema.py` generated.
- [x] Explicit **database indexes** on `appointments(doctor_id, date, status)`, `appointments(patient_id, date)`, and `availabilities(doctor_id, date)`.

### 4. API Hardening
- [x] **API versioning** under `/api/v1/*` with legacy `/api/*` aliases (`backend/routes/__init__.py`).
- [x] **Input validation** with Marshmallow schemas (`backend/schemas.py`) returning `422` validation errors.
- [x] **Pagination** (`page`, `per_page`, `items`, `pagination` metadata via `backend/utils/pagination.py`) across doctor, patient, and appointment list endpoints.
- [x] **Consistent JSON error responses** via global Flask error handlers (`backend/app.py`).
- [x] **Rate limiting** via `Flask-Limiter` on `/auth/login`, `/auth/register`, and booking endpoints.

### 5. Background Work (Celery + Redis)
- [x] Celery 5.4 + Redis broker/backend and Celery Beat schedule (`backend/app.py`).
- [x] **Retries with exponential backoff** (`autoretry_for`, `retry_backoff=True`, `max_retries=3`) on Celery tasks.
- [x] **Idempotency / no-double-send guards** (`acquire_idempotency_key` in `backend/utils/cache.py`) verified in `backend/tests/test_api_and_tasks.py`.

### 6. Frontend (Vue 3 + TypeScript + Mobile)
- [x] **TypeScript migration** (`frontend/tsconfig.json`, `src/types.ts`, `src/store.ts`, `src/api.ts`, `src/router.ts`, `src/main.ts`, `vue-tsc --noEmit` + `vite build`).
- [x] Mobile-responsive CSS & Bootstrap 5 layout (`frontend/src/style.css`, `frontend/index.html`).

### 7. Quality & CI
- [x] **Unit & integration tests** (`pytest` + `pytest-cov`: 19 passing tests, 57% total backend coverage).
- [x] **GitHub Actions CI workflow** (`.github/workflows/ci.yml`) running `pytest` + coverage and `npm run typecheck && npm run build`.
- [x] **End-to-end (E2E) test** (`frontend/e2e/smoke.spec.ts`: 1 passed in 5.3s on mobile viewport `390×844`).

### 8. Operations & Deployment
- [x] **Docker Compose** (`docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`) for PostgreSQL, Redis, Flask/Gunicorn, Celery worker/beat, and Nginx.
- [x] **Structured JSON logging** with `X-Request-ID`, method, path, status, and `duration_ms` (`backend/app.py`).
- [x] **Health check endpoint** (`/health` and `/api/v1/health` checking DB & Redis).
- [x] **Load/latency benchmark script** (`backend/scripts/benchmark.py`).
- [ ] **Live cloud deployment** (deploy Docker Compose stack to Render/Railway/VPS).

---

## Evaluation Metrics (Measured Locally)
- **Backend Test Suite:** **97 passed** (`pytest --cov=.`), **79% overall coverage** (`100%` models, `98%` `schemas.py`, `82–87%` core routes, `88–100%` Celery tasks).
- **Concurrency Benchmark (`backend/scripts/benchmark.py`):** `/api/v1/health` (200 reqs, `c=20`) → `p50=5.21ms`, `p95=36.52ms`, `p99=69.46ms`.
- **Caching Before/After Benchmark (`backend/scripts/benchmark.py`):** `GET /api/v1/patient/departments` (10 depts, 100 doctors, 500 appts) → before `p95=96.59ms` vs. after `p95=2.10ms` (46× faster).
- **PostgreSQL 16 Index Verification (`EXPLAIN ANALYZE`, 10,000 rows):** `Seq Scan` (`cost=0.00..224.00`, `0.403 ms`) → `Bitmap Index Scan` + `Bitmap Heap Scan` (`cost=4.80..75.86`, `0.099 ms`, **4× faster**).
