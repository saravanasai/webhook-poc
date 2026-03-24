from celery_app import celery
import logging

logger = logging.getLogger(__name__)


@celery.task(name="tasks.hello")
def hello_task():
    logger.info("Hello from Celery task")
    return "hello"
