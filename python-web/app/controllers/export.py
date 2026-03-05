"""Export controllers."""
from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.celery_app import celery_app
from app.core.config import settings
from app.schemas.common import ApiResponse, ok
from app.schemas.export import ExportStatusResponse, ExportSubmitResponse
from app.tasks.export_tasks import export_base_info_task

router = APIRouter()

EXPORT_DIR = Path(settings.export_dir)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/base_info", response_model=ApiResponse[ExportSubmitResponse])
async def export_base_info() -> ApiResponse[ExportSubmitResponse]:
    task_id = uuid4().hex
    export_base_info_task.apply_async(args=[task_id], task_id=task_id)
    return ok(ExportSubmitResponse(task_id=task_id))


@router.get("/status/{task_id}", response_model=ApiResponse[ExportStatusResponse])
async def export_status(task_id: str) -> ApiResponse[ExportStatusResponse]:
    path = EXPORT_DIR / f"{task_id}.xlsx"
    result = AsyncResult(task_id, app=celery_app)
    state = result.state
    meta = result.info or {}

    if state == "PENDING":
        return ok(ExportStatusResponse(task_id=task_id, ready=path.exists(), status="pending", progress=0))

    if state == "PROGRESS":
        return ok(
            ExportStatusResponse(
                task_id=task_id,
                ready=path.exists(),
                status="processing",
                message=meta.get("message"),
                progress=meta.get("progress"),
            )
        )

    if state == "SUCCESS":
        return ok(
            ExportStatusResponse(
                task_id=task_id,
                ready=path.exists(),
                status="success",
                progress=100,
            )
        )

    if state == "FAILURE":
        return ok(
            ExportStatusResponse(
                task_id=task_id,
                ready=path.exists(),
                status="failed",
                message=str(result.info),
            )
        )

    return ok(ExportStatusResponse(task_id=task_id, ready=path.exists(), status=state.lower()))


@router.get("/download/{task_id}")
async def export_download(task_id: str):
    path = EXPORT_DIR / f"{task_id}.xlsx"
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not ready")
    return FileResponse(path, filename=path.name)
