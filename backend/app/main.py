"""SceneCheck FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.config import get_settings
from app.logging_config import configure_logging, log_event

configure_logging()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    log_event(
        "startup",
        app_env=settings.app_env,
        gemini_configured=settings.gemini_configured,
        gemini_runtime="vertex_ai" if settings.use_vertex_ai else "gemini_api_key",
        parallel_configured=settings.parallel_configured,
        firestore_configured=settings.firestore_configured,
        dev_use_fixtures=settings.dev_use_fixtures,
    )
    yield


app = FastAPI(
    title="SceneCheck API",
    description="Human-centered agentic pre-production assistant for filmmakers.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    log_event("unhandled_exception", path=str(request.url), error=str(exc))
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again."},
    )
