## Plan: POC webhook pipeline (FastAPI + SQS + Celery)

TL;DR - Build a FastAPI service (Python 3.9.6-compatible) with SQLAlchemy models and Alembic migrations, endpoints to insert `TransactionRequest` and create an AUTOPAY execution that pushes a payment event to AWS SQS, and a Celery worker configured to use SQS as broker with a sample task. Use `psycopg2-binary` (sync SQLAlchemy) for DB access to keep migrations and Celery workers straightforward for the POC.

**Steps**
1. Scaffolding
   - Create `pyproject.toml` with the dependency versions you provided and a minimal project layout: `app/`, `alembic/`, `migrations/`, `celery_app.py`, `.env.example`.
2. Config + env
   - Add `app/core/config.py` to read env vars (DB URL, AWS creds, SQS queue name, Celery broker config). Add `.env.example` with required keys.
3. Database layer
   - Add `app/db/session.py` to provide SQLAlchemy `Engine` and `SessionLocal`. Use sync SQLAlchemy + `psycopg2-binary`.
   - Centralize `Base` metadata in `app/models/base.py` for Alembic import.
4. Models
   - Implement models in `app/models/*.py`:
     - `User` (id, name, phone unique)
     - `TransactionRequest` (id, request_id unique, payload/meta, created_at)
     - `Transaction` (id PK, txn_id unique, status, amount, product_name, txn_type ENUM, user_id FK, payment_id unique nullable FK to TransactionExecution, created_at, updated_at)
     - `Wallet` (id, user_id, wallet_type ENUM {gold,silver}, qty, created_at, updated_at) — two rows per user created by app logic or a background job
     - `TransactionExecution` (id, payment_id unique, status, created_at) used only for AUTOPAY
   - Add SQL constraints and indexes (unique on phone, request_id, txn_id, payment_id as requested).
5. Alembic migrations
   - Add `alembic.ini` and `alembic/env.py` configured to import `Base.metadata`. Provide migration scripts to create tables.
6. API endpoints
   - `POST /initiate-transaction` (path: `app/api/transactions.py`) — accepts transaction input, creates a `TransactionRequest` row, returns `request_id`.
   - `POST /autopay-execution` — creates `TransactionExecution` with `payment_id`, stores minimal record, and enqueues an SQS message with the `payment_id` payload.
   - Add Pydantic schemas in `app/schemas/` and CRUD helpers in `app/crud/`.
7. SQS integration
   - Add `app/core/sqs.py` using `boto3` to send messages to the configured queue. Keep a single `send_payment_event(payment_id, payload)` helper.
8. Celery setup
   - Add `celery_app.py` with a Celery instance configured for SQS broker (`broker_url = 'sqs://'`), and broker transport options documented. Implement a simple task `tasks.hello` that logs/prints `hello` and a worker task to process incoming messages later.
   - Document AWS IAM permissions required for SQS.
9. Tests & load tooling
   - Add minimal pytest tests for model creation and endpoints.
   - Add an optional `tools/sqs_loader.py` script to push many SQS messages to measure throughput for the 10M baseline (not part of core app, but included for the POC).
10. Observability & reliability
   - Add logging with `loguru` and basic error handlers. Add idempotency notes for pushing/processing messages, and retries with `tenacity` where appropriate.

**Relevant files**
- `pyproject.toml` — declare dependencies given by you
- `app/main.py` — FastAPI app and route registration
- `app/api/transactions.py` — endpoints `initiate-transaction`, `autopay-execution`
- `app/schemas/*.py` — Pydantic request/response schemas
- `app/models/base.py` — `Base` metadata for Alembic
- `app/models/user.py`, `app/models/transaction_request.py`, `app/models/transaction.py`, `app/models/wallet.py`, `app/models/transaction_execution.py`
- `app/db/session.py` — DB engine & session
- `app/crud/*.py` — CRUD operations used by endpoints
- `app/core/config.py` — env-based config
- `app/core/sqs.py` — SQS send helper
- `alembic/env.py`, `alembic/versions/` — migrations
- `celery_app.py` — Celery instance and worker config
- `tasks/hello.py` — sample Celery task
- `tools/sqs_loader.py` — optional load generator

**Verification**
1. Install deps: `poetry install` (or `pip` in a venv if you prefer). Ensure Python `3.9.6` runtime.
2. Configure env: set `DATABASE_URL`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `SQS_QUEUE_URL` (or name), `CELERY_BROKER_URL` if needed.
3. Run migrations: `poetry run alembic upgrade head` — verify tables exist.
4. Run app: `poetry run uvicorn app.main:app --reload` and POST to `POST /initiate-transaction` to confirm `request_id` is returned and DB row created.
5. Push AUTOPAY: POST to `/autopay-execution` and verify message appears in SQS. Use AWS Console or `aws sqs receive-message` to confirm.
6. Start Celery worker (SQS broker): `celery -A celery_app.celery worker --loglevel=info` and verify `tasks.hello` runs (or logs appear).
7. Optional throughput test: run `tools/sqs_loader.py` to push a scaled number of messages and measure end-to-end consumer behavior; collect worker CPU/memory metrics.

**Decisions (made / assumptions)**
- Broker: Use AWS SQS as Celery broker for production-like behavior (you confirmed). Celery's SQS transport requires correct AWS creds and IAM permissions; it has known caveats for high throughput — consider using Redis for local benchmarking if needed.
- DB: We'll target an existing DB (you indicated "Skip Docker — I have an existing DB"). Alembic will be configured to use `DATABASE_URL` from env.
- SQLAlchemy variant: Use synchronous SQLAlchemy + `psycopg2-binary` for simpler Celery/Alembic integration for the POC. We can convert to async SQLAlchemy later if you prefer.
- Idempotency: The plan assumes message handlers will be idempotent; we will add `unique` constraints on `txn_id`/`payment_id` to help dedupe.


