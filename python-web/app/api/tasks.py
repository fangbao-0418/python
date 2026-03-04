"""Generic task management endpoints."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Literal
from uuid import uuid4

from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.celery_app import celery_app
from app.core.config import settings
from app.schemas.base_info import BaseInfoCreate
from app.tasks.export_tasks import export_base_info_task
from app.tasks.import_tasks import batch_update_age_task, import_base_info_task

router = APIRouter()

EXPORT_DIR = Path(settings.export_dir)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


class ImportPayload(BaseModel):
    items: list[BaseInfoCreate] = Field(min_length=1)


class BatchUpdateAgePayload(BaseModel):
    age_delta: int = Field(..., ge=-100, le=100)
    min_age: int | None = Field(default=None, ge=0)


class TaskSubmitRequest(BaseModel):
    task_type: Literal["export_base_info", "import_base_info", "batch_update_age"]
    payload: dict[str, Any] | None = None


@router.post("/submit")
async def submit_task(body: TaskSubmitRequest) -> dict[str, str]:
    task_id = uuid4().hex

    if body.task_type == "export_base_info":
        export_base_info_task.apply_async(args=[task_id], task_id=task_id)
        return {"task_id": task_id}

    if body.task_type == "import_base_info":
        if body.payload is None:
            raise HTTPException(status_code=400, detail="payload required")
        payload = ImportPayload(**body.payload)
        items = [item.model_dump() for item in payload.items]
        import_base_info_task.apply_async(args=[task_id, items], task_id=task_id)
        return {"task_id": task_id}

    if body.task_type == "batch_update_age":
        if body.payload is None:
            raise HTTPException(status_code=400, detail="payload required")
        payload = BatchUpdateAgePayload(**body.payload)
        batch_update_age_task.apply_async(
            args=[task_id, payload.age_delta, payload.min_age],
            task_id=task_id,
        )
        return {"task_id": task_id}

    raise HTTPException(status_code=400, detail="unknown task type")


@router.get("/status/{task_id}")
async def task_status(task_id: str) -> dict[str, Any]:
    path = EXPORT_DIR / f"{task_id}.xlsx"
    result = AsyncResult(task_id, app=celery_app)
    state = result.state
    meta = result.info or {}

    if state == "PENDING":
        return {"task_id": task_id, "ready": path.exists(), "status": "pending", "progress": 0}

    if state == "PROGRESS":
        return {
            "task_id": task_id,
            "ready": path.exists(),
            "status": "processing",
            "message": meta.get("message"),
            "progress": meta.get("progress"),
        }

    if state == "SUCCESS":
        return {
            "task_id": task_id,
            "ready": path.exists(),
            "status": "success",
            "message": None,
            "progress": 100,
            "result": meta if isinstance(meta, dict) else None,
        }

    if state == "FAILURE":
        return {
            "task_id": task_id,
            "ready": path.exists(),
            "status": "failed",
            "message": str(result.info),
            "progress": None,
        }

    return {"task_id": task_id, "ready": path.exists(), "status": state.lower()}


@router.post("/cancel/{task_id}")
async def cancel_task(task_id: str) -> dict[str, str]:
    result = AsyncResult(task_id, app=celery_app)
    result.revoke(terminate=False)
    return {"task_id": task_id, "status": "revoked"}
