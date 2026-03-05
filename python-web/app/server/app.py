"""FastAPI app factory."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.exceptions import HTTPException as FastAPIHTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.server.exceptions import http_exception_handler, unhandled_exception_handler
from app.server.lifespan import lifespan
from app.server.middleware import wrap_response
from app.server.router import register_routers


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.middleware("http")(wrap_response)
    app.add_exception_handler(FastAPIHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    @app.get("/")
    async def read_root():
        return {"Hello": "World"}

    register_routers(app)
    return app
