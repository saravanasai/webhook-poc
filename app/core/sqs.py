import json
import logging
import boto3
from botocore.exceptions import ClientError
from app.core.config import settings

logger = logging.getLogger(__name__)


def send_payment_event(payment_id: str, payload: dict) -> dict | None:
    """Send a payment event to the configured SQS queue."""
    if not settings.sqs_queue_url:
        logger.warning("SQS queue URL not configured; skipping send")
        return None

    client = boto3.client(
        "sqs",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
    )

    body = {"payment_id": payment_id, "payload": payload}
    try:
        resp = client.send_message(QueueUrl=settings.sqs_queue_url, MessageBody=json.dumps(body))
        logger.info("Sent SQS message %s", resp.get("MessageId"))
        return resp
    except ClientError as exc:
        logger.exception("Failed to send SQS message: %s", exc)
        return None
