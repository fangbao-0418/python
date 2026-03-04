"""
入口
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import json

from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException as FastAPIHTTPException

from app.api import user, order, export, tasks
from app.db import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",
        # "http://localhost:3000",
        # "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def wrap_response(request: Request, call_next):
    response = await call_next(request)
    content_type = response.headers.get("content-type", "")
    if "application/json" not in content_type:
        return response

    body = b""
    if getattr(response, "body", None):
        body = response.body
    elif getattr(response, "body_iterator", None):
        async for chunk in response.body_iterator:
            body += chunk

    data = None
    if body:
        try:
            data = json.loads(body)
        except Exception:
            data = body.decode("utf-8")

    response_headers = dict(response.headers)
    response_headers.pop("content-length", None)
    if isinstance(data, dict) and "code" in data and "success" in data:
        return JSONResponse(status_code=200, content=data, headers=response_headers)

    payload = {
        "code": 200,
        "success": 200,
        "data": data,
    }
    return JSONResponse(status_code=200, content=payload, headers=response_headers)


@app.exception_handler(FastAPIHTTPException)
async def http_exception_handler(request: Request, exc: FastAPIHTTPException):
    return JSONResponse(
        status_code=200,
        content={"code": 200, "success": False, "message": exc.detail},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=200,
        content={"code": 200, "success": False, "message": str(exc)},
    )

@app.get("/")
def read_root():
    """返回两个数的和。"""
    return {"Hello": "World"}


# 注册用户模块接口，统一添加前缀 /v1 和标签
app.include_router(order.router, prefix="/order", tags=["order"])
app.include_router(user.router, prefix="/user", tags=["user"])
app.include_router(export.router, prefix="/export", tags=["export"])
app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])

# @app.get("/items/{item_id}")
# def read_item(item_id: int, q: str | None = None):
#     """返回两个数的和。"""
#     return {"item_id": item_id, "q": q}
