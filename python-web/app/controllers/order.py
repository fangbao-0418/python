"""Order controllers with transaction demo."""
from __future__ import annotations

import asyncio
from datetime import datetime
from random import randint
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import Base, engine, get_db
from app.models.order_demo import DemoOrder, DemoProduct
from app.schemas.common import ApiResponse, ok
from app.schemas.order import (
    DemoOrderRead,
    DemoProductRead,
    OrderInitRequest,
    OrderInitResponse,
    OrderPlaceRequest,
    OrderPlaceResponse,
    OrderStateResponse,
)

router = APIRouter()
DEMO_SKU = "DEMO-001"
DEMO_NAME = "事务测试商品"


async def _ensure_demo_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


def _gen_order_no() -> str:
    return f"OD{datetime.utcnow():%Y%m%d%H%M%S}{randint(1000, 9999)}"


@router.post("/init", response_model=ApiResponse[OrderInitResponse])
async def init_order_demo(
    body: OrderInitRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[OrderInitResponse]:
    await _ensure_demo_tables()

    async with db.begin():
        result = await db.execute(select(DemoProduct).where(DemoProduct.sku == DEMO_SKU))
        product = result.scalar_one_or_none()
        if product is None:
            product = DemoProduct(sku=DEMO_SKU, name=DEMO_NAME, stock=body.initial_stock)
            db.add(product)
            await db.flush()
        else:
            product.stock = body.initial_stock

        if body.reset_orders:
            await db.execute(delete(DemoOrder).where(DemoOrder.product_id == product.id))

    return ok(OrderInitResponse(product=DemoProductRead.model_validate(product)))


@router.get("/state", response_model=ApiResponse[OrderStateResponse])
async def get_order_state(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[OrderStateResponse]:
    result = await db.execute(select(DemoProduct).where(DemoProduct.sku == DEMO_SKU))
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="demo product not initialized")

    order_result = await db.execute(
        select(DemoOrder).where(DemoOrder.product_id == product.id).order_by(DemoOrder.id.desc()).limit(20)
    )
    orders = list(order_result.scalars().all())

    return ok(
        OrderStateResponse(
            product=DemoProductRead.model_validate(product),
            orders=[DemoOrderRead.model_validate(item) for item in orders],
        )
    )


@router.post("/place", response_model=ApiResponse[OrderPlaceResponse])
async def place_order(
    body: OrderPlaceRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[OrderPlaceResponse]:
    await _ensure_demo_tables()

    async with db.begin():
        locked = await db.execute(
            select(DemoProduct)
            .where(DemoProduct.id == body.product_id)
            .with_for_update()
        )
        product = locked.scalar_one_or_none()
        if product is None:
            raise HTTPException(status_code=404, detail="product not found")

        stock_before = int(product.stock)
        if stock_before < body.quantity:
            raise HTTPException(status_code=400, detail="insufficient stock")

        if body.hold_seconds > 0:
            await asyncio.sleep(body.hold_seconds)

        product.stock = stock_before - body.quantity
        order_no = _gen_order_no()
        db.add(
            DemoOrder(
                order_no=order_no,
                product_id=product.id,
                quantity=body.quantity,
                status="created",
                note="forced rollback" if body.simulate_fail else None,
            )
        )

        if body.simulate_fail:
            raise HTTPException(status_code=400, detail="simulate_fail triggered, transaction rolled back")

    return ok(
        OrderPlaceResponse(
            order_no=order_no,
            stock_before=stock_before,
            stock_after=stock_before - body.quantity,
        )
    )
