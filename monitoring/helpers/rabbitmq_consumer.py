import asyncio
import json
import logging
import threading
from datetime import datetime, timezone

import pika

from helpers.config import RABBITMQ_HOST, RABBITMQ_PORT, db, logger
from helpers.socketio_manager import emit_device_status, emit_new_device, emit_telemetry

EXCHANGE = "iot_events"
QUEUE = "monitoring_queue"


def _parse_timestamp(value: str | None) -> datetime:
    if not value:
        return datetime.now(timezone.utc)
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return datetime.now(timezone.utc)


async def handle_message(message: dict) -> None:
    event_type = message.get("event_type", "")
    device_id = message.get("device_id", "")
    device_name = message.get("device_name", "")
    timestamp = _parse_timestamp(message.get("timestamp"))
    payload = message.get("payload", {})

    if event_type == "device.telemetry":
        doc = {
            "device_id": device_id,
            "device_name": device_name,
            "sensor_name": payload.get("sensor_name"),
            "sensor_type": payload.get("sensor_type"),
            "value": payload.get("value"),
            "unit": payload.get("unit"),
            "status": "ONLINE",
            "location": payload.get("location", {}),
            "metadata": {},
            "timestamp": timestamp,
            "created_at": datetime.now(timezone.utc),
        }
        await db.telemetry.insert_one(doc)
        await emit_telemetry(
            {
                "device_id": device_id,
                "sensor_type": doc["sensor_type"],
                "sensor_name": doc["sensor_name"],
                "value": doc["value"],
                "unit": doc["unit"],
                "timestamp": timestamp.isoformat(),
            }
        )
        logger.info("telemetry stored for %s", device_id)

    elif event_type == "device.status":
        doc = {
            "event_type": event_type,
            "device_id": device_id,
            "device_name": device_name,
            "old_status": payload.get("old_status"),
            "new_status": payload.get("new_status"),
            "timestamp": timestamp,
        }
        await db.device_events.insert_one(doc)
        await emit_device_status(
            {
                "device_id": device_id,
                "old_status": payload.get("old_status"),
                "new_status": payload.get("new_status"),
                "timestamp": timestamp.isoformat(),
            }
        )
        logger.info("status event stored for %s", device_id)

    elif event_type == "device.registered":
        doc = {
            "event_type": event_type,
            "device_id": device_id,
            "device_name": device_name,
            "old_status": None,
            "new_status": payload.get("status", "OFFLINE"),
            "timestamp": timestamp,
        }
        await db.device_events.insert_one(doc)
        await emit_new_device(
            {
                "device_id": device_id,
                "device_name": device_name,
                "device_type": payload.get("device_type"),
            }
        )
        logger.info("device registered event for %s", device_id)

    elif event_type == "device.deleted":
        doc = {
            "event_type": event_type,
            "device_id": device_id,
            "device_name": device_name,
            "old_status": payload.get("old_status"),
            "new_status": "DELETED",
            "timestamp": timestamp,
        }
        await db.device_events.insert_one(doc)
        logger.info("device deleted event for %s", device_id)


def _on_message(channel, method, properties, body):
    try:
        message = json.loads(body)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(handle_message(message))
        loop.close()
        channel.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as exc:
        logger.error("Failed to process message: %s", exc)
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_consumer() -> None:
    def run():
        while True:
            try:
                connection = pika.BlockingConnection(
                    pika.ConnectionParameters(host=RABBITMQ_HOST, port=RABBITMQ_PORT)
                )
                channel = connection.channel()
                channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
                channel.queue_declare(queue=QUEUE, durable=True)
                channel.queue_bind(exchange=EXCHANGE, queue=QUEUE, routing_key="device.*")
                channel.basic_qos(prefetch_count=10)
                channel.basic_consume(queue=QUEUE, on_message_callback=_on_message)
                logger.info("RabbitMQ consumer started")
                channel.start_consuming()
            except Exception as exc:
                logger.error("RabbitMQ consumer error: %s", exc)
                import time

                time.sleep(5)

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
