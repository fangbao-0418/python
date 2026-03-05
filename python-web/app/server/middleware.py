"""Application middleware."""
from __future__ import annotations

import json

from fastapi import Request
from fastapi.responses import JSONResponse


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
        "success": True,
        "data": data,
    }
    return JSONResponse(status_code=200, content=payload, headers=response_headers)
