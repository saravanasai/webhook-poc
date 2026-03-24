from celery import Celery
from app.core.config import settings


celery = Celery(
    "webhook_worker",
    broker=settings.celery_broker_url,
)

# Example Celery configuration; SQS may require additional transport options
celery.conf.update({
    "task_default_queue": "webhook_tasks",
    "worker_prefetch_multiplier": 1,
})
