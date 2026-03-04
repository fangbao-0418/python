"""Celery tasks for export jobs."""
from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from celery import shared_task
from openpyxl import Workbook
from sqlalchemy import func, select

from app.core.config import settings
from app.db import AsyncSessionLocal
from app.models.base_info import BaseInfo

EXPORT_DIR = Path(settings.export_dir)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


async def _export_base_info(task_id: str, progress_cb) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        total_result = await session.execute(select(func.count()).select_from(BaseInfo))
        total = int(total_result.scalar_one() or 0)

        result = await session.stream_scalars(select(BaseInfo).order_by(BaseInfo.id.asc()))

        wb = Workbook()
        ws = wb.active
        ws.title = "base_info"
        ws.append(["id", "name", "age", "birthday_time", "interest"])

        processed = 0
        last_emit = 0.0
        last_progress = -1
        async for row in result:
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
                now = asyncio.get_running_loop().time()
                if now - last_emit >= 1.0 and progress != last_progress:
                    last_emit = now
                    last_progress = progress
                    progress_cb(progress)

    if total > 0:
        progress_cb(100)

    path = EXPORT_DIR / f"{task_id}.xlsx"
    wb.save(path)
    return {"file": path.name, "rows": processed}


@shared_task(
    bind=True,
    name="export.base_info",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def export_base_info_task(self, task_id: str) -> dict[str, Any]:
    def _update(progress: int) -> None:
        self.update_state(state="PROGRESS", meta={"progress": progress, "message": None})

    return asyncio.run(_export_base_info(task_id, _update))
