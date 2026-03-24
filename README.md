# webhook-handler

POC: FastAPI service + SQS + Celery to process payment webhook events.

Quick start

1. Install deps (poetry recommended):

```bash
poetry install
```

2. Copy `.env.example` to `.env` and set values.

3. Run migrations:

```bash
alembic upgrade head
```

4. Start app:

```bash
uvicorn app.main:app --reload
```

5. Start Celery worker:

```bash
celery -A celery_app.celery worker --loglevel=info
```
# webhook-poc
