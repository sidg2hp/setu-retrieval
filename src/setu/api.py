"""Read-only public API with bounded requests and redacted failure responses."""

import json
import logging
import os
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import ValidationError

from setu.db import make_engine
from setu.encoders import ROOT
from setu.schemas import SearchRequest, SearchResponse
from setu.service import BusyError, SearchService, UnavailableError
from setu.store import Store

logger = logging.getLogger("setu.api")


def create_app(store=None):
    app = FastAPI(title="Setu Retrieval API", version="0.2.0")
    app.state.store = store if store is not None else Store(make_engine())
    app.state.service = SearchService(app.state.store)

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            # No exception text or raw query in routine logs.
            logger.error("request_failed id=%s category=dependency", request.state.request_id)
            response = JSONResponse(
                status_code=503,
                content={
                    "detail": "Search dependency unavailable. Check readiness and try again.",
                    "request_id": request.state.request_id,
                },
            )
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "no-store"
        logger.info(
            "request id=%s status=%s duration_ms=%.2f",
            request.state.request_id,
            response.status_code,
            (time.perf_counter() - started) * 1000,
        )
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        return JSONResponse(
            status_code=422,
            content={"detail": "Invalid request", "request_id": request.state.request_id},
        )

    @app.get("/health/live")
    def live():
        return {"status": "alive"}

    @app.get("/health/ready")
    def ready():
        methods = app.state.service.methods()
        if not methods["available"]:
            raise HTTPException(503, "No complete active index. Run migrations and seed.")
        return {"status": "ready", **methods}

    @app.get("/api/v1/methods")
    def methods():
        return app.state.service.methods()

    @app.post(
        "/api/v1/search",
        response_model=SearchResponse,
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {"application/json": {"schema": SearchRequest.model_json_schema()}},
            }
        },
    )
    async def search(request: Request):
        body = bytearray()
        async for chunk in request.stream():
            body.extend(chunk)
            if len(body) > 16384:
                raise HTTPException(413, "Request body exceeds 16 KiB")
        try:
            query = SearchRequest.model_validate(json.loads(body))
        except (ValidationError, json.JSONDecodeError, UnicodeDecodeError):
            raise HTTPException(422, "Invalid search request") from None
        from starlette.concurrency import run_in_threadpool

        try:
            return await run_in_threadpool(
                app.state.service.search, query, request.state.request_id
            )
        except BusyError:
            raise HTTPException(
                429, "Search is busy. Try again shortly.", headers={"Retry-After": "1"}
            ) from None
        except UnavailableError as exc:
            raise HTTPException(503, str(exc)) from None

    @app.get("/api/v1/benchmarks")
    def benchmarks():
        return app.state.store.evaluations()

    @app.get("/api/v1/benchmarks/{run_id}")
    def benchmark(run_id: str):
        payload = app.state.store.evaluations().get(run_id)
        if payload is None:
            raise HTTPException(404, "Benchmark run not found")
        return payload

    def completed_study(name: str):
        directory = Path(os.environ.get('SETU_STUDIES_DIR', ROOT / 'artifacts/reports/v02'))
        path = directory / f'{name}.json'
        if not path.is_file():
            raise HTTPException(503, 'This study has not been prepared. Run the documented research commands.')
        return json.loads(path.read_text(encoding='utf-8'))

    @app.get('/api/v1/studies/challenge')
    def challenge_study():
        return completed_study('challenge')

    @app.get('/api/v1/studies/efficiency')
    def efficiency_study():
        return completed_study('efficiency')

    @app.get('/api/v1/studies/challenge/review.csv')
    def challenge_review():
        path = ROOT / 'data/challenge/review.csv'
        if not path.is_file():
            raise HTTPException(503, 'Review export has not been prepared.')
        return FileResponse(path, media_type='text/csv', filename='setu-challenge-review.csv')

    if os.environ.get("SETU_SERVE_WEB") == "1":
        from fastapi.staticfiles import StaticFiles

        app.mount("/", StaticFiles(directory=ROOT / "web/dist", html=True), name="workbench")
    return app


app = create_app()
