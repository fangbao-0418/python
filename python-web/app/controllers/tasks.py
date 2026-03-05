"""Task controllers."""
from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException

from app.celery_app import celery_app
from app.core.config import settings
from app.schemas.common import ApiResponse, ok
from app.schemas.task import (
    BatchUpdateAgePayload,
    ImportPayload,
    TaskCancelResponse,
    TaskStatusResponse,
    TaskSubmitRequest,
    TaskSubmitResponse,
)
from app.tasks.export_tasks import export_base_info_task
from app.tasks.import_tasks import batch_update_age_task, import_base_info_task

router = APIRouter()

EXPORT_DIR = Path(settings.export_dir)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/submit", response_model=ApiResponse[TaskSubmitResponse])
async def submit_task(body: TaskSubmitRequest) -> ApiResponse[TaskSubmitResponse]:
    task_id = uuid4().hex

    if body.task_type == "export_base_info":
        export_base_info_task.apply_async(args=[task_id], task_id=task_id)
        return ok(TaskSubmitResponse(task_id=task_id))

    if body.task_type == "import_base_info":
        if body.payload is None:
            raise HTTPException(status_code=400, detail="payload required")
        payload = ImportPayload(**body.payload)
        items = [item.model_dump() for item in payload.items]
        import_base_info_task.apply_async(args=[task_id, items], task_id=task_id)
        return ok(TaskSubmitResponse(task_id=task_id))

    if body.task_type == "batch_update_age":
        if body.payload is None:
            raise HTTPException(status_code=400, detail="payload required")
        payload = BatchUpdateAgePayload(**body.payload)
        batch_update_age_task.apply_async(
            args=[task_id, payload.age_delta, payload.min_age],
            task_id=task_id,
        )
        return ok(TaskSubmitResponse(task_id=task_id))

    raise HTTPException(status_code=400, detail="unknown task type")


@router.get("/status/{task_id}", response_model=ApiResponse[TaskStatusResponse])
async def task_status(task_id: str) -> ApiResponse[TaskStatusResponse]:
    path = EXPORT_DIR / f"{task_id}.xlsx"
    result = AsyncResult(task_id, app=celery_app)
    state = result.state
    meta = result.info or {}

    if state == "PENDING":
        return ok(TaskStatusResponse(task_id=task_id, ready=path.exists(), status="pending", progress=0))

    if state == "PROGRESS":
        return ok(
            TaskStatusResponse(
                task_id=task_id,
                ready=path.exists(),
                status="processing",
                message=meta.get("message"),
                progress=meta.get("progress"),
            )
        )

    if state == "SUCCESS":
        result_payload = meta if isinstance(meta, dict) else None
        return ok(
            TaskStatusResponse(
                task_id=task_id,
                ready=path.exists(),
                status="success",
                progress=100,
                result=result_payload,
            )
        )

    if state == "FAILURE":
        return ok(
            TaskStatusResponse(
                task_id=task_id,
                ready=path.exists(),
                status="failed",
                message=str(result.info),
            )
        )

    return ok(TaskStatusResponse(task_id=task_id, ready=path.exists(), status=state.lower()))


@router.post("/cancel/{task_id}", response_model=ApiResponse[TaskCancelResponse])
async def cancel_task(task_id: str) -> ApiResponse[TaskCancelResponse]:
    result = AsyncResult(task_id, app=celery_app)
    result.revoke(terminate=False)
    return ok(TaskCancelResponse(task_id=task_id, status="revoked"))
