"""Celery tasks for async import and batch processing."""
from __future__ import annotations

import asyncio
from typing import Any

from celery import shared_task
from sqlalchemy import func, select, update

from app.db import AsyncSessionLocal
from app.models.base_info import BaseInfo


async def _import_base_info(task_id: str, items: list[dict[str, Any]], progress_cb) -> dict[str, Any]:
    total = len(items)
    processed = 0
    last_emit = 0.0
    last_progress = -1

    async with AsyncSessionLocal() as session:
        batch_size = 500
        for offset in range(0, total, batch_size):
            batch = items[offset : offset + batch_size]
            session.add_all([BaseInfo(**item) for item in batch])
            await session.commit()
            processed += len(batch)

            if total > 0:
                progress = int(processed * 100 / total)
                now = asyncio.get_running_loop().time()
                if now - last_emit >= 1.0 and progress != last_progress:
                    last_emit = now
                    last_progress = progress
                    progress_cb(progress)

    if total > 0:
        progress_cb(100)

    return {"rows": processed}


async def _batch_update_age(task_id: str, age_delta: int, min_age: int | None, progress_cb) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        stmt = select(func.count()).select_from(BaseInfo)
        if min_age is not None:
            stmt = stmt.where(BaseInfo.age >= min_age)
        total_result = await session.execute(stmt)
        total = int(total_result.scalar_one() or 0)

        id_stmt = select(BaseInfo.id).order_by(BaseInfo.id.asc())
        if min_age is not None:
            id_stmt = id_stmt.where(BaseInfo.age >= min_age)

        processed = 0
        last_emit = 0.0
        last_progress = -1
        batch_size = 500

        result = await session.stream_scalars(id_stmt)
        chunk: list[int] = []
        async for row_id in result:
            chunk.append(int(row_id))
            if len(chunk) >= batch_size:
                await session.execute(
                    update(BaseInfo)
                    .where(BaseInfo.id.in_(chunk))
                    .values(age=BaseInfo.age + age_delta)
                )
                await session.commit()
                processed += len(chunk)
                chunk = []

                if total > 0:
                    progress = int(processed * 100 / total)
                    now = asyncio.get_running_loop().time()
                    if now - last_emit >= 1.0 and progress != last_progress:
                        last_emit = now
                        last_progress = progress
                        progress_cb(progress)

        if chunk:
            await session.execute(
                update(BaseInfo)
                .where(BaseInfo.id.in_(chunk))
                .values(age=BaseInfo.age + age_delta)
            )
            await session.commit()
            processed += len(chunk)

        if total > 0:
            progress_cb(100)

    return {"rows": processed, "age_delta": age_delta, "min_age": min_age}


@shared_task(
    bind=True,
    name="import.base_info",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def import_base_info_task(self, task_id: str, items: list[dict[str, Any]]) -> dict[str, Any]:
    def _update(progress: int) -> None:
        self.update_state(state="PROGRESS", meta={"progress": progress, "message": None})

    return asyncio.run(_import_base_info(task_id, items, _update))


@shared_task(
    bind=True,
    name="batch.update_age",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def batch_update_age_task(self, task_id: str, age_delta: int, min_age: int | None = None) -> dict[str, Any]:
    def _update(progress: int) -> None:
        self.update_state(state="PROGRESS", meta={"progress": progress, "message": None})

    return asyncio.run(_batch_update_age(task_id, age_delta, min_age, _update))
