"""Exception handlers."""
from __future__ import annotations

from fastapi import Request
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from fastapi.responses import JSONResponse

from app.schemas.common import fail


async def http_exception_handler(_: Request, exc: FastAPIHTTPException) -> JSONResponse:
    return JSONResponse(status_code=200, content=fail(str(exc.detail)).model_dump())


async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=200, content=fail(str(exc)).model_dump())
