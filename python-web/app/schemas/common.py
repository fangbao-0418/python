"""Common API response models."""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    code: int = 200
    success: bool = True
    data: T | None = None
    message: str | None = None


def ok(data: T | None = None) -> ApiResponse[T]:
    return ApiResponse[T](data=data)


def fail(message: str, *, code: int = 200) -> ApiResponse[None]:
    return ApiResponse[None](code=code, success=False, message=message)
