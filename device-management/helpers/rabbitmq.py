import json
import logging
from datetime import datetime, timezone

import pika

from helpers.config import RABBITMQ_HOST, RABBITMQ_PORT

logger = logging.getLogger("device-management")
EXCHANGE = "iot_events"


def _get_connection() -> pika.BlockingConnection:
    params = pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT)
    return pika.BlockingConnection(params)


def publish_event(routing_key: str, message: dict) -> None:
    try:
        connection = _get_connection()
        channel = connection.channel()
        channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
        channel.basic_publish(
            exchange=EXCHANGE,
            routing_key=routing_key,
            body=json.dumps(message, default=str),
            properties=pika.BasicProperties(content_type="application/json"),
        )
        connection.close()
    except Exception as exc:
        logger.error("RabbitMQ publish failed: %s", exc)


def build_event(event_type: str, device_id: str, device_name: str, payload: dict) -> dict:
    return {
        "event_type": event_type,
        "device_id": device_id,
        "device_name": device_name,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }
