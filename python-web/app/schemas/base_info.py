"""base_info schemas."""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, ConfigDict


class BaseInfoCreate(BaseModel):
    name: str
    age: int
    birthday_time: int
    interest: str

class BaseInfoRead(BaseModel):
    id: int
    name: str
    age: int
    birthday_time: int | None
    interest: str | None
    class Config:
        from_attributes = True
