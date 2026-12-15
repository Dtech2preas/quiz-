"""FastAPI origin entrypoint for D-TECH CAPS Question Generation API (Oracle VM / Docker)."""

from __future__ import annotations

import json
import os
import re
import secrets
from typing import Optional

from fastapi import FastAPI, Query, Request, Response
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse

from handlers import (
    FORBIDDEN_ORIGIN_RESPONSE,
    handle_catalog,
    handle_health,
    handle_questions,
    handle_root,
    verify_gateway_secret,
)

_LOCKDOWN_ENABLED = bool(os.environ.get("GATEWAY_SECRET", "").strip())
_SAFE_REQ_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,64}$")
_MAX_POST_BODY_BYTES = 16384

app = FastAPI(
    title="D-TECH CAPS Question Generation API",
    version="1.0.0",
    description=(
        "Deterministic, parametric South African CAPS Grade 10, 11 & 12 question "
        "generator with engineered distractors and SVG diagram support."
    ),
    docs_url=None if _LOCKDOWN_ENABLED else "/docs",
    redoc_url=None if _LOCKDOWN_ENABLED else "/redoc",
    openapi_url=None if _LOCKDOWN_ENABLED else "/openapi.json",
)

if not _LOCKDOWN_ENABLED:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET", "POST", "HEAD", "OPTIONS"],
        allow_headers=["*"],
    )
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.middleware("http")
async def gateway_secret_middleware(request: Request, call_next):
    raw_rid = (request.headers.get("x-request-id") or "").strip()
    req_id = raw_rid if _SAFE_REQ_ID_RE.match(raw_rid) else secrets.token_hex(8)
    if request.method != "OPTIONS" and request.url.path.startswith("/v1/"):
        if not verify_gateway_secret(request.headers.get("x-gateway-secret")):
            status, body = FORBIDDEN_ORIGIN_RESPONSE
            return JSONResponse(
                content=body,
                status_code=status,
                headers={"X-Request-Id": req_id},
            )
    response = await call_next(request)
    response.headers["X-Request-Id"] = req_id
    return response


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    msgs = [f"{'.'.join(str(x) for x in err.get('loc', ()))}: {err.get('msg', 'invalid')}" for err in exc.errors()]
    return JSONResponse(
        content={"error": "; ".join(msgs) or "Invalid request parameters."},
        status_code=400,
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        content={"error": "Internal question engine error."},
        status_code=500,
    )


@app.get("/")
def root() -> JSONResponse:
    if _LOCKDOWN_ENABLED or bool(os.environ.get("GATEWAY_SECRET", "").strip()):
        return JSONResponse(
            content={"service": "D-TECH CAPS Question Generation API", "status": "ok"},
            status_code=200,
        )
    status, data = handle_root()
    return JSONResponse(content=data, status_code=status)


@app.head("/")
def root_head() -> Response:
    return Response(status_code=200)


@app.get("/health")
def health() -> JSONResponse:
    status, data = handle_health()
    return JSONResponse(content=data, status_code=status)


@app.head("/health")
def health_head() -> Response:
    return Response(status_code=200)


@app.get("/v1/catalog")
def catalog(
    request: Request,
    grade: Optional[str] = Query(default=None, description="Grade filter, e.g. 10, 11, or 12"),
    subject: Optional[str] = Query(default=None, description="Subject filter, e.g. mathematics"),
) -> JSONResponse:
    include_indev = (request.headers.get("x-dtech-indev") or "").strip() == "1"
    status, data = handle_catalog(grade=grade, subject=subject, include_indev=include_indev)
    return JSONResponse(content=data, status_code=status)


@app.get("/v1/questions")
def get_questions(
    request: Request,
    grade: str = Query(..., description="Grade level: 10, 11, or 12"),
    subject: str = Query(..., description="Subject ID from /v1/catalog"),
    topic: str = Query("all", description="Topic ID, comma-separated IDs, or 'all'"),
    difficulty: str = Query("mixed", description="easy | medium | middle | hard | mixed"),
    count: int = Query(20, ge=1, le=1000, description="Number of questions (1-1000)"),
    subtopic: Optional[str] = Query(default=None, description="Optional subtopic filter"),
    seed: Optional[int] = Query(default=None, description="Optional reproducible seed"),
    fresh: bool = Query(default=False, description="Force fresh parametric run bypassing pool cache"),
    diagrams: str = Query("none", description="none (default) | config | svg (beta)"),
    mode: str = Query("mcq", description="mcq | exam"),
) -> JSONResponse:
    include_indev = (request.headers.get("x-dtech-indev") or "").strip() == "1"
    status, data = handle_questions(
        {
            "grade": grade,
            "subject": subject,
            "topic": topic,
            "difficulty": difficulty,
            "count": count,
            "subtopic": subtopic,
            "seed": seed,
            "fresh": fresh,
            "diagrams": diagrams,
            "mode": mode,
        },
        include_indev=include_indev,
    )
    return JSONResponse(content=data, status_code=status)


@app.post("/v1/questions")
async def post_questions(request: Request) -> JSONResponse:
    raw_len = request.headers.get("content-length")
    if raw_len:
        try:
            if int(raw_len) > _MAX_POST_BODY_BYTES:
                return JSONResponse(content={"error": "Request payload too large."}, status_code=413)
        except ValueError:
            pass
    raw_bytes = await request.body()
    if len(raw_bytes) > _MAX_POST_BODY_BYTES:
        return JSONResponse(content={"error": "Request payload too large."}, status_code=413)
    try:
        body = json.loads(raw_bytes.decode("utf-8") or "{}")
    except Exception:
        return JSONResponse(content={"error": "Invalid JSON body."}, status_code=400)
    if not isinstance(body, dict):
        return JSONResponse(content={"error": "Request body must be a JSON object."}, status_code=400)
    include_indev = (request.headers.get("x-dtech-indev") or "").strip() == "1"
    status, data = await run_in_threadpool(handle_questions, body, include_indev=include_indev)
    return JSONResponse(content=data, status_code=status)


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", "8080"))
    uvicorn.run("main:app", host="0.0.0.0", port=port)
