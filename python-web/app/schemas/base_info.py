"""Base info request/response models."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class BaseInfoCreate(BaseModel):
    name: str = Field(min_length=1, max_length=32)
    age: int = Field(ge=0, le=200)
    birthday_time: int = Field(ge=0)
    interest: str = Field(min_length=1, max_length=100)


class BaseInfoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    birthday_time: int | None
    interest: str | None


class BaseInfoListQuery(BaseModel):
    q: str | None = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort: str = Field(default="-id")
