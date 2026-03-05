"""Route registration."""
from __future__ import annotations

from fastapi import FastAPI

from app.controllers import export, order, tasks, user


def register_routers(app: FastAPI) -> None:
    app.include_router(order.router, prefix="/order", tags=["order"])
    app.include_router(user.router, prefix="/user", tags=["user"])
    app.include_router(export.router, prefix="/export", tags=["export"])
    app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
