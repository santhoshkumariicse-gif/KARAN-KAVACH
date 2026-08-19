from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import structlog

from apps.api.middleware import correlation_id_middleware
from apps.api.routers import evidence, scanners
from configs.settings import settings
from core.logging import setup_logging

# Setup structlog before creating the app
setup_logging()
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> Any:
    """Lifespan manager for the FastAPI application."""
    logger.info("Starting KARAN-KAVACH API", environment=settings.environment)
    
    # Initialize and register scanners during startup
    from tools.adapters.fuzzer import FuzzerAdapter
    from tools.adapters.gitleaks import GitleaksAdapter
    from tools.adapters.semgrep import SemgrepAdapter
    from tools.adapters.trivy import TrivyAdapter
    from tools.adapters.zap import ZAPAdapter
    from tools.registry import registry
    
    registry.register(SemgrepAdapter())
    registry.register(ZAPAdapter())
    registry.register(TrivyAdapter())
    registry.register(GitleaksAdapter())
    registry.register(FuzzerAdapter())
    
    yield
    logger.info("Shutting down KARAN-KAVACH API")


app = FastAPI(
    title="KARAN-KAVACH API",
    description="Autonomous cyber-reasoning and self-healing security platform",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs" if not settings.is_production else None,
    redoc_url="/api/redoc" if not settings.is_production else None,
)

# Add Middlewares
app.middleware("http")(correlation_id_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(scanners.router, prefix="/api/v1")
app.include_router(evidence.router, prefix="/api/v1")

from fastapi.staticfiles import StaticFiles
from apps.api.routers import reasoning, validation, patching, proof, jobs

app.include_router(reasoning.router, prefix="/api/v1/reasoning")
app.include_router(validation.router, prefix="/api/v1/validation")
app.include_router(patching.router, prefix="/api/v1/patches")
app.include_router(proof.router, prefix="/api/v1/proof")
app.include_router(jobs.router, prefix="/api/v1/jobs")

import os
# Mount Dashboard if directory exists
dashboard_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "dashboard")
if os.path.exists(dashboard_path):
    app.mount("/", StaticFiles(directory=dashboard_path, html=True), name="dashboard")


class HealthResponse(BaseModel):
    status: str
    environment: str
    version: str


@app.get("/api/v1/health", response_model=HealthResponse, tags=["Diagnostics"])
async def health_check() -> HealthResponse:
    """Indicate whether the process is alive."""
    return HealthResponse(
        status="ok",
        environment=settings.environment,
        version=app.version,
    )


class ReadinessResponse(BaseModel):
    status: str
    dependencies: dict[str, str]


@app.get("/api/v1/readiness", response_model=ReadinessResponse, tags=["Diagnostics"])
async def readiness_check() -> ReadinessResponse:
    """Indicate whether the application is ready to receive traffic."""
    # Future: Check DB, Redis, etc.
    dependencies = {
        "configuration": "ok",
    }
    
    # If any dependency is not ok, we would raise a 503 or return a different status
    status = "ready" if all(v == "ok" for v in dependencies.values()) else "not_ready"
    
    return ReadinessResponse(
        status=status,
        dependencies=dependencies,
    )
