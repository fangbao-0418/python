"""User controllers."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.base_info import BaseInfo
from app.schemas.base_info import BaseInfoListQuery, BaseInfoRead
from app.schemas.common import ApiResponse, ok

router = APIRouter()


@router.get("/", response_model=ApiResponse[list[BaseInfoRead]])
async def list_items(
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str | None = None,
    page: int = 1,
    page_size: int = 20,
    sort: str = "-id",
) -> ApiResponse[list[BaseInfoRead]]:
    query = BaseInfoListQuery(q=q, page=page, page_size=page_size, sort=sort)

    stmt = select(BaseInfo)
    if query.q:
        stmt = stmt.where(BaseInfo.name.like(f"%{query.q}%"))

    if query.sort == "id":
        stmt = stmt.order_by(BaseInfo.id.asc())
    elif query.sort == "-id":
        stmt = stmt.order_by(BaseInfo.id.desc())
    elif query.sort == "name":
        stmt = stmt.order_by(BaseInfo.name.asc())
    elif query.sort == "-name":
        stmt = stmt.order_by(BaseInfo.name.desc())
    else:
        stmt = stmt.order_by(BaseInfo.id.desc())

    stmt = stmt.offset((query.page - 1) * query.page_size).limit(query.page_size)
    result = await db.execute(stmt)
    items = list(result.scalars().all())
    payload = [BaseInfoRead.model_validate(item) for item in items]
    return ok(payload)
