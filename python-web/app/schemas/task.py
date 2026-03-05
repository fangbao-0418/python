"""Task request/response models."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from app.schemas.base_info import BaseInfoCreate


class ImportPayload(BaseModel):
    items: list[BaseInfoCreate] = Field(min_length=1)


class BatchUpdateAgePayload(BaseModel):
    age_delta: int = Field(ge=-100, le=100)
    min_age: int | None = Field(default=None, ge=0)


class TaskSubmitRequest(BaseModel):
    task_type: Literal["export_base_info", "import_base_info", "batch_update_age"]
    payload: dict[str, Any] | None = None


class TaskSubmitResponse(BaseModel):
    task_id: str


class TaskStatusResponse(BaseModel):
    task_id: str
    ready: bool
    status: str
    message: str | None = None
    progress: int | None = None
    result: dict[str, Any] | None = None


class TaskCancelResponse(BaseModel):
    task_id: str
    status: str
