"""Async worker to export base_info to Excel."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import aio_pika
from aio_pika import Message
from openpyxl import Workbook
from sqlalchemy import func, select

from app.core.config import settings
from app.db import AsyncSessionLocal
from app.models.base_info import BaseInfo
from app.worker.status_store import write_status

EXPORT_DIR = Path("exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


async def export_base_info(task_id: str) -> None:
    async with AsyncSessionLocal() as session:
        total_result = await session.execute(select(func.count()).select_from(BaseInfo))
        total = int(total_result.scalar_one() or 0)
        result = await session.execute(select(BaseInfo).order_by(BaseInfo.id.asc()))
        rows = list(result.scalars().all())

    wb = Workbook()
    ws = wb.active
    ws.title = "base_info"
    ws.append(["id", "name", "age", "birthday_time", "interest"])
    processed = 0
    last_emit = 0.0
    last_progress = -1
    for row in rows:
        ws.append(
            [
                row.id,
                row.name,
                row.age,
                row.birthday_time,
                row.interest,
            ]
        )
        processed += 1
        if total > 0:
            progress = int(processed * 100 / total)
            now = asyncio.get_event_loop().time()
            if now - last_emit >= 1.0 and progress != last_progress:
                last_emit = now
                last_progress = progress
                write_status(
                    task_id,
                    {"status": "processing", "message": None, "progress": progress},
                )

    if total > 0:
        write_status(
            task_id,
            {"status": "processing", "message": None, "progress": 100},
        )

    path = EXPORT_DIR / f"{task_id}.xlsx"
    wb.save(path)


async def main() -> None:
    connection = await aio_pika.connect_robust(settings.rabbitmq_url)
    channel = await connection.channel()
    await channel.set_qos(prefetch_count=1)
    queue = await channel.declare_queue(settings.rabbitmq_queue_export, durable=True)
    print(queue)
    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            print(message)
            async with message.process():
                payload = json.loads(message.body.decode("utf-8"))
                task_id = payload.get("task_id")
                target = payload.get("target")
                retry = payload.get("retry", 0)
                print(task_id)
                if not task_id or target != "base_info":
                    continue

                try:
                    write_status(task_id, {"status": "processing", "message": None, "progress": 0})
                    await export_base_info(task_id)
                    write_status(task_id, {"status": "success", "message": None, "progress": 100})
                except Exception as exc:  # noqa: BLE001
                    if retry < 3:
                        payload["retry"] = retry + 1
                        await channel.default_exchange.publish(
                            Message(
                                body=json.dumps(payload).encode("utf-8"),
                                delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                            ),
                            routing_key=queue.name,
                        )
                        write_status(
                            task_id,
                            {
                                "status": "retrying",
                                "message": f"retry {retry + 1}/3",
                                "progress": None,
                            },
                        )
                    else:
                        write_status(
                            task_id,
                            {"status": "failed", "message": str(exc), "progress": None},
                        )


if __name__ == "__main__":
    asyncio.run(main())
