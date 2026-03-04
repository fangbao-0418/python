"""RabbitMQ helpers."""
from __future__ import annotations

import json
from typing import Any

import aio_pika

from app.core.config import settings


async def publish_export_task(payload: dict[str, Any]) -> None:
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(
            settings.rabbitmq_queue_export,
            durable=True,
        )
        message = aio_pika.Message(
            body=json.dumps(payload).encode("utf-8"),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )
        await channel.default_exchange.publish(message, routing_key=queue.name)
