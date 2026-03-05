"""Order transaction demo schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class OrderInitRequest(BaseModel):
    initial_stock: int = Field(default=20, ge=0, le=100000)
    reset_orders: bool = True


class DemoProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    stock: int


class DemoOrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_no: str
    product_id: int
    quantity: int
    status: str
    note: str | None
    created_at: datetime


class OrderInitResponse(BaseModel):
    product: DemoProductRead


class OrderPlaceRequest(BaseModel):
    product_id: int = Field(ge=1)
    quantity: int = Field(ge=1, le=1000)
    hold_seconds: int = Field(default=0, ge=0, le=20)
    simulate_fail: bool = False


class OrderPlaceResponse(BaseModel):
    order_no: str
    stock_before: int
    stock_after: int


class OrderStateResponse(BaseModel):
    product: DemoProductRead
    orders: list[DemoOrderRead]
