# [T006] Task Service - FastAPI Application
# Main entry point with middleware, health checks, and route handlers

import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import Counter, Histogram, make_wsgi_app

from .config import get_settings
from .database import init_db, close_db

# Import shared models
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "shared"))
from models.schemas import ErrorResponse, HealthCheckResponse, ReadinessResponse

logger = logging.getLogger(__name__)
settings = get_settings()

# ============================================================================
# Metrics
# ============================================================================

REQUEST_COUNT = Counter(
    "task_service_requests_total",
    "Total requests",
    ["method", "endpoint", "status_code"],
)

REQUEST_DURATION = Histogram(
    "task_service_request_duration_seconds",
    "Request duration in seconds",
    ["method", "endpoint"],
)


# ============================================================================
# Lifespan Events
# ============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""

    # Startup
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Database: {settings.DATABASE_HOST}:{settings.DATABASE_PORT}")
    logger.info(f"Dapr: {settings.DAPR_HOST}:{settings.DAPR_PORT}")

    try:
        # Initialize database (create tables if not exist)
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    yield

    # Shutdown
    logger.info(f"Shutting down {settings.SERVICE_NAME}")
    try:
        close_db()
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# ============================================================================
# Application Creation
# ============================================================================


app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    lifespan=lifespan,
)


# ============================================================================
# Middleware
# ============================================================================


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests and responses"""
    request_id = request.headers.get("X-Request-ID", "unknown")
    logger.info(f"[{request_id}] {request.method} {request.url.path}")

    try:
        with REQUEST_DURATION.labels(
            method=request.method, endpoint=request.url.path
        ).time():
            response = await call_next(request)
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.url.path,
                status_code=response.status_code,
            ).inc()
            logger.info(
                f"[{request_id}] {request.method} {request.url.path} "
                f"-> {response.status_code}"
            )
            return response
    except Exception as e:
        logger.error(f"[{request_id}] Error processing request: {e}")
        raise


# ============================================================================
# Exception Handlers
# ============================================================================


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with standard error format"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=f"http_{exc.status_code}",
            message=exc.detail,
            request_id=request.headers.get("X-Request-ID"),
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="internal_error",
            message="An unexpected error occurred",
            request_id=request.headers.get("X-Request-ID"),
        ).model_dump(),
    )


# ============================================================================
# Health & Readiness Endpoints
# ============================================================================


@app.get(
    "/health",
    response_model=HealthCheckResponse,
    tags=["Health"],
    summary="Liveness probe",
    description="Check if service is running",
)
async def health():
    """Liveness probe - indicates if service is alive"""
    return HealthCheckResponse(
        status="healthy",
        service=settings.SERVICE_NAME,
        version=settings.SERVICE_VERSION,
        environment=settings.ENVIRONMENT,
    )


@app.get(
    "/ready",
    response_model=ReadinessResponse,
    tags=["Health"],
    summary="Readiness probe",
    description="Check if service is ready to serve traffic",
)
async def readiness():
    """Readiness probe - indicates if service is ready"""
    dependencies = {
        "database": "unknown",
        "dapr": "unknown",
        "kafka": "unknown",
    }

    # TODO: Implement actual dependency checks in Phase 2
    # - Check database connectivity
    # - Check Dapr sidecar connectivity
    # - Check Kafka availability

    return ReadinessResponse(
        ready=True,
        dependencies=dependencies,
    )


@app.get("/metrics", tags=["Metrics"], summary="Prometheus metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return make_wsgi_app()


# ============================================================================
# Root Endpoint
# ============================================================================


@app.get("/", tags=["Info"], summary="Service information")
async def root():
    """Service information endpoint"""
    return {
        "service": settings.SERVICE_NAME,
        "version": settings.API_VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.utcnow().isoformat(),
        "endpoints": {
            "health": "/health",
            "readiness": "/ready",
            "metrics": "/metrics",
            "docs": "/docs",
            "tasks": "/tasks",
        },
    }


# ============================================================================
# API Routes (Stubs for Phase 2)
# ============================================================================


@app.post(
    "/tasks",
    tags=["Tasks"],
    summary="Create a new task",
    description="Creates a new task and publishes task.created event",
)
async def create_task(request: Request):
    """Create a new task - Implemented in Phase 3"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Task creation implemented in Phase 3: User Story 1",
    )


@app.get(
    "/tasks",
    tags=["Tasks"],
    summary="List tasks",
    description="Retrieves tasks for authenticated user with filtering",
)
async def list_tasks(request: Request):
    """List tasks - Implemented in Phase 3"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Task listing implemented in Phase 3: User Story 1",
    )


@app.get(
    "/tasks/{task_id}",
    tags=["Tasks"],
    summary="Get task details",
    description="Retrieves a specific task by ID",
)
async def get_task(task_id: str, request: Request):
    """Get task details - Implemented in Phase 3"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Task retrieval implemented in Phase 3: User Story 1",
    )


@app.put(
    "/tasks/{task_id}",
    tags=["Tasks"],
    summary="Update a task",
    description="Updates task details and publishes task.updated event",
)
async def update_task(task_id: str, request: Request):
    """Update task - Implemented in Phase 3"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Task updating implemented in Phase 3: User Story 1",
    )


@app.delete(
    "/tasks/{task_id}",
    tags=["Tasks"],
    summary="Delete a task",
    description="Soft-deletes a task and publishes task.deleted event",
)
async def delete_task(task_id: str, request: Request):
    """Delete task - Implemented in Phase 3"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Task deletion implemented in Phase 3: User Story 1",
    )


@app.post(
    "/tasks/{task_id}/complete",
    tags=["Tasks"],
    summary="Mark task as complete",
    description="Completes a task and triggers recurring task spawning if applicable",
)
async def complete_task(task_id: str, request: Request):
    """Complete task - Implemented in Phase 3"""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Task completion implemented in Phase 3: User Story 1",
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        log_config="src/logging.yaml",
    )
