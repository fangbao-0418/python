"""Export request/response models."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel


ExportStatusType = Literal["pending", "processing", "success", "failed"] | str


class ExportSubmitResponse(BaseModel):
    task_id: str


class ExportStatusResponse(BaseModel):
    task_id: str
    ready: bool
    status: ExportStatusType
    message: str | None = None
    progress: int | None = None
