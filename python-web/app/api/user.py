"""Item CRUD endpoints."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.base_info import BaseInfo
from app.schemas.base_info import BaseInfoCreate, BaseInfoRead

router = APIRouter()


# @router.post("/", response_model=ItemRead, status_code=status.HTTP_201_CREATED)
# async def create_item(
#     payload: ItemCreate,
#     db: Annotated[AsyncSession, Depends(get_db)],
# ) -> ItemRead:
#     item = Item(name=payload.name)
#     db.add(item)
#     await db.commit()
#     await db.refresh(item)
#     return item


@router.get("/", response_model=list[BaseInfoRead])
async def list_items(
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str | None = None,
    page: int = 1,
    page_size: int = 20,
    sort: str = "-id",
) -> list[BaseInfoRead]:
    page = max(page, 1)
    # page_size = min(max(page_size, 1), 100)

    stmt = select(BaseInfo)
    if q:
        stmt = stmt.where(BaseInfo.name.like(f"%{q}%"))

    if sort == "id":
        stmt = stmt.order_by(BaseInfo.id.asc())
    elif sort == "-id":
        stmt = stmt.order_by(BaseInfo.id.desc())
    elif sort == "name":
        stmt = stmt.order_by(BaseInfo.name.asc())
    elif sort == "-name":
        stmt = stmt.order_by(BaseInfo.name.desc())
    else:
        stmt = stmt.order_by(BaseInfo.id.desc())

    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    items = list(result.scalars().all())
    return items


# @router.get("/{item_id}", response_model=ItemRead)
# async def get_item(
#     item_id: int,
#     db: Annotated[AsyncSession, Depends(get_db)],
# ) -> ItemRead:
#     result = await db.execute(select(Item).where(Item.id == item_id))
#     item = result.scalar_one_or_none()
#     if item is None:
#         raise HTTPException(status_code=404, detail="Item not found")
#     return item


# @router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_item(
#     item_id: int,
#     db: Annotated[AsyncSession, Depends(get_db)],
# ) -> None:
#     result = await db.execute(select(Item).where(Item.id == item_id))
#     item = result.scalar_one_or_none()
#     if item is None:
#         raise HTTPException(status_code=404, detail="Item not found")
#     await db.delete(item)
#     await db.commit()
#     return None
